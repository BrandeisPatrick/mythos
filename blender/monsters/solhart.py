"""Solhart, Dawn Paragon: a winged sun knight in layered ivory plate.

The armour is made of `shell` plates: smooth curved patches with a raised gold rim. Only the placard and the shield rim
carry inlay; everything else is polished and calm.
The motion is written as a few body controls (hips, hands, sword direction, feet, wings) that are solved here to bone
rotations; cape, tabard and plume are simulated.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

_bake_material = forge._bake_material


def _clean_bake(*args):
    """The kit's crease shading takes 6 samples over 9 cm, which leaves grainy smudges where two plates
    lie close (helmet wings over the pauldrons, shield beside the arm). Tighter and with more samples it is clean."""
    out = _bake_material(*args)
    for n in out[0].node_tree.nodes:
        if n.type == 'AMBIENT_OCCLUSION':
            n.samples = 24
            n.inputs['Distance'].default_value = .035
    return out


forge._bake_material = _clean_bake

m = Monster('solhart', 'Solhart, Dawn Paragon', attribute='LIGHT', type='Warrior', level=7, atk=2600, defense=2100,
            accent='#ffc93d', deck='Myth', role='ace', range='melee', reach=3.4,
            lore='He swore to stand guard until the longest night was over. When it finally ended, the first sunrise '
                 'chose to wear his armour.')

IVORY = ('#bfae90', '#f0e5cc')
PALE = ('#d0bf9d', '#faf2de')
GOLD = ('#a86210', '#ffc03a')
ENAMEL = ('#101d66', '#2b54da')
HIDE = ('#3c2012', '#7a4826')
BLUE, NAVY, SKY = '#2347c4', '#0f1a55', '#3f6cf0'
GLOW = 'glow:#ffc53d'
rnd = np.random.RandomState(7)
V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)
clip01 = lambda x: np.clip(x, 0, 1)
Q = .80                   # mesh density of plates and lines


# ================================================================ armour kit

def merge(gs):
    gs = [g for g in gs if g is not None]
    n = np.cumsum([0] + [len(g.v) for g in gs])
    o = Geo(np.vstack([g.v for g in gs]), [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f],
            np.vstack([g.col for g in gs]), gs[0].mat, gs[0].sharp)
    o.p0, o.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    return o


class Group:
    """Parts that move together. The first is the plate; the rest is what was drawn onto it."""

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
        """Raised inlay through (u, v) points on the plate."""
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


for _n in ('move', 'rot', 'scale', 'aim', 'warp'):
    setattr(Group, _n, (lambda n: lambda s, *a, **k: ([getattr(g, n)(*a, **k) for g in s.g], s)[1])(_n))
for _n in ('paint', 'grad', 'tint', 'use', 'surface'):
    setattr(Group, _n, (lambda n: lambda s, *a, **k: (getattr(s.g[0], n)(*a, **k), s)[1])(_n))


def add(g, bone=None, mirror=False, **kw):
    """Attach a part or a group. Parts of one material on one bone are joined first."""
    gs = Group(g).g
    for q in gs:                      # polished: the kit's surfaces, spread so wide that no clouds or grain show
        if q.surf is None and q.mat in ('metal', 'cloth'):
            q.surface('smooth', 90, .02)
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
    if isinstance(col, str):          # a flat strip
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


def shell(fn, nu=6, nv=4, trim=.026, lift=.011, thick=.018, edges='lrbt', col=IVORY, gold=GOLD, wrap=False,
          full=False, inside=None, out=None, mat='metal', sharp=35, surf=None):
    """Curved plate from fn(u, v) -> points, with a raised gold band along the named edges and a turned-in lip."""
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
        if not w and surf:
            k.surface(*surf)
        parts.append(k)
    return Group(*parts, surf=(fn, -1 if flip else 1))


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


def pchip(x, y, q, ends=False):
    """Monotone cubic through the keys: no overshoot, and a held value stays held."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h, dl = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    if ends:
        g[0], g[-1] = dl[0], dl[-1]
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t)
            + g[i + 1] * h[i] * t * t * (t - 1))


LAT, LATH = V(-1, -.55, 0, .55, 1), V(0, .8, 1, .8, 0)


def blade(st, cols, curve=0.0, mat='metal', sharp=22, lite=False, fine=3):
    """Two-edged blade along +Z, flat to the front. st: rows (z, left width, right width, half thickness), joined by
    flowing curves with `fine` steps between two rows."""
    st = np.asarray(st, float)
    if not lite:
        z = np.unique(np.concatenate([np.linspace(a, b, fine + 1) for a, b in zip(st[:-1, 0], st[1:, 0])]).round(6))
        st = np.array([[k, *np.maximum(pchip(st[:, 0], st[:, 1:], k, True), 0)] for k in z])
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


def feather(L, w, cols=('#ffd45a', '#efe2c4', '#fffaf0'), curve=0.0, t=.012, spine=True):
    """Polished steel feather: a smooth leaf with one raised quill."""
    f = blade([(0, w * .42, w * .42, t), (L * .28, w * .95, w * .92, t * 1.3), (L * .60, w * .92, w * .80, t * 1.1), (L * .86, w * .50, w * .36, t * .7), (L, 0, 0, 0)],
              (cols[0], cols[2], cols[1]), curve=curve, fine=2)
    for sd in (False, True) if spine else ():
        f.line([(.5, .03), (.5, .92)], w=w * .15, h=.005, col=('#c98a20', '#ffe28a'), n=5, back=sd)
    return f


def sun(r0, r1, n, w, t=.012, alt=.7, phase=0, cols=('#ffe07a', '#d98a16', '#ffc53a')):
    """Ring of rays in the XZ plane, front to -Y."""
    return Group(merge([spike((r1 - r0) * (1 if i % 2 == 0 else alt), w * (1 if i % 2 == 0 else .8), t, cols).move(0, 0, r0)
                        .rot(0, 360 * i / n + phase, 0).g[0] for i in range(n)]))


def disc(r, bulge, seg=24, thick=.02, rings=3):
    """Domed boss facing -Y, open at the back."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    c = lambda k, y: np.stack([r * k * np.cos(a), np.full(seg, y), r * k * np.sin(a)], 1)
    rs = [c(1, thick / 2), c(1, -thick / 2)] + [c(k, -thick / 2 - bulge * (1 - k * k)) for k in ((.88, .66, .36) if rings > 2 else (.6,))] + [V(0, -thick / 2 - bulge, 0)[None]]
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
    """Gem in a pronged setting, facing -Y."""
    big = r > .035
    out = Group(gold_(ring(r * 1.16, r * .24, 28 if big else 16, 8 if big else 5).rot(90)), gem(r, seg=seg if big else 10).move(0, -r * .12, 0))
    for i in range(prongs):
        t = (i + .5) * 2 * np.pi / prongs
        d = V(math.sin(t), 0, math.cos(t))
        P = [d * r * 1.36 + V(0, r * .05, 0), d * r * 1.2 - V(0, r * .34, 0), d * r * .66 - V(0, r * .66, 0)]
        out += (gold_(tube(P, [r * .18, r * .16, 0], 6, 2, cap='none'), '#c98a20', '#ffe48a') if big else
                ridge(np.array(P), np.array([unit(d - V(0, .4, 0)), unit(d * .5 - V(0, 1, 0)), V(0, -1, 0)]), r * .2, r * .2, ('#b9801e', '#ffe48a')))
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


peak = lambda h, w: (lambda t: h * np.clip(1 - np.abs(t) / w, 0, 1))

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

# ================================================================ undersuit

suit = lambda g: g.grad(NAVY, BLUE, 'z').use('cloth', 180).surface('smooth', 90, .02)
m.add(suit(tube([(0, .02, 1.2), (0, .02, 1.34), (0, .02, 1.46), (0, .02, 1.62), (0, .02, 1.8), (0, .02, 1.92), (0, .01, 2.1)],
                [(.17, .14), (.155, .13), (.132, .115), (.2, .15), (.24, .16), (.15, .12), (.085, .085)], 16, 2)),
      bones=['hips', 'waist', 'chest', 'neck'], power=5)
m.add(suit(tube([SH - V(.1, 0, 0), SH + V(.12, 0, 0), EL - V(.05, 0, 0), EL + V(.06, 0, 0), WR + V(.02, 0, 0)],
                [.1, .078, .066, .064, .045], 14, 3)), bones=['chest', 'arm1.L', 'arm2.L'], power=8, mirror=True)
m.add(suit(tube([HIP + V(0, 0, .02), HIP - V(0, 0, .16), KN + V(0, 0, .07), KN - V(0, 0, .07), AN - V(0, 0, .02)],
                [.125, .115, .082, .074, .05], 16, 3)), bones=['hips', 'leg1.L', 'leg2.L'], power=8, mirror=True)
# Short cloth skirt with a gold hem under the hip plates.
skirt = [(0, .02, .985), (0, .02, 1.10), (0, .02, 1.22)]
skr = [(.225, .262), (.215, .245), (.18, .205)]
legs_ = ['hips', 'leg1.L', 'leg1.R', 'tab1', 'tab2']
sk = limb(skirt, skr, nu=44, nv=6, trim=.022, lift=.004, edges='b', col=(BLUE, NAVY), mat='cloth', full=True, thick=.01, sharp=180)
for g in sk.g:
    m.add(g.surface('smooth', 90, .02), bones=legs_, power=2.2)

# ================================================================ torso

chest_r = [(.155, .165), (.212, .245), (.25, .315), (.235, .33), (.165, .25)]
chest_p = [(0, .02, 1.50), (0, .02, 1.61), (0, .02, 1.73), (0, .02, 1.85), (0, .02, 1.95)]
add(limb(chest_p, chest_r, (-98, 98), ridge=.09, rw=26, nu=22, nv=10,
         hi=lambda t: -.05 * np.exp(-(t / 40) ** 2)), 'chest')
add(limb(chest_p, [(.15, .15), (.19, .242), (.215, .305), (.205, .32), (.15, .245)], (100, 260), nu=16, nv=8), 'chest')
# Placard: blue enamel over the ribs, framed in gold, with one pair of scrolls.
pl = limb([(0, .02, 1.475), (0, .02, 1.56), (0, .02, 1.66)], [(.168, .176), (.205, .225), (.247, .285)], (-50, 50), ridge=.10, rw=30, nu=16, nv=6,
          trim=.02, col=ENAMEL, lo=lambda t: -.085 * np.exp(-(t / 18) ** 2), hi=lambda t: -.045 * np.clip(np.abs(t) / 50, 0, 1))
for q in (1, -1):
    pl.draw(.5 + q * .23, .54, [(q * x, y) for x, y in scroll(.036, 1.15, (-.055, -.075), flip=-1, n=20)], w=.0078, h=.007)
add(pl, 'chest')
# Wing-shaped pectoral plates, three to a side.
for lay, (z0, z1, t0, t1, g) in enumerate(((1.63, 1.75, 20, 88, .014), (1.69, 1.83, 15, 86, .028), (1.77, 1.92, 9, 80, .044))):
    k = {0: chest_r[1:4], 1: chest_r[2:4], 2: chest_r[2:5]}[lay]
    r = [(a + g, b + g) for a, b in k]
    p = limb([(0, .02, z0), (0, .02, (z0 + z1) / 2), (0, .02, z1)], r if len(r) == 3 else r + r[-1:], (t0, t1), nu=14, nv=5,
             trim=.022, lo=lambda t, a=t0, b=t1: -.07 * np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1) ** .7) + .02,
             hi=lambda t, k=lay: (.05 if k < 2 else -.0) * np.clip((t - 40) / 50, 0, 1), col=PALE)
    add(p, 'chest', mirror=True)
# Sun gem in its setting, on two ranks of rays.
WHITE_ = ('#fffaf0', '#d8c7a4', '#fbf3df')
at = lambda g, y=-.292, z=1.735: g.rot(-6, 0, 0).move(0, y, z)
hug = lambda g: g.warp(lambda v: v + np.stack([0 * v[:, 0], 1.5 * v[:, 0] ** 2, 0 * v[:, 0]], 1))
add(hug(at(sun(.06, .175, 12, .026, .010, 1, 15, WHITE_), -.284)), 'chest')
add(hug(at(sun(.06, .215, 12, .026, .013, .78))), 'chest')
add(at(gold_(disc(.092, .014, 32)), -.294), 'chest')
add(at(jewel(.056, 6), -.312), 'chest')
# Belly lames.
for i, (z0, z1, bn, fr, sd) in enumerate(((1.455, 1.555, 'waist', .158, .162), (1.405, 1.495, 'waist', .150, .156),
                                         (1.355, 1.445, 'waist', .148, .156), (1.315, 1.395, 'hips', .158, .168))):
    add(limb([(0, .02, z0), (0, .02, z1)], [(fr + .013, sd + .013), (fr - .012, sd - .01)], (-125, 125), nu=22, nv=2,
             ridge=.08, rw=30, edges='b', trim=.02, lo=peak(-.045, 45)), bn)
# Belt: one enamel band and a sun buckle.
add(limb([(0, .02, 1.285), (0, .02, 1.375)], [(.188, .205), (.178, .192)], nu=36, nv=2, edges='bt', trim=.017, lift=.008, col=ENAMEL), 'hips')
buckle = lambda g: g.move(0, -.205, 1.325)
add(buckle(sun(.045, .130, 12, .022, .01, .74)), 'hips')
add(buckle(gold_(disc(.060, .02, 28))), 'hips')
add(buckle(jewel(.034, 4).move(0, -.028, 0)), 'hips')
# Gorget: collar and throat plate.
add(limb([(0, .015, 1.90), (0, .012, 1.98), (0, .0, 2.075)], [(.185, .2), (.142, .142), (.172, .174)], nu=36, nv=5,
         edges='bt', trim=.02, ridge=.1, rw=30, hi=lambda t: -.055 * np.exp(-(t / 45) ** 2) + .05 * np.clip(np.abs(t) / 180, 0, 1),
         lo=peak(-.06, 50), full=True), 'chest')
add(limb([(0, .012, 1.90), (0, .012, 1.965)], [(.205, .21), (.165, .165)], (-75, 75), nu=16, nv=2, edges='lrb', trim=.018, ridge=.12, rw=34,
         lo=peak(-.075, 60), col=PALE), 'chest')
# Cloth mantle rolled over the shoulders, with brooches that hold the cape.
roll = tube([(.15, -.205, 1.90), (.235, -.12, 1.965), (.27, .03, 1.985), (.2, .17, 1.96), (0, .215, 1.93)],
            [.03, .05, .06, .06, .06], 14, 5)
add(roll.grad(NAVY, SKY, 'z', 1.86, 2.04).use('cloth', 180), 'chest', mirror=True)
brooch = lambda g: g.rot(0, 0, 25).move(.168, -.240, 1.895)
add(brooch(sun(.036, .086, 8, .020, .009, 1)), 'chest', mirror=True)
add(brooch(jewel(.030, 4)), 'chest', mirror=True)
for i in range(2):         # two chains between the brooches
    t = np.linspace(-1, 1, 9)
    P = np.stack([t * .135, -.262 - .02 * (1 - t ** 2) - .010 * i, 1.875 - (.030 + .034 * i) * (1 - t ** 2)], 1)
    add(gold_(tube(P, [.0080] * 9, 6, 2, sharp=180), '#c98a20', '#ffd45a'), 'chest')

# ================================================================ helmet

Q = 1.35                  # finer plates for the head
HC = V(0, .0, 2.2)
add(ball((.100, .128, .15), 18, 12).move(*HC).paint('#0b1030').use('cloth'), 'head')
crown = [(0, 0, 2.235), (0, .004, 2.29), (0, .012, 2.345), (0, .02, 2.385), (0, .024, 2.40)]
crown_r = [(.143, .124), (.142, .121), (.112, .094), (.055, .046), (.004, .004)]
skull = lambda t: np.interp(np.abs(t), [0, 12, 40, 75, 100, 130, 180], [-.02, .02, .040, .040, -.005, -.075, -.085])
add(limb(crown, crown_r, nu=30, nv=8, edges='b', trim=.018, lift=.007, ridge=.05, rw=24, lo=skull, col=PALE), 'head')
# Comb: a smooth gold crest from brow to nape that carries the plume.
cp = spline([(0, -.135, 2.30), (0, -.09, 2.375), (0, 0, 2.418), (0, .09, 2.392), (0, .145, 2.31), (0, .16, 2.23)], 6)
add(gold_(tube(cp[::2], .018, 12, 2, sharp=180)), 'head')
# Brow: a heavy plate with a nasal spike, stepped in two layers, frowning over the visor.
brow_lo = lambda t: np.interp(np.abs(t), [0, 5, 13, 40, 70], [-.082, -.052, -.012, .016, .026])
brow_hi = lambda t: np.interp(np.abs(t), [0, 12, 40, 70], [.045, .015, .0, -.004])
add(limb([(0, 0, 2.232), (0, .002, 2.262), (0, .004, 2.292)], [(.158, .133), (.159, .134), (.152, .130)], (-70, 70), nu=24, nv=4, trim=.013,
         lift=.007, thick=.012, ridge=.10, rw=30, lo=brow_lo, hi=brow_hi, col=PALE), 'head')
add(limb([(0, .002, 2.278), (0, .004, 2.302), (0, .006, 2.325)], [(.153, .131), (.147, .126), (.135, .114)], (-56, 56), nu=20, nv=2, trim=.011, lift=.006,
         thick=.01, ridge=.08, rw=26, lo=lambda t: np.interp(np.abs(t), [0, 56], [.0, .006]), hi=peak(.03, 40), col=ENAMEL), 'head')
# Face guards: a cheek plate with three breaths, a lapped rear plate and a chin bevor.
jaw_hi = lambda t: np.interp(t, [8, 16, 40, 75, 104], [-.045, -.028, -.010, .024, .03])
jaw_lo = lambda t: np.interp(t, [8, 30, 70, 104], [-.03, -.008, .02, .0])
jaw = [(.128, .088), (.156, .117), (.158, .13)]
jaw_p = [(0, -.012, 2.055), (0, -.004, 2.12), (0, 0, 2.195)]
ch = limb(jaw_p, jaw, (8.5, 92), nu=16, nv=7, trim=.013, lift=.007, thick=.014, lo=jaw_lo, hi=jaw_hi, ridge=.12, rw=60, col=PALE)
for i in range(3):
    ch.line([(.23 + .015 * i, .56 - .17 * i), (.52 - .045 * i, .66 - .17 * i)], w=.0058, h=.0016, col='#140f26', n=6, taper=False, mat='cloth')
add(ch, 'head', mirror=True)
add(limb([(0, .004, 2.085), (0, .004, 2.14), (0, .004, 2.215)], [(.14, .118), (.150, .132), (.152, .138)], (66, 122), nu=12, nv=4, trim=.012, lift=.006,
         thick=.012, col=IVORY, hi=lambda t: (t - 66) * -.0003, lo=lambda t: np.interp(t, [66, 94, 122], [.03, -.01, .01])), 'head', mirror=True)
cb = limb([(0, -.018, 2.028), (0, -.012, 2.058), (0, -.006, 2.092)], [(.122, .074), (.138, .092), (.150, .106)], (-44, 44), nu=14, nv=4, trim=.012, lift=.006,
          thick=.012, ridge=.18, rw=40, hi=lambda t: np.interp(np.abs(t), [0, 12, 44], [.02, -.004, .012]), lo=peak(-.022, 40), col=PALE)
cb.line([(.5, .22), (.5, .80)], w=.0075, h=.007, n=5)
add(cb, 'head')
for i, (z0, z1, k) in enumerate(((2.015, 2.10, .044), (2.05, 2.135, .028), (2.085, 2.18, .012))):
    add(limb([(0, .012, z0), (0, .006, z1)], [(.14 + k, .137 + k), (.13 + k * .3, .126 + k * .3)], (100, 260), nu=16, nv=2, edges='lrb', trim=.014,
             lift=.006, thick=.012), 'head')


def visor(z0, z1, th, rf=.146, rs=.121, nu=10, d=0.0):
    """Glowing patch just inside the face plates. z0/z1 are functions of the angle."""
    def fn(u, v):
        t = th[0] + (th[1] - th[0]) * u
        q = np.radians(t)
        return np.stack([np.sin(q) * (rs + d), -np.cos(q) * (rf + d) * (1 + .07 * np.clip(1 - np.abs(t) / 26, 0, 1)),
                         z0(t) * (1 - v) + z1(t) * v], -1)
    return shell(fn, nu=nu, nv=1, trim=0, edges='', thick=.004, out=(0, -1, 0)).use(GLOW)


eye0, eye1 = lambda t: 2.171 + .00066 * t, lambda t: 2.171 + .00066 * t + .050 * clip01(1.04 - t / 74) ** .5
add(visor(eye0, eye1, (0, 74), nu=14).grad('#ffe98a', '#ff9d10', 'x', .02, .118), 'head', mirror=True)
core = visor(lambda t: eye0(t) + .010, lambda t: eye0(t) + .010 + .024 * clip01(1 - ((t - 26) / 24) ** 2) ** .5, (5, 50), nu=14, d=.003)
add(core.paint('#fffdf0'), 'head', mirror=True)
add(visor(lambda t: 2.075 + 0 * t, lambda t: 2.19 + 0 * t, (-5.5, 5.5), .148, nu=2).grad('#ff7a04', '#ffe98a', 'z', 2.08, 2.18), 'head')
# Hinge boss: gold, enamel, and a small sun.
boss = lambda g: g.rot(0, 0, 90).move(.143, .018, 2.222)
add(boss(Group(gold_(disc(.048, .008, 28)), disc(.037, .010, 24).paint('#2b54da').use('metal').move(0, -.010, 0),
               sun(.010, .036, 8, .010, .006, 1).move(0, -.018, 0), gold_(disc(.018, .010, 18)).move(0, -.018, 0))), 'head', mirror=True)
# Helmet wings: three clean rows of feathers.
W0 = V(.150, .03, 2.232)
for i in range(5):
    t = i / 4
    d = V(.34 + .12 * t, .62 + .42 * t, 1.0 - .92 * t)
    f = feather(.40 - .19 * t, .036 - .007 * t, ('#ffd45a', '#efe2c4', '#fffaf0'), curve=-.13, t=.010)
    add(f.aim(W0 + V(.005 + .004 * i, .014 * i, -.010 * i), d, (1, -.25, 0)), 'head', mirror=True)
for i in range(4):
    t = i / 3
    d = V(.40 + .1 * t, .60 + .40 * t, .95 - .85 * t)
    f = feather(.20 - .07 * t, .030 - .004 * t, ('#ffe07a', '#d08a18', '#ffc53a'), curve=-.1, t=.009)
    add(f.aim(W0 + V(.020 + .003 * i, -.006 + .014 * i, -.004 - .009 * i), d, (1, -.25, 0)), 'head', mirror=True)
for i in range(3):
    t = i / 2
    d = V(.44, .58 + .40 * t, .9 - .8 * t)
    f = feather(.105 - .02 * t, .024 - .003 * t, ('#8fb0ff', '#1c3db4', '#3f6cf0'), curve=-.08, t=.008, spine=False)
    add(f.aim(W0 + V(.031, -.010 + .016 * i, -.004 - .010 * i), d, (1, -.25, 0)), 'head', mirror=True)
# Sunburst crest: two ranks of rays on a tiara, with a pronged gem.
TC = V(0, -.012, 2.305)
for rank, rays in enumerate((((0, .36, .032), (20, .23, .025), (40, .28, .027), (60, .19, .022), (78, .14, .018)),
                             ((10, .20, .019), (30, .19, .019), (50, .17, .018), (69, .13, .015)))):
    for a, L, w in rays:
        k = math.radians(a)
        d = V(math.sin(k), .10 + .22 * math.sin(k) + .06 * rank, math.cos(k))
        cols = ('#ffe07a', '#d08a18', '#ffc53a') if rank == 0 else ('#ffffff', '#d8c7a4', '#fbf3df')
        o = TC + V(math.sin(k) * .092, -.135 + .075 * math.sin(k) ** 2 + .018 * rank, .028 + .050 * math.cos(k))
        add(spike(L, w, .014, cols, wide=.3, lite=False).aim(o, d, (math.sin(k) * .5, -1, .1)), 'head', mirror=a > 0)
add(limb([(0, .004, 2.300), (0, .006, 2.330)], [(.162, .138), (.156, .130)], (-82, 82), nu=24, nv=1, trim=0, edges='', col=('#a8620f', '#ffc53a'), thick=.012,
         hi=lambda t: .022 * np.cos(np.radians(t)), lo=lambda t: .01 * np.cos(np.radians(t))), 'head')
tiara = lambda g: g.rot(-12, 0, 0).move(0, -.172, 2.318)
add(tiara(gold_(disc(.046, .012, 28))), 'head')
add(tiara(jewel(.030, 6).move(0, -.018, 0)), 'head')
# Plume: ordered rows of thick, smooth locks in royal blue.
for i in range(6):
    t = i / 5
    o = cp[int(round(4 + t * (len(cp) - 13)))]
    for q in (-.8, 0, .8) if i % 2 == 0 else (-.42, .42):
        L = 1.02 - .10 * abs(q)
        pts = [o - V(0, .01, .012), o + V(q * .030, .05, .075) * L, o + V(q * .062, .17, .115 - .03 * t) * L, o + V(q * .078, .30 - .03 * t, .055 - .06 * t) * L,
               o + V(q * .070, .39 - .05 * t, -.10 - .09 * t) * L]
        g = tube(pts, [.018, .028, .030, .021, 0], 9, 3, cap='none', sharp=180)
        m.add(g.grad('#6c96ff', '#1a349a', 'y').use('cloth').surface('smooth', 90, .02), bones=['head'] + PLUME, power=3)
Q = .80

# ================================================================ shoulders and arms

ax0, ax1 = V(.17, .03, 1.985), V(.62, .03, 1.80)
up = V(.35, 0, 1)
along = lambda t: ax0 + (ax1 - ax0) * t


def pad(t0, t1, r, th=112, lo=None, hi=None, **kw):
    k = [along(t0), along((t0 + t1) / 2), along(t1)]
    return limb(k, r, (-th, th), front=up, lo=lo, hi=hi, **kw)


for t0, t1, r, th in ((.80, 1.16, [.158, .170, .152], 100), (.66, 1.02, [.172, .188, .172], 104), (.52, .89, [.186, .208, .192], 108),
                      (.36, .76, [.20, .232, .216], 112)):
    add(pad(t0, t1, r, th, hi=peak(.055, 60), ridge=.06, rw=40, nu=22, nv=3, edges='rlt', trim=.022), 'pad2.L', mirror=True)
tp = pad(-.02, .60, [.15, .235, .264], 116, hi=peak(.10, 60), lo=peak(-.03, 80), ridge=.16, rw=45, nu=30, nv=9, trim=.030, col=PALE)
tp.line([(.5, .13), (.5, .80)], w=.013, h=.012, n=12)
add(tp, 'pad1.L', mirror=True)
# Feathers standing on the shoulder.
for i in range(4):
    f = feather(.42 - .065 * i, .050 - .004 * i, ('#ffe07a', '#d08a18', '#ffc53a'), curve=.10, t=.014)
    add(f.aim(along(.14 + .14 * i) + V(0, .03 + .025 * i, .212 + .018 * i), (.60 + .20 * i, .34, .82 - .18 * i), (0, -1, .2)), 'pad1.L', mirror=True)
for i in range(3):
    f = feather(.21 - .03 * i, .038 - .003 * i, ('#8fb0ff', '#1c3db4', '#3f6cf0'), curve=.08, t=.012, spine=False)
    add(f.aim(along(.18 + .15 * i) + V(0, .0 + .025 * i, .222 + .016 * i), (.60 + .22 * i, .28, .82 - .18 * i), (0, -1, .2)), 'pad1.L', mirror=True)
# Sun boss on the front of the shoulder.
sb = lambda g: g.rot(14, 0, 24).move(*(along(.40) + V(.03, -.262, .045)))
add(sb(sun(.040, .105, 12, .022, .011, .76)), 'pad1.L', mirror=True)
add(sb(gold_(disc(.056, .018, 28))), 'pad1.L', mirror=True)
add(sb(jewel(.030, 4).move(0, -.026, 0)), 'pad1.L', mirror=True)

arm = lambda x: V(x, .03, 1.86)
UPF = (0, 0, 1)
add(limb([arm(.49), arm(.57), arm(.645)], [.098, .101, .092], front=UPF, nu=24, nv=3, edges='bt', trim=.016, lift=.008), 'arm1.L', mirror=True)
add(limb([arm(.625), arm(.665), arm(.70)], [.090, .089, .080], front=UPF, nu=24, nv=2, edges='t', trim=.015, lift=.008, col=PALE), 'arm1.L', mirror=True)
# Elbow: three-part cop with a smooth point.
add(limb([arm(.675), arm(.75), arm(.825)], [.086, .113, .086], (-100, 100), front=(0, 1, 0), nu=18, nv=6, trim=.016, ridge=.25, rw=50, col=PALE), 'arm2.L', mirror=True)
for x0, x1, bn in ((.645, .70, 'arm1.L'), (.80, .855, 'arm2.L')):
    add(limb([arm(x0), arm(x1)], [.092, .092], (-86, 86), front=(0, 1, 0), nu=14, nv=1, edges='bt', trim=.014, lift=.006, ridge=.12, rw=50), bn, mirror=True)
add(gold_(spike(.19, .036, .028, wide=.2, lite=False).g[0], '#a86210', '#ffd45a', 'y').aim((.75, .128, 1.86), (.2, 1, .15), (0, 0, 1)), 'arm2.L', mirror=True)
# Gauntlet: flared cuff with one gold ring, ridge plate, gem.
gt = limb([arm(.795), arm(.87), arm(.97), arm(1.05)], [.125, .100, .082, .072], front=UPF, nu=28, nv=7, edges='bt', trim=.018,
          lo=lambda t: -.05 * np.exp(-((np.abs(t) - 20) / 60) ** 2), col=PALE)
gt.line([(x, .60) for x in np.linspace(0, 1, 25)[:-1]], w=.0085, h=.008, closed=True)
add(gt, 'arm2.L', mirror=True)
rp = blade([(0, .024, .024, .012), (.07, .054, .054, .022), (.2, .040, .040, .020), (.31, 0, 0, 0)], ('#ffd45a', '#efe2c4', '#fff8e4'))
add(rp.rot(0, 180, 0).move(0, 0, .31).aim((.772, .03, 1.960), (1, 0, -.13), UPF), 'arm2.L', mirror=True)
add(jewel(.024, 4).rot(-90, 0, 0).move(.85, .03, 1.990), 'arm2.L', mirror=True)
for x0, x1, r0, r1 in ((1.035, 1.085, .068, .078), (1.065, 1.115, .066, .074)):
    add(limb([arm(x0), arm(x1)], [r0, r1], front=UPF, nu=20, nv=1, edges='t', trim=.014, lift=.006, thick=.01), 'hand.L', mirror=True)
# Hand: palm, back plate, five jointed fingers closed round a grip that runs along Y.
FX, FZ = 1.17, 1.845
palm = block((.085, .150, .066), (.92, .92), .014, 2).move(1.13, .028, 1.862)
add(palm.grad('#6a4426', '#3b2314').use('cloth').surface('leather', .6), 'hand.L', mirror=True)
add(shell(lambda u, v: np.stack([1.085 + .085 * v + .008 * np.sin(np.pi * u), .028 + (u - .5) * (.150 - .02 * (1 - v)), 1.903 + .016 * np.sin(np.pi * u) - .012 * v], -1),
          nu=10, nv=3, trim=.012, lift=.005, thick=.014, out=(0, 0, 1), col=PALE, full=True), 'hand.L', mirror=True)
PALEF = ('#f8efda', '#c8b48c')
for i, y in enumerate(FY):
    ko = at_y(K0, y)
    add(gold_(disc(.018, .010, 12, .012, 2)).aim(ko + V(-.004, 0, .014), (1, 0, 0), (0, 0, 1)), 'hand.L', mirror=True)
    for bn, a, b, w, t in ((f'fga{i + 1}.L', K0, K1, .0165, .0150), (f'fgb{i + 1}.L', K1, K2, .0160, .0145), (f'fgb{i + 1}.L', K2, K3, .0150, .0135)):
        a, b = at_y(a, y), at_y(b, y)
        d = unit(b - a)
        nrm = unit(np.cross(d, (0, 1, 0)))
        nrm = nrm if np.dot(nrm, (a + b) / 2 - V(FX - .01, y, FZ)) > 0 else -nrm
        L = np.linalg.norm(b - a)
        k = block((2 * w, 2 * t, L * 1.04), (.9, .9), .005, 1).grad(*PALEF, 'y').use('metal', 80).move(0, 0, L / 2)
        add(k.aim(a, d, nrm), bn, mirror=True)
for bn, a, b, w in (('fga5.L', T0_, T1_, .019), ('fgb5.L', T1_, T2_, .017)):
    d, L = unit(b - a), np.linalg.norm(b - a)
    add(block((2 * w, 1.8 * w, L * 1.15), (.85, .85), .007, 1).grad(*PALEF, 'y').use('metal', 60).move(0, 0, L / 2).aim(a, d, (.2, -1, -.5)), bn, mirror=True)

# ================================================================ hips and legs

# Skirt plates: three lames each, on bones that ride up with the thigh.
for (t0, t1, bn, k) in ((13, 62, 'tasF.L', 0), (57, 122, 'tasS.L', .02)):
    pt = lambda h, a=t0, b=t1: (lambda t: h * (1 - np.abs((t - (a + b) / 2) / ((b - a) / 2)) ** 1.6))
    for i, (z0, z1, r0, r1, ph, cl) in enumerate(((1.01, 1.17, .258, .222, -.085, IVORY), (1.10, 1.26, .262, .208, -.07, PALE),
                                                  (1.185, 1.355, .262, .184, -.055, PALE))):
        n_ = 2.5 * (2 - i)
        add(limb([(0, .02, z0 - k), (0, .02, (z0 + z1 - k) / 2), (0, .02, z1)], [(r0, r0 + .034 + k), ((r0 + r1) / 2, (r0 + r1) / 2 + .024 + k), (r1, r1 + .01 + k)],
                 (t0 + n_, t1 - n_), nu=12, nv=3, trim=.020, lo=pt(ph), col=cl, full=i == 0), bn, mirror=True)
add(limb([(0, .02, 1.08), (0, .02, 1.22), (0, .02, 1.35)], [(.262, .29), (.232, .25), (.18, .2)], (126, 234), nu=16, nv=5,
         trim=.022, lo=lambda t: -.05 * (1 - np.abs((t - 180) / 54))), 'hips')


# Tabard with an embroidered sun and a gold border.
def tab(u, v):
    w = .098 + .040 * v
    s = 2 * u - 1
    z = 1.345 - v * (.52 + .13 * (1 - np.abs(s) ** 1.4))
    y = np.interp(z, [.7, .94, 1.14, 1.345], [-.262, -.262, -.242, -.200])
    return np.stack([s * w, y + .020 * np.cos(s * 6) * v, z], -1)


tb = shell(tab, nu=20, nv=14, trim=.018, lift=.004, thick=.012, edges='lrb', col=(NAVY, SKY), gold=('#d08a18', '#ffc94a'), out=(0, -1, 0),
           full=True, mat='cloth', sharp=70)
SUNV = .56
for i in range(12):
    a = 2 * math.pi * i / 12
    L = .088 if i % 2 == 0 else .066
    tb.draw(.5, SUNV, [(r * math.sin(a), -r * math.cos(a)) for r in (.036, L)], w=.0085, h=.005, col=('#d08a18', '#ffd766'), n=4, mat='cloth')
tb.draw(.5, SUNV, [(.024 * math.sin(a), .024 * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 21)[:-1]], w=.0085, h=.005, closed=True, col=('#d08a18', '#ffe38a'), mat='cloth')
add(tb, bones=TAB, power=5)

leg = lambda z, dy=0: V(np.interp(z, [.13, .69, 1.24], [.17, .17, .15]), np.interp(z, [.13, .69, 1.24], [.03, 0, .02]) + dy, z)
add(limb([leg(.80), leg(.96), leg(1.14)], [(.116, .112), (.142, .132), (.147, .137)], nu=30, nv=7, edges='bt', ridge=.06, rw=40, trim=.020,
         lo=peak(-.05, 60)), 'leg1.L', mirror=True)
for z0, z1, r in ((.775, .865, .112), (.735, .82, .106)):
    add(limb([leg(z0), leg(z1)], [(r + .004, r - .002), (r + .002, r - .004)], (-120, 120), nu=22, nv=2, ridge=.06, rw=40, trim=.016, edges='b',
             lo=peak(-.03, 60)), 'leg1.L', mirror=True)
# Knee: a smooth cop with a sun gem and one wing of feathers.
kv = np.linspace(0, 1, 40)
kw_ = np.array([pchip([0, .12, .45, .7, .85, 1], np.array([.018, .055, .100, .088, .055, .012])[:, None], t)[0] for t in kv])
kp = shell(lambda u, v: np.stack([.17 + (2 * u - 1) * np.interp(v, kv, kw_),
                                  -.185 + .55 * np.abs(2 * u - 1) ** 1.8 * np.interp(v, [0, .5, 1], [.04, .10, .04]) + .30 * (v - .45) ** 2 - .018 * (1 - np.abs(2 * u - 1)),
                                  .535 + .345 * v - .03 * np.abs(2 * u - 1)], -1), nu=16, nv=12, trim=.018, col=PALE, out=(0, -1, 0), thick=.03)
add(kp, 'leg2.L', mirror=True)
add(sun(.026, .070, 8, .016, .008, 1).move(.17, -.200, .695), 'leg2.L', mirror=True)
add(jewel(.030, 4).move(.17, -.208, .695), 'leg2.L', mirror=True)
for i in range(3):
    f = feather(.21 - .035 * i, .036 - .004 * i, ('#ffe07a', '#d08a18', '#ffc53a'), t=.011)
    add(f.aim((.17 + (.095 + .004 * i), -.045 + .014 * i, .735 - .032 * i), (.55, .72, .80 - .55 * i), (1, -.55, 0)), 'leg2.L', mirror=True)
# Greave: shin plate over the calf shell, ankle lames.
add(limb([leg(.13), leg(.24, .005), leg(.38, .022), leg(.50, .018), leg(.60, 0)],
         [(.072, .066), (.076, .072), (.098, .094), (.108, .102), (.1, .098)], nu=26, nv=9, edges='bt', trim=.018,
         hi=lambda t: -.06 * np.clip(np.abs(t) / 180, 0, 1) ** 2), 'leg2.L', mirror=True)
sp = limb([leg(.20), leg(.34), leg(.48), leg(.60)], [(.094, .082), (.110, .098), (.124, .110), (.120, .108)], (-70, 70), nu=20, nv=9, ridge=.2, rw=50,
          trim=.020, lo=peak(-.07, 60), hi=peak(.03, 50), col=PALE)
sp.line([(.5, .10), (.5, .86)], w=.009, h=.008, n=12)
add(sp, 'leg2.L', mirror=True)
for i, (z0, z1, r0, r1) in enumerate(((.115, .19, .086, .084), (.15, .225, .084, .086))):
    add(limb([leg(z0), leg(z1)], [(r0 + .006, r0), (r1 + .004, r1)], (-125, 125), nu=20, nv=1, edges='b', trim=.015, lift=.006, ridge=.12, rw=40, lo=peak(-.018, 60)),
        'leg2.L' if i else 'foot.L', mirror=True)
# Sabaton: heel cup, five lames, pointed toe, sole.
fx = .17
add(limb([(fx, .035, .03), (fx, .035, .10), (fx, .03, .16)], [.090, .084, .092], (75, 285), nu=20, nv=4, edges='bt', trim=.016), 'foot.L', mirror=True)
for i, (y0, y1, r0, r1) in enumerate(((-.055, .03, .088, .110), (-.095, -.015, .078, .098), (-.135, -.055, .070, .088), (-.175, -.095, .062, .079), (-.205, -.14, .057, .069))):
    add(limb([(fx, y0, .02), (fx, y1, .025)], [(r0, .076 - .001 * i), (r1, .080)], (-94, 94), front=(0, 0, 1), nu=13, nv=2, edges='b', trim=.015, lift=.007, ridge=.1,
             rw=40, lo=peak(-.018, 60)), 'foot.L' if i < 4 else 'toe.L', mirror=True)
toe = limb([(fx, -.37, .018), (fx, -.29, .015), (fx, -.21, .015), (fx, -.17, .018)], [(.012, .008), (.042, .050), (.056, .072), (.060, .076)], (-92, 92),
           front=(0, 0, 1), nu=16, nv=7, edges='t', trim=.015, ridge=.15, rw=40, col=(PALE[1], PALE[0]))
add(toe, 'toe.L', mirror=True)
sole = lambda y0, y1, w0, w1: Geo([(fx - w0, y0, .002), (fx + w0, y0, .002), (fx + w1, y1, .002), (fx - w1, y1, .002),
                                   (fx - w0, y0, .03), (fx + w0, y0, .03), (fx + w1, y1, .03), (fx - w1, y1, .03)],
                                  [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]).paint('#2a2030').use('cloth')
add(sole(-.17, .11, .072, .06), 'foot.L', mirror=True)
add(sole(-.31, -.17, .035, .072), 'toe.L', mirror=True)

# ================================================================ wings

VC = ('#ffd95e', '#c67c12', '#f4ad28')
LIT = ('#ffd45a', '#ffa21a', '#ffe88a')

for k, al, L, o in VANES:
    w = .096 if al < 90 else .076
    d, face = vdir(al), (0, -1, -.06)
    A = L * JOINT
    inner = blade([(-.06, .022, .022, .014), (A * .20, w * .74, w * .70, .024), (A * .62, w * 1.0, w * .96, .027), (A * .98, w * .72, w * .72, .020), (A * 1.16, 0, 0, .004)], VC, curve=-.05)
    outer = blade([(-.10 * L, 0, 0, .004), (.0, w * .66, w * .64, .022), (.14 * L, w * .86, w * .78, .022), (.32 * L, w * .50, w * .42, .013), (L * (1 - JOINT), 0, 0, 0)], VC, curve=-.05)
    for g in (inner, outer):          # the backs face the player who owns him: keep them bright
        g.tint('#ffa41a', lambda v, n: .85 * smoothstep(n[:, 1], .0, .4))
    fl = blade([(A * .12, 0, 0, .026), (A * .34, w * .28, w * .28, .036), (A * .66, w * .26, w * .26, .035), (A * .90, 0, 0, .020)], LIT, curve=-.05, mat=GLOW, fine=2)
    fl2 = blade([(.05 * L, 0, 0, .024), (.13 * L, w * .18, w * .18, .028), (.28 * L, 0, 0, .012)], LIT, curve=-.03, mat=GLOW, fine=2)
    add((inner + fl).aim(o, d, face), f'vane{k}.L', mirror=True)
    J = m.bones[f'tip{k}.L'][0]
    add((outer + fl2).aim(J, d, face), f'tip{k}.L', mirror=True)
    for q in (0, 180):
        add(gold_(disc(w * .34, .012, 16, .014, 2)).move(0, -.022, 0).rot(0, 0, q).aim(J, d, face), f'tip{k}.L', mirror=True)
for z, r, bn in ((0, .088, 'wing1.L'), (-.1, .072, 'wing2.L')):
    add(ball((r, r * .7, r), 16, 10).grad(*PALE).use('metal').move(*(HUB + V(.02, 0, z))), bn, mirror=True)
    add(gold_(ring(r * .98, .013, 20, 6).rot(90)).move(*(HUB + V(.02, 0, z))), bn, mirror=True)
# Armoured wing arms over the vane roots.
for a, L, w, z, bn in ((42, .54, .085, .0, 'wing1.L'), (120, .38, .062, -.1, 'wing2.L')):
    for q, y in ((1, -.055), (-1, .135)):
        for i in range(3):
            f = blade([(-.05, w * .5, w * .5, .02), (L * .3, w, w * .92, .032), (L * .7, w * .60, w * .62, .02), (L, 0, 0, 0)], ('#ffcf52', '#efe0bf', '#fff8e6'), fine=2)
            f.line([(.5, .08), (.5, .88)], w=.010, h=.008, n=8)
            add(f.scale(1 - .26 * i).aim(HUB + V(0, y - q * .020 * i, z), vdir(a + 13 * i * (1 if z == 0 else -1)), (0, -q, 0)), bn, mirror=True)
# Sun medallion between the wings.
med = lambda g: g.rot(0, 0, 180).move(0, .345, 1.70)
add(med(sun(.09, .185, 12, .030, .010, 1, 15, WHITE_)), 'chest')
add(med(sun(.09, .225, 12, .030, .013, .8)), 'chest')
add(med(gold_(disc(.112, .03, 36, .03))), 'chest')
add(med(ring(.096, .011, 36, 8).rot(90).move(0, -.022, 0).grad('#ffd45a', '#fff0b8').use('metal')), 'chest')
add(med(jewel(.050, 6).move(0, -.046, 0)), 'chest')

# ================================================================ cape


def cape_fn(u, v):
    """Seven even folds that open towards a clean, rounded hem, and lie flat under the emblem."""
    s = 2 * u - 1
    v = v * (1 - .10 * np.abs(s) ** 3)
    p = cape_pt(s, v)
    ph = s * 7 * np.pi
    calm = 1 - .93 * np.exp(-((s / .62) ** 4 + ((v - .54) / .25) ** 4))
    p[..., 1] += np.cos(ph) * (.008 + .042 * v) * calm
    p[..., 0] += .012 * np.sin(ph) * v * calm
    return p


# Doubled rows and columns keep the borders of the gold hem crisp.
BU, BV = .925, .952
SS = np.r_[-1, -BU - .006, np.linspace(-BU, BU, 57), BU + .006, 1]
VS = np.r_[np.linspace(0, BV, 17), BV + .004, 1]
nc, nr = len(SS), len(VS)
U, Vv = np.meshgrid((SS + 1) / 2, VS, indexing='ij')
F = [(i * nr + j, (i + 1) * nr + j, (i + 1) * nr + j + 1, i * nr + j + 1) for i in range(nc - 1) for j in range(nr - 1)]
cape = Geo(cape_fn(U, Vv).reshape(-1, 3), F, sharp=180)
down, sidew = Vv.ravel(), np.abs(2 * U - 1).ravel()
fold = np.cos((2 * U - 1) * 7 * np.pi).ravel() * (1 - .9 * np.exp(-((sidew / .62) ** 4 + ((down - .54) / .25) ** 4)))
cape.paint(BLUE).tint(SKY, .5 * smoothstep(fold, .0, 1)).tint(NAVY, .6 * smoothstep(-fold, .0, 1)).tint(NAVY, .35 * smoothstep(down, .5, 1.0))
hem = (sidew > BU + .001) | (down > BV + .001)
cape.tint('#ffc23a', hem * 1.0).tint('#c67c12', hem * .6 * smoothstep(-fold, .0, 1))
CB = [b for c in CAPE for b in c]
add(cape.solidify(.014).use('cloth').surface('smooth', 90, .02), bones=CB, power=5)
# Embroidery on the outside: a great sun.
cs = Group(ball(.001, 3, 2), surf=(cape_fn, 1))
if cs.norm(np.array([.5]), np.array([.5]))[1][0, 1] < 0:
    cs.surf = (cape_fn, -1)
SEW = dict(off=.0115, mat='cloth', h=.007, col=('#d08a18', '#ffd45a'), span=(1.0, 1.6))
for i in range(24):
    a = 2 * math.pi * i / 24
    L = .28 if i % 4 == 0 else .215 if i % 2 == 0 else .165
    cs.draw(.5, .54, [(r * math.sin(a), -r * math.cos(a)) for r in (.115, L)], w=.017 if i % 2 == 0 else .011, n=8, **SEW)
for r, w in ((.092, .013), (.040, .016)):
    cs.draw(.5, .54, [(r * math.sin(a), r * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 33)[:-1]], w=w, closed=True, **SEW)
cs.g = cs.g[1:]
add(cs, bones=CB, power=5)

# ================================================================ sword (built along +Z, then laid along -Y)

GRIP = V(-1.17, .03, 1.845)
BL = 1.74   # blade tip, from the grip
sw = lambda g: add(Group(g).aim(GRIP, (0, -1, 0), (0, 0, 1)), 'sword')
flip2 = lambda f: (sw(f()), sw(Group(f()).rot(0, 0, 180)))       # the same on both faces
sw(blade([(.17, .098, .098, .020), (.24, .080, .080, .028), (.33, .106, .106, .028), (.55, .094, .094, .027), (.90, .092, .092, .025),
          (1.15, .096, .096, .023), (1.38, .120, .120, .019), (1.56, .078, .078, .013), (BL, 0, 0, 0)], ('#f6f9ff', '#8c9cd0', '#c4d0f2'), fine=4))
sw(blade([(.2, .038, .038, .031), (.36, .044, .044, .036), (.9, .034, .034, .032), (1.22, .022, .022, .027), (1.40, 0, 0, .012)], ('#ffd45a', '#b8700f', '#f0a41c')))
sw(blade([(.30, 0, 0, .034), (.42, .020, .020, .0425), (.9, .017, .017, .038), (1.18, .010, .010, .031), (1.32, 0, 0, .018)], LIT, mat=GLOW))
# Guard: a rising sun between two swept wings.
for q in (1, -1):
    for L, a, w in ((.30, 80, .036), (.24, 60, .031), (.18, 40, .026), (.17, 104, .026)):
        sw(blade([(0, w * .7, w * .7, .020), (L * .4, w, w, .022), (L * .72, w * .62, w * .55, .016), (L, 0, 0, 0)], ('#ffe07a', '#d08a18', '#ffc53a'), fine=2).rot(0, q * a, 0).move(q * .045, 0, .14))
flip2(lambda: sun(.06, .145, 12, .022, .013, .76).move(0, -.004, .15))
sw(gold_(ring(.070, .019, 32, 8).rot(90).move(0, 0, .15)))
sw(ball((.058, .054, .058), 20, 14).grad('#ff8a0c', '#fff3b0', 'z').use(GLOW).move(0, 0, .15))
for i in range(6):          # claws round the core
    a = math.pi / 3 * i
    d = V(math.sin(a), 0, math.cos(a))
    for s_ in (1, -1):
        sw(gold_(tube([d * .070 + V(0, s_ * .010, .15), d * .060 + V(0, s_ * .040, .15), d * .034 + V(0, s_ * .056, .15)], [.011, .009, 0], 6, 2, cap='none')))
sw(tube([(0, 0, -.2), (0, 0, .1)], [.023, .025], 14, 6, sharp=180).paint(BLUE).use('cloth').surface('leather', .6))
t_ = np.linspace(0, 1, 40)
a2 = t_ * 2 * np.pi * 3.5
sw(ridge(np.stack([np.cos(a2) * .0250, np.sin(a2) * .0250, -.185 + .27 * t_], 1), np.stack([np.cos(a2), np.sin(a2), 0 * a2], 1), .0076, .006, GOLD, taper=False))
for z in (-.185, .088):
    sw(gold_(ring(.028, .009, 20, 8).move(0, 0, z)))
sw(gold_(lathe([(0, -.275), (.02, -.268), (.040, -.250), (.046, -.228), (.038, -.206), (.026, -.194), (.024, -.18)], 22)))
flip2(lambda: jewel(.026, 4).move(0, -.040, -.230))
sw(gold_(spike(.085, .019, .015, lite=False).g[0]).rot(0, 180, 0).move(0, 0, -.265))
# Letters of the dawn, written by the barrier.
NODE = V((-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)).reshape(-1, 2)
RUNES = [((0, 6, 4, 8, 2),), ((1, 7), (3, 7, 5)), ((0, 4, 6), (4, 8), (4, 2)), ((1, 7), (6, 4, 8), (0, 4, 2)), ((0, 8), (6, 2)), ((1, 5, 7, 3, 1), (7, 7.0)), ((0, 6, 5, 0), (5, 2)),
         ((3, 7, 5, 1, 3),), ((1, 7), (4, 8), (1, 5))]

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
s0 = shell(kite(), nu=22, nv=20, trim=.046, lift=.022, thick=.025, out=(0, -1, 0), full=True)
s0.line([(.036, .035), (.036, .966), (.5, .966), (.964, .966), (.964, .035)], w=.0095, h=.009, col=('#c67c12', '#fff0b8'), n=64, closed=True, off=.021)      # a bead round the rim
shd(s0)
shd(shell(kite(.77, .020), nu=22, nv=20, trim=.019, lift=.011, thick=.012, out=(0, -1, 0), col=ENAMEL))
shd(shell(kite(.60, .034), nu=18, nv=18, trim=.012, lift=.007, thick=.008, out=(0, -1, 0), col=('#0b1450', '#1d3fc0')))
SZ = .10
on = lambda g, z=SZ, y=-.085: Group(g).warp(lambda v: v + np.stack([0 * v[:, 0], .9 * v[:, 0] ** 2, 0 * v[:, 0]], 1)).move(*(SHC + V(0, y, z)))
shd(on(Group(*[spike(.235 if i % 2 == 0 else .165, .042 if i % 2 == 0 else .032, .016, ('#ffe07a', '#c67c12', '#ffc53a') if i % 2 == 0 else WHITE_, lite=False, fine=2)
               .move(0, 0, .125).rot(0, 22.5 * i, 0) for i in range(16)])))
shd(on(gold_(disc(.150, .030, 44, .03))))
shd(on(ring(.146, .015, 44, 8).rot(90).grad('#ffd45a', '#fff0b8').use('metal'), y=-.098))
# The sun's face.
R = .100
b_ = lambda x, y, z, s: ball(tuple(k * R for k in s), 18, 12).move(x * R, y * R, z * R)
fc = [b_(0, .10, 0, (1.02, .42, 1.08)), b_(0, -.26, -.62, (.30, .20, .20)), tube([V(0, -.30, .42) * R, V(0, -.46, .05) * R, V(0, -.66, -.16) * R], [.11 * R, .12 * R, .16 * R], 12, 5)]
for q in (1, -1):
    fc += [b_(q * .50, -.16, -.22, (.32, .26, .28)), b_(q * .15, -.42, -.18, (.13, .13, .10)),
           tube([V(q * .10, -.36, .34) * R, V(q * .42, -.36, .50) * R, V(q * .78, -.12, .36) * R], [.09 * R, .13 * R, .05 * R], 10, 5),
           tube([V(0, -.42, -.40) * R, V(q * .16, -.38, -.385) * R, V(q * .34, -.24, -.40) * R], [.075 * R, .065 * R, .02 * R], 10, 4),
           tube([V(0, -.40, -.50) * R, V(q * .14, -.36, -.50) * R, V(q * .27, -.24, -.46) * R], [.07 * R, .06 * R, .02 * R], 10, 4)]
face = fuse(fc, voxel=.0055, smooth=4, tris=2600).use('metal', 180)
face.grad('#c67c12', '#ffd257', 'z', -R, R).tint('#8a4c0c', lambda v, n: .7 * smoothstep(-n[:, 2], .3, .85)).tint('#fff0b0', lambda v, n: .5 * smoothstep(n[:, 2], .5, .95))
fg = Group(face)
for q in (1, -1):
    fg += ball((.20 * R, .10 * R, .085 * R), 16, 10).rot(0, q * -12, 0).move(q * .40 * R, -.30 * R, .16 * R).grad('#ffb52a', '#fffbe0', 'z').use(GLOW)
shd(on(fg, y=-.112))
shd(on(blade([(-.60, 0, 0, 0), (-.46, .024, .024, .014), (-.30, .030, .030, .018), (-.10, .018, .018, .012)], ('#ffe07a', '#c67c12', '#ffc53a')), y=-.066))
for q in (1, -1):          # corner bosses
    for z, x in ((.46, .262), (-.12, .270)):
        shd(Group(gold_(disc(.036, .012, 18, .02, 2)), gem(.019, seg=10).move(0, -.018, 0)).move(*(SHC + V(q * x, .058 if z > 0 else .055, z))))
# Back: a gold spine, a leather pad and two arm straps.
bkp = Group(ball(.001, 3, 2), surf=(kite(.93, -.030), -1))
bkp.line([(.5, .06), (.5, .94)], w=.014, h=.010, n=16, back=False)
bkp.g = bkp.g[1:]
shd(bkp)
shd(Group(plate([(-.15, -.13), (.17, -.13), (.17, .14), (-.15, .14)], .03, .012, 2, 3).rot(0, 0, 180).grad(*HIDE).use('cloth').surface('leather', .7)).move(*(SHC + V(0, .035, .22))))
for x in (-.095, .10):
    P = [V(x, .045, .36), V(x, .200, .33), V(x, .262, .22), V(x, .200, .11), V(x, .045, .08)]
    shd(tube([SHC + p for p in P], [(.024, .009)] * 5, 10, 5, up=(1, 0, 0), sharp=60).paint('#7a4826').use('cloth').surface('leather', .6))
m.add(tube([(1.17, -.075, 1.845), (1.17, .135, 1.845)], .022, 12, 2).paint('#6a3c20').use('cloth').surface('leather', .6), 'hand.L')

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
             fl=(.16, -.76, .07, 16, 42), hl=(.68, -.10, 1.44), sh=(-6, -8, 55), wu=(8, -8, 1.2), wd=(8, 4, 1.2)),
    36: dict(sd=(.10, -.98, .12), hr=(-.02, -.60, 1.52), fr=(-.02, -1.94, 0, -5, 0)),
    HIT: dict(hips=(0, -1.34, -.33, 15, 0, 27), waist=(11, 0, 9), chest=(13, 0, 11), head=(0, 0, 4), sd=(.23, -.86, -.44), hr=(.04, -.60, 1.27),
              pr=(-.9, .2, -.2), hl=(.66, .06, 1.28), pl=(.7, .8, 0), sh=(6, -14, 66), fl=(.17, -.78, 0, 18, 40), wu=(30, -4, .72), wd=(28, 4, .64)),
    # hold
    40: dict(hips=(0, -1.38, -.37, 18, 0, 31), waist=(13, 0, 10), chest=(15, 0, 13), sd=(.31, -.80, -.51), hr=(.08, -.58, 1.22), hl=(.68, .12, 1.26), wu=(46, -4, .48), wd=(42, 4, .42)),
    49: dict(hips=(0, -1.36, -.35, 16, 0, 29), waist=(12, 0, 9), chest=(14, 0, 12), head=(-2, 0, 3), sd=(.31, -.80, -.50), hr=(.08, -.58, 1.22), hl=(.67, .10, 1.27),
             sh=(4, -12, 62), fr=(-.02, -1.94, 0, -5, 0), fl=(.17, -.78, 0, 18, 40), wu=(40, -4, .56), wd=(36, 4, .48)),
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
    m.finish(card=dict(clip='attack', frame=35, yaw=40, pitch=3, zoom=1.12, shift=(0, .085)), ao=.36, ao_tint='#8c7862')

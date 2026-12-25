"""egypt - what the Egypt deck shares: colours, painters for inlay, collars, feathers, linen and picture signs, and the dressed guardian.

    from egypt import *                       (put blender/decks and blender on sys.path first)
    part.brush(lambda t: collar(t, angle, way_from_the_neck, .30))
    m = Guardian('slug', 'Name', H=2.5, build='m', ...)      # human.py with a painter for every garment: m.shell(..., art=fn)

Every painter takes the brush t (see brush.py). u and v are lengths in metres on the surface; d is the way inside a cell, in metres.
"""
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from human import *
import human as _h
from forge import _stitch, _ease

LAP0, LAP, LAP2, LAP3 = '#0c1a4c', '#24489c', '#3d6fd0', '#7fb0f4'
GOLD0, GOLD1, GOLD2 = '#93591a', '#e6a930', '#ffe193'
SAND0, SAND1, SAND2 = '#a86f42', '#dfb27c', '#f6deb0'
TURQ0, TURQ, TURQ2 = '#0f6f70', '#25b5a8', '#8ce8d4'
CARN0, CARN, CARN2 = '#7a1f10', '#d24a26', '#ff9a5c'
LINEN0, LINEN = '#cda878', '#f7ecd4'
KOHL = '#0a1030'
EYE = '#ffc63a'
BLUES, GREENS, REDS, GOLDS = (LAP0, LAP, LAP2), (TURQ0, TURQ, TURQ2), (CARN0, CARN, CARN2), (GOLD0, GOLD1, GOLD2)
THREE = (BLUES, GREENS, REDS)                        # the three colours of the family, always in this order from the neck outwards


# ---------------------------------------------------------------- painters

def solid(t, stops, v, hollow=.5, tint='#3a1c4a'):
    """The five steps' first two: a gradient along v (0..1), hollows in a richer tone."""
    t.paint(t.ramp(v, stops))
    return t.shade(hollow, t.hollow, tint)


def lapis(t, v, hollow=.5):
    """Lapis lazuli: deep below, light above, with rare soft clouds."""
    solid(t, [(0, LAP0), (.45, LAP), (.8, '#2d58b6'), (1, LAP2)], v, hollow, '#1a1060')
    return t.light(.10, smoothstep(t.noise(.34, 5, 2), .35, .8), '#9cc4ff')


def stone(t, v, hollow=.5):
    """Smooth warm sandstone with faint broad layers."""
    solid(t, [(0, SAND0), (.5, SAND1), (1, SAND2)], v, hollow, '#7a2a1a')
    return t.shade(.10, t.stripes(t.wz + t.noise(.5, 3, 1) * .05, .16, .4, soft=.03), '#a0561c')


def gold(t, m=1., up=.6, v=None):
    """Painted gold where m is; v 0..1 (dark to light) or the way the surface looks."""
    v = (t.n[:, 2] * .35 + .5 + t.noise(.25, 8, 1) * .10) if v is None else v
    return t.paint(t.ramp(v, [(0, GOLD0), (.45, GOLD1), (1, GOLD2)]), m)


def ridge(t, d, width=.014, up=.007, mask=1.):
    """A thin gold ridge where |d| is near 0 (metres)."""
    m = t.soft(width / 2 - np.abs(d)) * mask
    gold(t, m)
    t.shade(.45, t.soft(width * 1.3 - np.abs(d), width * .4) * (1 - m) * mask, '#1a0a30')
    return t.raise_(up, t.soft(width / 2 - np.abs(d), width * .4) * mask)


def inlay(t, d, cols, mask=1., rim=.012, tone=None, up=.007):
    """Cells of stone between gold ridges (cloisonne). d: way inside the cell, metres; cols: (dark, mid, light), or a list of such
    with tone 0..1 choosing for each cell. Each stone is a little cushion: dark at its edge, a soft light in its upper half."""
    sets = cols if isinstance(cols[0], (tuple, list)) else [cols]
    k = np.zeros(len(t.p)) if tone is None else np.asarray(tone)
    c = [t.pick(k, [s[i] for s in sets]) for i in range(3)]
    inn = t.soft(d - rim / 2)
    deep = smoothstep(d, rim * .5, rim * 2.4)[:, None]
    gold(t, mask * (1 - inn))
    t.paint((c[0] * (1 - deep) + c[1] * deep).astype(np.float32), mask * inn)
    t.paint(c[2], mask * inn * smoothstep(d, rim * 1.6, rim * 4.5) * .35)
    return t.raise_(up, mask * (1 - t.soft(d - rim / 2, rim * .4)))


def cells(u, v, w, h, shift=0.):
    """A wall of cells w wide, h high -> (way inside, column, row). shift: every other row moves by that share."""
    r = np.floor(v / h)
    a = u / w + (r % 2) * shift
    c = np.floor(a)
    return np.minimum(.5 - np.abs(a - c - .5), 9) * w, c, r, (.5 - np.abs(v / h - r - .5)) * h


def feathers(u, v, size=.12, long=1.4):
    """Rows of round-ended feathers hanging towards lower v -> (way inside, row, number 0..1 of each, way down the feather 0..1)."""
    a, b = u / size, v / (size * long * .5)
    k = np.floor(b).astype(np.int32)

    def row(r):
        off = (r % 2) * .5
        c = np.floor(a - off).astype(np.int32)
        return a - off - c - .5, r - b, brush_hash(c, r)
    fx, fy, i1 = row(k + 2)
    gx, gy, i2 = row(k + 1)
    d = .5 - np.hypot(fx, (fy - 1) * .5)
    on = d > 0
    return np.where(on, d, np.minimum(-d, .5 - np.abs(gx))) * size, np.where(on, k + 2, k + 1), np.where(on, i1, i2), np.where(on, fy, gy) / 2


def brush_hash(c, r, seed=0):
    h = (c.astype(np.int64) * 73856093) ^ (r.astype(np.int64) * 19349663) ^ (seed * 83492791)
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 0xffff


def plumage(t, u, v, size=.12, long=1.4, mask=1., rows=None, rim=.010, shaft=True):
    """Feathers as inlay, row after row in the family's colours. rows: list of colour sets, repeated."""
    rows = rows or [BLUES, BLUES, GREENS, BLUES, BLUES, REDS]
    d, r, k, f = feathers(u, v, size, long)
    inlay(t, d, rows, mask, rim, ((r % len(rows)) + .5) / len(rows))
    if shaft:
        a = u / size - (r % 2) * .5
        x = np.abs(a - np.floor(a) - .5) * size
        t.light(.30, t.soft(.0045 - x) * t.soft(d - rim * 1.4) * mask, '#cfe2ff')
    return t


def quills(t, u, v, w, top, end, mask=1., cols=BLUES, tip=GREENS):
    """Long flight feathers side by side: u across them, v down from top to end."""
    d, c, _, _ = cells(u, v, w, 9)
    k = np.clip((v - top) / (end - top), 0, 1)
    d = np.minimum(d, (v - top))
    inlay(t, d, [cols], mask, .011)
    t.paint(tip[1], mask * t.soft(d - .012) * smoothstep(k, .74, .78))
    m = t.band(k, .75, .035, .004) * mask * t.soft(d - .004)
    gold(t, m); t.raise_(.005, m)
    a = np.abs(u / w - np.floor(u / w) - .5) * w
    t.light(.35, t.soft(.005 - a) * mask * (k < .74) * t.soft(v - top - .02), '#cfe2ff')
    return t


def bands(t, v, at, mask=1., wide=.035, rim=.012, u=None, n=.045):
    """The family's three bands in small, for arms, legs, staffs: lapis, turquoise, carnelian between gold ridges, round the middle `at`."""
    h = wide + rim
    x = (v - at) / h + 1.5
    k = np.floor(x)
    inside = t.soft(np.minimum(v - at + 1.5 * h, at + 1.5 * h - v) + rim / 2) * mask
    d = (.5 - np.abs(x - k - .5)) * h
    if u is not None:
        d = np.minimum(d, cells(u, v, n, 9)[0])
    return inlay(t, d, THREE, inside, rim, (np.clip(k, 0, 2) + .5) / 3)


def collar(t, a, v, W, mask=1., n=56, drops=True, flip=False):
    """THE SIGN OF THE FAMILY: a broad collar. a: angle round the neck (radians), v: way from the neck outwards (0 .. W, metres).
    Gold cord, a band of lapis, one of turquoise, one of carnelian, each of upright beads between gold ridges, then a row of hanging drops."""
    k = v / W
    on = t.soft(np.minimum(v, W - v)) * mask
    gold(t, on)
    q = a / (2 * np.pi) * n
    f = np.abs(q - np.floor(q) - .5)
    r_ = lambda kk, m: 1.0
    edges = (.07, .29, .51, .73) if drops else (.08, .37, .66, .94)
    for i, c in enumerate(THREE):
        lo_, hi_ = edges[i] * W, edges[i + 1] * W
        way = np.minimum(np.minimum(v - lo_, hi_ - v), (.5 - f) * 2 * np.pi * t.r / n if hasattr(t, 'r') else 9)
        inlay(t, way, c, on * t.soft(np.minimum(v - lo_, hi_ - v)), .012)
    if drops:                                                    # drops: round below, alternately lapis and turquoise
        lo_, hi_ = .75 * W, .985 * W
        w = 2 * np.pi * (t.r if hasattr(t, 'r') else W * 2) / n * 2
        qq = a / (2 * np.pi) * n / 2
        c = np.floor(qq)
        x, y = (qq - c - .5) * w, (v - lo_) / (hi_ - lo_)
        d = np.minimum(w * (.12 + .33 * np.sqrt(np.clip(y, 0, 1))) - np.abs(x), np.where(y > .62, w * .46 - np.hypot(x, (y - .62) * (hi_ - lo_) * 1.15), 9))
        d = np.minimum(d, v - lo_)
        m = on * t.soft(v - lo_)
        gold(t, m)
        inlay(t, d, [BLUES, GREENS], m * t.soft(d), .012, (c % 2 + .5) / 2)
    return t


def nemes(t, u, every=.085, mask=1., deep=.007):
    """The striped headcloth: lapis and gold, each stripe a soft fold."""
    x = u / every
    f = np.abs(x - np.floor(x) - .5) * 2                         # 0 in the middle of the blue stripe, 1 in the gold one
    t.paint(t.ramp(1 - f, [(0, LAP), (1, LAP2)]), mask)
    g = t.soft((f - .56) * every / 2) * mask
    gold(t, g, v=.35 + .55 * smoothstep(f, .56, 1))
    e = t.soft(.007 - np.abs(f - .54) * every / 2, .004) * mask
    t.shade(.5, e, '#1a0a40')
    return t.raise_(deep, smoothstep(f, .3, 1) * mask)


def pleats(t, u, every=.05, mask=1., deep=.006):
    """Linen in fine pressed pleats."""
    x = u / every
    f = x - np.floor(x)
    t.shade(.30, smoothstep(f, .55, .98) * mask, '#a8682c')
    return t.raise_(deep, f * mask)


def kohl(t, pts, view='side', width=.03, on='w', tail=None):
    """The painted line round an eye, dark with a gold edge."""
    a = t.line(pts, width + .018, view, on, taper=.3)
    gold(t, a); t.raise_(.004, a)
    return t.paint(KOHL, t.line(pts, width, view, on, taper=.4))


# ---- picture signs, all our own: each gives the way inside its strokes, in a cell from -.5 to .5, upright

def _seg(x, y, ax, ay, bx, by, r):
    ex, ey = bx - ax, by - ay
    k = np.clip(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey), 0, 1)
    return r - np.hypot(x - ax - k * ex, y - ay - k * ey)


_c = lambda x, y, cx, cy, r: r - np.hypot(x - cx, y - cy)
_e = lambda x, y, cx, cy, a, b: (1 - np.hypot((x - cx) / a, (y - cy) / b)) * min(a, b)
_any, _all = lambda *a: np.maximum.reduce(a), lambda *a: np.minimum.reduce(a)
_tri = lambda x: np.abs((x % 1) - .5) * 4 - 1
S_ = .042
SIGNS = [
    lambda x, y: _any(S_ - np.abs(np.hypot(x, y) - .29), _c(x, y, 0, 0, .10)),                                                         # sun
    lambda x, y: _all(_any(*[S_ - np.abs(y - q - .055 * _tri(x * 4)) * .8 for q in (-.2, 0, .2)]), .40 - np.abs(x)),                     # water
    lambda x, y: _any(_all(_c(x, y, -.16, .06, .36), _c(x, y, .22, .06, .36)), _seg(x, y, .03, -.2, .03, -.42, S_)),                     # reed leaf
    lambda x, y: _any(_all(S_ - np.abs(_all(_c(x, y, 0, -.20, .42), _c(x, y, 0, .30, .42)) - .02), .42 - np.abs(x)), _c(x, y, 0, .05, .10), _seg(x, y, .10, -.10, .20, -.36, S_)),  # eye
    lambda x, y: _any(_all(_c(x, y, 0, .22, .46), -_c(x, y, 0, .36, .47)), _seg(x, y, 0, -.1, 0, .36, S_ * .8), _seg(x, y, 0, .34, .2, .14, S_ * .8)),  # boat
    lambda x, y: _any(_e(x, y, .02, -.02, .27, .15), _c(x, y, -.20, .20, .10), _seg(x, y, -.2, .1, -.16, 0, .06), _seg(x, y, -.26, .2, -.38, .15, .03), _seg(x, y, .2, -.05, .40, -.16, .05), _seg(x, y, 0, -.1, 0, -.38, .03), _seg(x, y, .1, -.1, .1, -.38, .03), _seg(x, y, -.1, -.38, .16, -.38, .03)),  # bird
    lambda x, y: _any(_e(x, y, 0, -.06, .19, .27), _c(x, y, 0, .24, .11), *[_seg(x, y, q * .15, z, q * .36, z + .10, .03) for q in (1, -1) for z in (.10, -.06, -.24)]),  # beetle
    lambda x, y: _any(_all(_c(x, y, 0, .12, .36), .10 - y), _seg(x, y, -.12, -.36, .12, -.36, S_)),                                         # bowl
    lambda x, y: _any(_c(x, y, 0, .14, .16), _all(S_ - np.abs(np.hypot(x, y - .1) - .31), .16 - y), _seg(x, y, 0, -.2, 0, -.42, S_)),    # horns and disc
    lambda x, y: _any(_all(S_ * 1.1 - np.abs(y + .12 - .11 * np.sin(x * 13)) * .75, .38 - np.abs(x)), _seg(x, y, .36, -.08, .30, .26, .05), _e(x, y, .24, .28, .13, .07)),  # snake
    lambda x, y: _any(_all(S_ - np.abs(np.maximum(np.abs(x), np.abs(y)) - .32), _any(y + .2, -x)), _seg(x, y, 0, -.05, 0, .1, S_)),      # house
    lambda x, y: _any(*[_seg(x, y, 0, 0, .36 * np.sin(q * 1.2566), .36 * np.cos(q * 1.2566), S_) for q in range(5)]),                    # star
    lambda x, y: _any(_seg(x, y, -.02, -.42, -.02, .2, S_), _all(S_ - np.abs(np.hypot(x - .12, y - .2) - .14), y - .2)),                 # crook
    lambda x, y: _any(_e(x, y, 0, .12, .09, .27), *[_seg(x, y, 0, -.12, q * .3, .28, .055) for q in (1, -1)], _seg(x, y, 0, -.1, 0, -.42, S_)),  # lotus
]


def signs(t, u, v, size=.13, seed=0, only=None):
    """Picture signs in rows and columns -> (mask, soft mask for relief)."""
    c, r = np.floor(u / size).astype(np.int64), np.floor(v / size).astype(np.int64)
    x, y = u / size - c - .5, v / size - r - .5
    pool = np.array(only if only is not None else range(len(SIGNS)))
    w = pool[np.minimum((((c * 5 + r * 3 + seed) * .6180339) % 1 * len(pool)).astype(int), len(pool) - 1)]
    d = np.full(len(x), -1.)
    for i in np.unique(w):
        k = w == i
        d[k] = SIGNS[i](x[k], y[k])
    return t.soft(d * size), t.soft(d * size, .010)


def column(t, u, v, width=.15, mask=1., ground=LINEN, ink=LAP, seed=0, size=None, edge=True):
    """(v grows upwards.) One upright column of signs round u = 0 between two gold lines."""
    size = size or width * .86
    on = t.soft(width / 2 - np.abs(u)) * mask
    t.paint(ground, on)
    m, s = signs(t, u + size / 2, v, size, seed)
    k = on * t.soft(size / 2 - np.abs(u))
    t.paint(ink, m * k); t.raise_(-.006, s * k)
    if edge:
        ridge(t, np.abs(u) - width / 2, .014, .006, mask)
    return t


def sun(t, r, R, cols=(CARN0, CARN, CARN2), rays=0, a=None):
    """A sun disc: carnelian in a gold ring. r: way from the middle."""
    gold(t)
    inlay(t, R * .82 - r, cols, t.soft(R * .84 - r), .014)
    t.light(.35, smoothstep(r, R * .5, 0), '#ffd089')
    return ridge(t, r - R * .62, .012)


# ---------------------------------------------------------------- shapes

def sheet(P, UV, thick=.02, mat='bone'):
    """A thin closed body from a net of points P (n, k, 3); UV (n, k, 2) metres become t.x, t.z; t.y is 0 on its front, 1 on its back."""
    P, UV = np.asarray(P, float), np.asarray(UV, float)
    n, k = P.shape[:2]
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    th = np.broadcast_to(np.asarray(thick, float), (n, k))[..., None] / 2
    V = np.vstack([(P + N * th).reshape(-1, 3), (P - N * th).reshape(-1, 3)])
    i = np.arange(n * k).reshape(n, k)
    F = []
    for a in range(n - 1):
        for b in range(k - 1):
            F.append((i[a, b], i[a + 1, b], i[a + 1, b + 1], i[a, b + 1]))
            F.append(tuple(n * k + x for x in (i[a, b], i[a, b + 1], i[a + 1, b + 1], i[a + 1, b])))
    rim = list(i[0]) + list(i[1:, -1]) + list(i[-1, ::-1][1:]) + list(i[::-1, 0][1:-1])
    for a, b in zip(rim, rim[1:] + rim[:1]):
        F.append((a, b, b + n * k, a + n * k))
    g = Geo(V, F, mat=mat, sharp=181)                                # 181: Guardian.finish leaves it as it is
    uv = UV.reshape(-1, 2)
    g.p0 = np.vstack([np.stack([uv[:, 0], np.zeros(n * k), uv[:, 1]], 1), np.stack([uv[:, 0], np.ones(n * k), uv[:, 1]], 1)])
    return g.surface('smooth')


def slim(g, n):
    """Fewer triangles for a part with exact weights; the painting does not suffer."""
    v0, w0 = g.v.copy(), g.w
    if sum(len(q) - 2 for q in g.f) <= n:
        return g
    g.decimate(n)
    if w0 and w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)
    return g


def beast(parts, voxel=.03, smooth=8, tris=9000, mat='bone'):
    """Melts forms into one smooth body for the brush."""
    g = fuse([p.paint('#ffffff').use(mat).surface('smooth') for p in parts], voxel, smooth, tris)
    g.surface('smooth')
    return g


def almond(m, at, look, up, bone, L=.10, col=EYE):
    """The eyes of the family: a dark almond with a glowing iris. at: its middle, look: outward, up: upward."""
    n = unit(look); u = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); x = np.cross(u, n)
    a = np.linspace(0, 2 * pi, 28, endpoint=False)
    o = np.stack([cos(a) * L / 2, np.sign(sin(a)) * np.abs(sin(a)) ** 1.35 * L * .27], 1)
    put = lambda g, lift: Geo(np.asarray(at) + g.v[:, :1] * x + g.v[:, 2:] * u - (g.v[:, 1:2] - lift) * n, g.f, g.col, g.mat, 180)
    for k, c, mat, lift in ((1.0, KOHL, 'gem', 0), (.70, col, 'glow:' + col, L * .05)):
        g = flat(o * k, L * .05, L * .10).paint(c).use(mat)
        g = put(g, lift)
        if np.sum(g.normals() @ n) < 0:
            g.f = [q[::-1] for q in g.f]
        m.add(g, bone)
    g = put(flat(oval(L * .055, L * .17, 14), L * .03, L * .05).paint(KOHL).use('gem'), L * .16)
    if np.sum(g.normals() @ n) < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(g, bone)


# ---------------------------------------------------------------- the dressed guardian

class Guardian(Human):
    """human.py, but every garment has a painter: shell(..., art=fn). total: triangles of the whole body after finish()."""
    total = 31000

    def shell(s, *a, art=None, keep=False, **kw):
        super().shell(*a, **kw)
        s._wear[-1]['art'] = art
        return s

    def _shell(s, art=None, **kw):
        g = super()._shell(**kw)
        if g is not None:
            g.surface('smooth')
            if art:
                g.brush(art)
        return g

    def way(s, t, bone):
        """-> (0..1 along a limb bone, metres round it from its front, distance from its axis)"""
        a, b, _ = s.bones[bone]
        d = b - a; L = np.linalg.norm(d); d = d / L
        w = t.w - a
        k = w @ d
        f = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, f)
        x, y = w @ f, w @ sd
        return (k / L).astype(np.float32), np.arctan2(y, x) * max(float(np.median(np.hypot(x, y))), .02), L

    def limbs(s, t):
        """Which limb each pixel belongs to: {bone: mask}."""
        names = [b + q for b in ('upper', 'fore', 'thigh', 'shin') for q in ('.L', '.R')]
        d = []
        for n in names:
            a, b, _ = s.bones[n]
            e = b - a
            k = np.clip(((t.w - a) @ e) / (e @ e), 0, 1)
            d.append(np.linalg.norm(t.w - a - k[:, None] * e, axis=1))
        i = np.argmin(d, 0)
        return {n: (i == j).astype(np.float32) for j, n in enumerate(names)}

    def body(s, base=lapis, arm=True, bracer=True, greave=True, under=(74, 92)):
        """The close dress from the neck to the soles: one piece, everything on it painted: armlet, bracers, greaves, sandals.
        under: from where to where (cm) the kilt hides the legs: nothing is made there, so nothing pokes through."""
        def art(t):
            base(t, np.clip(t.wz / (s.H * .85), 0, 1) * .8 + .1 * t.n[:, 2] + .1)
            for n, on in s.limbs(t).items():
                k, u, L = s.way(t, n)
                z = k * L
                if n[:5] == 'upper' and arm:
                    bands(t, z, .52 * L, on, .026 * s.H / 2.5, .010)
                if n[:4] == 'fore' and bracer:
                    m = on * t.band(k, .66, .56)
                    t.paint(t.ramp(k, [(.38, LAP0), (.7, LAP), (.95, LAP2)]), m)
                    bands(t, z, .66 * L, on, .024 * s.H / 2.5, .010)
                    for e in (.38, .94):
                        ridge(t, (k - e) * L, .026, .009, on)
                if n[:4] == 'shin' and greave:
                    m = on * t.band(k, .52, .74)
                    t.paint(t.ramp(k, [(.15, LAP2), (.5, LAP), (.9, LAP0)]), m)
                    d = np.abs(u)
                    ridge(t, d - .045 * s.H / 2.5 * (1.25 - .5 * k), .014, .007, on * t.band(k, .5, .60))
                    for e in (.15, .24, .80, .89):
                        ridge(t, (k - e) * L, .022, .009, on)
                    bands(t, z, 9, on)
        u0, u1 = under
        s.shell(lambda c: lo(c.headless, 141 - c.z, 40 - 38 * c.sh, hi(np.abs(c.z - (u0 + u1) / 2) - (u1 - u0) / 2, c.arm)), .006, '#ffffff', None, mat='bone', relax=1, art=art)

        def shoe(t):
            y = (t.wy - s.P['ankle'][1]) / s.U
            t.paint(t.ramp(t.wz / s.U, [(0, LAP0), (.4, LAP)])).shade(.3, t.hollow, '#1a0a40')
            gold(t, t.soft(.075 * s.U - t.wz))
            for q in (-.42, -.70):
                ridge(t, (y - q - .25 * t.wz / s.U) * s.U, .05, .008)
        n0 = len(s.parts)
        s.shoes('#ffffff', '#ffffff', .02, trim=None)
        for g in s.parts[n0:]:
            g.use('bone').surface('smooth').brush(shoe)
        return s

    def corselet(s, art, low=96, off=.030, mat='bone', high=133):
        """The armour of the trunk, from the collar to the hips."""
        s.shell(lambda c: lo(c.z - low, high + 3 - c.z, c.trunk + 1.0 - .3 * np.maximum(c.z - 124, 0)), off, '#ffffff', None, mat=mat, art=art)
        return s

    def collar(s, R=26, off=.075, mat='bone', n=44, up=140.0, r0=10.5):
        """The broad collar on neck, shoulders and chest."""
        C = s.M(A(0, s.J['neck'][1], up / 100)); k = s.S / 100
        way = lambda c: np.sqrt(c.x ** 2 + (c.y - s.J['neck'][1] * 100) ** 2 + (c.z - up) ** 2)

        zz = np.linspace(.9, 1.7, 60); zw = s.M(np.stack([0 * zz, 0 * zz, zz], 1))[:, 2]
        wd = s.S * s.build['wide'] / 100

        def art(t):                                                 # back to centimetres of the person, where the edge is a true circle
            w = np.stack([t.wx / wd, t.wy / wd - s.J['neck'][1] * 100, np.interp(t.wz, zw, zz) * 100 - up], 1)
            r = np.linalg.norm(w, axis=1) - 100 * off * s.U / s.S * .35
            t.r = r * k
            y = w[:, 1] + np.where(w[:, 1] < 0, .3, -.3) * np.minimum(w[:, 2], 0)
            a = np.arctan2(w[:, 0], -y)
            v = (r - r0) * k
            collar(t, a, np.clip(v, .001, None), (R - r0) * k, n=n)
            gold(t, t.soft(.0 - v))
            t.shade(.25, t.hollow, '#1a0a30')
        s.shell(lambda c: lo(R - way(c), 139.5 - c.z), off, '#ffffff', None, mat=mat, relax=5, sink=.055, art=art)
        return s

    def kilt(s, art, length=2.1, flare=.42, z0=99, pleats=0, off=.055, prefix='sk', mat='cloth', hem=None, deep=.0, gap=0.0, nb=12):
        """One piece of cloth from the belt down. The painter gets t.a (angle, 0 = front), t.q (0 belt .. 1 hem), t.r (radius)."""
        n0 = len(s.parts)
        s.skirt(z0, length, flare, hem, gap, pleats or 12, deep, off, '#ffffff', None, None, False, prefix, nb, mat, seg=72, thick=.045)
        yc, zt = s.P['hips'][1], s.M(A(0, 0, z0 / 100))[2]

        def fn(t):
            x, y = t.wx, t.wy - yc
            t.a, t.r = np.arctan2(x, -y).astype(np.float32), np.hypot(x, y)
            t.q = (zt - t.wz) / (length * s.U)
            art(t)
            inner = (t.n[:, 0] * x + t.n[:, 1] * y) < -.02 * t.r
            t.paint(SAND0, inner * 1.0); t.shade(.4, inner * 1.0, '#6a2a1a')
        for g in s.parts[n0:]:
            g.surface('smooth').brush(fn)
        return s

    def apron(s, art, a=0.0, length=2.0, width=.7, tip=0.0, off=.13, flare=.42, z0=98, mat='cloth', prefix=None, thick=.03):
        """A hanging piece; the painter's t.x runs across, t.z down, in metres."""
        n0 = len(s.parts)
        s.panel(a, z0, length, width, ('#ffffff', '#ffffff'), None, off, flare, tip, '#ffffff', None, prefix, mat, thick)
        s.parts[n0].surface('smooth').brush(art)
        return s

    def wig(s, art, high=1.04, wide=1.0, depth=1.0, y=0.0, chin=.98, lappet=1.62, side=1.22, back=1.42, off=.13, mat='bone', inner=.26, outer=1.05):
        """The headcloth of gods: from the crown over the ears, two lappets on the chest, a broad fall on the back; the animal's head looks out of it.
        chin, lappet, side, back: how far down it reaches there, in heads from its top. The painter gets t.a (angle round the head, 0 = front),
        t.q (0 crown .. 1 lower edge), t.d (metres above the lower edge)."""
        U = s.U
        a = np.unique(np.concatenate([np.linspace(-pi, pi, 60, endpoint=False), [inner, -inner, inner + .1, -inner - .1, outer, -outer]]))
        zt = s.H - U + high * U
        yc = s.HC[1] + y * U
        aa = np.abs(a)
        e = chin + (lappet - chin) * smoothstep(aa, inner - .07, inner + .07) + (side - lappet) * smoothstep(aa, outer - .10, outer + .12) + (back - side) * smoothstep(aa, 1.75, 2.25)
        px = [0, .035, .11, .24, .42, .62, .82, 1.0, 1.2, 1.7]
        pr = [.02, .19, .34, .455, .515, .525, .515, .52, .56, .62]
        ks = np.concatenate([[0, .035, .10, .20, .32, .46], np.linspace(.60, 1, 9)])
        rows, qs = [], []

        def place(k, o=0.0):
            d = np.where(k < .5, k * 1.1, .55 + (k - .5) / .5 * (e - .55))
            r = np.interp(d, px, pr)
            z = zt - d * U
            R = np.stack([sin(a) * r * wide * (1 + .06 * np.abs(sin(a)) ** 2), -cos(a) * r * depth * np.where(cos(a) > 0, .90, 1.05)], 1) * U
            zc = (z / s.S)                                                       # monster height -> the 164 cm person, near the shoulders
            zc = np.interp(z, [s.M(A(0, 0, q))[2] for q in (.9, 1.1, 1.3, 1.45, 1.7)], [90, 110, 130, 145, 170])
            for i in np.nonzero(zc < 136.5)[0]:
                p = s.torso(a[i], zc[i], off * U)
                w = p[:2] - [0, yc]
                m_ = float(smoothstep(zc[i], 136.5, 133))
                rr = max(np.hypot(*R[i]), np.hypot(*w))
                R[i] = unit(R[i]) * (np.hypot(*R[i]) * (1 - m_) + rr * m_)
            n_ = R / (np.linalg.norm(R, axis=1, keepdims=True) + 1e-9)
            return np.column_stack([R - n_ * o * U + [0, yc], z])
        for k in ks:
            rows.append(place(k)); qs.append(k)
        rows.append(place(1.0, .03) - [0, 0, .010 * U]); qs.append(1.0)
        for k, o in ((1.0, .07), (.86, .08), (.66, .06)):                        # its inside
            rows.append(place(k, o)); qs.append(1.05)
        g = _stitch(rows, True, 180)
        n = len(a)
        q = np.concatenate([np.repeat(qs, n), [0, 1.05]])
        ed = np.concatenate([np.tile(zt - e * U, len(rows)), [0, 0]])
        g.p0 = np.stack([ed, np.concatenate([np.tile(e, len(rows)), [1, 1]]), q], 1)
        z_ = g.v[:, 2]; zn = s.M(A(0, 0, 1.40))[2]
        low = smoothstep(z_, zn + .16 * U, zn - .22 * U)
        g.w = ('map', {'head': (1 - low) ** 2, 'neck': 2 * low * (1 - low), 'chest': low ** 2}, 0)

        def fn(t):
            x, yy = t.wx, t.wy - yc
            t.a, t.r, t.q, t.d = np.arctan2(x, -yy).astype(np.float32), np.hypot(x, yy), t.z, t.wz - t.x
            art(t)
            t.shade(.75, smoothstep(t.q, 1.0, 1.03), '#140a30')
        s.add(g.paint('#ffffff').use(mat).surface('smooth').brush(fn))
        return s

    def linen(s, length=1.7, flare=.38, n=36, hem=LAP, **kw):
        """The pleated kilt with its coloured hem."""
        L = length * s.U

        def art(t):
            t.paint(t.ramp(t.q, [(0, '#e4c795'), (.5, LINEN), (1, '#fff6e2')]))
            low = L * (1 - t.q)
            pleats(t, t.a / (2 * np.pi) * n * .07, .07, t.soft(low - .13 * s.k))
            t.shade(.35, t.hollow, '#a05a2a')
            t.paint(hem, t.soft(.12 * s.k - low))
            ridge(t, low - .12 * s.k, .022 * s.k)
            ridge(t, low - .015, .036 * s.k)
        return s.kilt(art, length, flare, **kw)

    def tabard(s, length=1.6, width=.62, seed=4, flare=.38, sign=.128, ground='#ffe9b8', ink=LAP, **kw):
        """The hanging front piece: a column of signs in a lapis frame, the three bands at its foot."""
        L, w = length * s.U, width / 2 * s.U

        def art(t):
            lapis(t, 1 - t.z / L)
            column(t, t.x, -t.z, w * 1.12, t.soft(t.z - .10 * s.k) * t.soft(L * .80 - t.z), ground, ink, seed, sign * s.k)
            bands(t, t.z, L * .885, 1, .034 * s.k, .012, t.x, .05 * s.k)
            ridge(t, np.abs(t.x) - w + .012 * s.k, .026 * s.k)
            t.shade(.5, (t.y > .05) * 1.0)
        return s.apron(art, 0, length, width, 0, off=.12, flare=flare, mat='bone', **kw)

    def girdle(s, z=98.5, w=.17):
        """The belt: the three bands once more."""
        s.belt(z, w, .055, '#ffffff', None, 0, .045, 'bone')
        s.parts[-1].surface('smooth').brush(lambda t: (gold(t), bands(t, t.wz, s.M(A(0, 0, z / 100))[2], 1, .022 * s.k, .009, np.arctan2(t.wx, -t.wy) * .2, .05)))
        return s

    @property
    def k(s):
        """Size against a guardian of 2.5 m: patterns grow with the body."""
        return s.H / 2.5

    def finish(s, **kw):
        s._dress()
        for f in s._forms:
            f._dress()
        n = lambda g: sum(len(q) - 2 for q in g.f)
        solidp = [g for g in s.parts if not g.fx]
        big = [g for g in solidp if n(g) > 700 and g.sharp != 181]
        rest = sum(n(g) for g in solidp) - sum(n(g) for g in big)
        k = min(1, max(s.total - rest, 6000) / max(sum(n(g) for g in big), 1))
        for g in big:
            slim(g, int(n(g) * k))
        print('  body', sum(n(g) for g in solidp), 'triangles, effects', sum(n(g) for g in s.parts if g.fx))
        s._wear = []; s._forms = []
        return super().finish(**kw)

    # ---- posture in heads
    def pose(s, *a, **kw):
        return super().pose(*a, **kw)

    def lean(s, hips=(0, 0, 0), rot=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
        return dict(hips=dict(loc=tuple(A(*hips) * s.U), rot=rot), spine=spine, chest=chest, neck=neck, head=head, shout=dict(scale=.001))

    def feet(s, p, L, R):
        """(x, y, z, yaw, lift[, knee]) of each foot, in heads and degrees."""
        for n, (x, y, z, yaw, lift, *k) in (('leg.L', L), ('leg.R', R)):
            W = quat((0, 0, yaw)) @ quat((lift, 0, 0)); w = math.radians(yaw)
            s.place(p, n, A(x * s.U, y * s.U, s.P['ankle'][2] + z * s.U), k[0] if k else (sin(w), -cos(w), .25), W)
        return p


# ---------------------------------------------------------------- beasts on four legs

class Quad(Monster):
    """A four-legged guardian: one smooth body from its joints (left side, metres), planted feet.
    j: hips, chest, neck, head (points on the middle line); front / hind = (joint, elbow or knee, wrist or hock, toe); tail = points.
    r: thickness: belly (list of (y, z, half width, half height)), legs (four radii each)."""

    def frame(s, hips, chest, neck, head, top, front, hind, tail):
        s.bone('root', (0, 0, 0), (0, 0, .3))
        mid = (A(*hips) + A(*chest)) / 2
        s.bone('hips', hips, mid, 'root'); s.bone('spine', mid, chest, 'hips'); s.bone('chest', chest, neck, 'spine')
        s.bone('neck', neck, head, 'chest'); s.bone('head', head, top, 'neck')
        s.tail = s.chain('tail', tail, 'hips')
        for a, b, c, p, (q0, q1, q2, q3) in (('fup', 'flo', 'ffoot', 'chest', front), ('thigh', 'shin', 'hfoot', 'hips', hind)):
            s.bone(a + '.L', q0, q1, p); s.bone(b + '.L', q1, q2, a + '.L'); s.bone(c + '.L', q2, q3, b + '.L')
        s.mirror_bones()
        for n, b in (('fl', ('fup.L', 'flo.L', 'ffoot.L')), ('fr', ('fup.R', 'flo.R', 'ffoot.R')), ('hl', ('thigh.L', 'shin.L', 'hfoot.L')), ('hr', ('thigh.R', 'shin.R', 'hfoot.R'))):
            s.ik(n, b)
        s.j = dict(front=front, hind=hind, tail=tail, hips=A(*hips), chest=A(*chest), neck=A(*neck), head=A(*head))
        return s

    def hull(s, belly, fr, hr, neck=None, more=(), voxel=.02, smooth=8, tris=12000, paws=1.0):
        """Everything but the head in one skin. belly: rings from the breast to the rump; fr, hr: radii of the legs at joint, knee, ankle, toe."""
        P = [tube([(0, y, z) for y, z, _, _ in belly], [(w, h) for _, _, w, h in belly], 28, 6)]
        if neck:
            P.append(tube([p for p, _ in neck], [r for _, r in neck], 24, 6))
        for J_, r in ((s.j['front'], fr), (s.j['hind'], hr)):
            q = [A(*x) for x in J_]
            for sx in (1, -1):
                f = A(sx, 1, 1)
                P.append(tube([q[0] * f, (q[0] * .45 + q[1] * .55) * f, q[1] * f, (q[1] * .5 + q[2] * .5) * f, q[2] * f, (q[2] * .4 + q[3] * .6) * f], [r[0], (r[0] + r[1]) * .52, r[1], (r[1] + r[2]) * .52, r[2], r[2] * 1.05], 18, 5))
                P.append(ball((r[3] * paws, r[3] * 1.45 * paws, r[3] * .80), 18, 12).move(*(q[3] * f + A(0, 0, r[3] * .80 - q[3][2]))))
        P += list(more)
        g = beast(P, voxel, smooth, tris)
        g.v[:, 2] = np.maximum(g.v[:, 2], .004)
        s.body_ = ['hips', 'spine', 'chest', 'neck'] + [b + q for b in ('fup', 'flo', 'ffoot', 'thigh', 'shin', 'hfoot') for q in ('.L', '.R')]
        W = s._limbweights(g)
        g.w = ('map', W, 0)
        return s.add(g)

    def _limbweights(s, g, power=5):
        """By distance to the bones, but a leg never pulls the other side."""
        d = {}
        for n in s.body_:
            a, b, _ = s.bones[n]
            ab = b - a
            t = np.clip(((g.v - a) @ ab) / (ab @ ab), 0, 1)
            d[n] = np.linalg.norm(g.v - (a + t[:, None] * ab), axis=1) + 1e-4
            if n.endswith('.L'):
                d[n] += np.maximum(-g.v[:, 0] + .01, 0) * 4
            if n.endswith('.R'):
                d[n] += np.maximum(g.v[:, 0] + .01, 0) * 4
        m_ = np.min(list(d.values()), 0)
        w = {n: (m_ / x) ** power for n, x in d.items()}
        tot = sum(w.values())
        w = {n: x / tot for n, x in w.items()}
        k = list(w); M_ = np.array([w[n] for n in k])
        cut = np.sort(M_, 0)[-4]; M_ = np.where((M_ >= cut) & (M_ > .02), M_, 0); M_ /= M_.sum(0)
        return {n: M_[i] for i, n in enumerate(k)}

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)


def necklace(t, C, axis, W, r, n=30, at=0.0, front=(0, -1, 0), **kw):
    """The broad collar on the neck of a beast: rings round `axis` through C, spreading W metres down from `at`."""
    ax = unit(axis)
    w = t.w - np.asarray(C, float)
    f = unit(np.asarray(front, float) - ax * (np.asarray(front, float) @ ax)); sd = np.cross(ax, f)
    v = -(w @ ax) - at
    t.r = np.full(len(v), r, np.float32)
    on = t.soft(np.minimum(v, W - v))
    collar(t, np.arctan2(w @ sd, w @ f), np.clip(v, 1e-3, W - 1e-3), W, on, n=n, **kw)
    return on


# ---------------------------------------------------------------- effects: sand and soft sunlight

_show0 = show


def show(keys, bone, *k):
    """Like human.show, but a scale of three numbers means (x, y, z) of the world, for bones made by fxbone (they point up)."""
    _show0(keys, bone, *[(q[0], q[1] if np.isscalar(q[1]) else (q[1][0], q[1][2], q[1][1]), *q[2:]) for q in k])


def fxbone(m, n, at=(0, 0, .5), d=(0, 0, 1), L=.4, parent='root'):
    return m.bone(n, at, np.asarray(at, float) + unit(d) * L, parent)


to = lambda p: tuple(np.asarray(p, float) - A(0, 0, .5))          # where an effect bone (it rests at 0, 0, .5) has to go to lie at p


def sandring(R=1.0, w=.45, h=.28, seg=48, seed=0, cols=(SAND2, SAND1)):
    """A low wave of sand round the origin, soft on its inside."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    v, c, f = [], [], []
    wob = 1 + .10 * sin(a * 5 + seed) + .06 * sin(a * 11 + seed * 2)
    for r, z, al, k in ((R - w, .02, 0, 1), (R - w * .4, .5 * h, .45, .6), (R, h, .85, 0), (R + .10 * w, .45 * h, .75, .4), (R + .18 * w, .01, .35, 1)):
        v.append(np.stack([r * wob * cos(a), r * wob * sin(a), z * (.7 + .5 * np.abs(sin(a * 7 + seed)))], 1)); c.append(np.column_stack([np.tile(mix(cols[0], cols[1], k), (seg, 1)), np.full(seg, al)]))
    for i in range(4):
        for j in range(seg):
            q = (j + 1) % seg
            f.append((i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j))
    return Geo(np.vstack(v), f, np.vstack(c), 'fx', 180)


def sunring(R=1.0, w=.16, seg=64, cols=('#fff0b8', '#f0a63a'), al=.9):
    """A calm ring of sunlight in the XZ plane, facing -Y."""
    return disc_ring(R, w, seg, cols[0], cols[1], al, 0).rot(90, 0, 0)


def grains(n=14, R=.5, size=.03, seed=0, col=(SAND2, GOLD1)):
    """Round grains of sand on a ball."""
    g = None
    rs = np.random.RandomState(seed)
    for i, p in enumerate(fib(n, seed)):
        b = ball(size * rs.uniform(.6, 1.3), 6, 4).move(*(p * R * rs.uniform(.7, 1.1))).paint(col[i % 2], alpha=.95).use('fx')
        g = b if g is None else g + b
    g.sharp = 180
    return g


def swirl(R=1.0, turns=1.2, h=1.6, w=.16, seg=40, cols=(SAND2, SAND1), phase=0.0, taper=.6, al=.75):
    """A rising ribbon of sand round the axis."""
    k = np.linspace(0, 1, seg)
    a = phase + k * turns * 2 * pi
    r = R * (1 - (1 - taper) * k)
    ww = w * sin(pi * np.clip(k * .96 + .02, 0, 1)) ** .6
    v, c = [], []
    for e, q in ((-1, 0.0), (0, 1.0), (1, 0.0)):
        v.append(np.stack([r * cos(a), r * sin(a), h * k + e * ww], 1)); c.append(np.column_stack([mix(cols[0], cols[1], np.full(seg, 1 - q)), np.full(seg, al * q) * sin(pi * k) ** .5]))
    f = [(i * seg + j, i * seg + j + 1, (i + 1) * seg + j + 1, (i + 1) * seg + j) for i in range(2) for j in range(seg - 1)]
    return Geo(np.vstack(v), f, np.vstack(c), 'fx', 180)

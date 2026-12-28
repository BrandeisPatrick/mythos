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
    lambda x, y: _any(_all(_c(x, y, 0, .06, .36), .08 - y), _e(x, y, 0, .10, .13, .28), *[_e(x, y, q * .235, .10, .125, .20) for q in (1, -1)]),  # lotus: a wide cup, three petals that touch, no stalk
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


# ---------------------------------------------------------------- insects of the tomb

def scaled(fn, C, k):
    """A painter written for a part of size 1 round the origin, used on the part scaled by k and moved to C."""
    def f(t):
        keep = {n: getattr(t, n) for n in ('p', 'w', 'x', 'y', 'z', 'wx', 'wy', 'wz', 'px')}
        h0 = t.h
        t.w, t.p, t.px = ((t.w - np.asarray(C)) / k).astype(np.float32), t.p / k, t.px / k
        t.x, t.y, t.z = t.p.T
        t.wx, t.wy, t.wz = t.w.T
        t.h = np.zeros_like(h0)
        fn(t)
        h1 = t.h
        for n, v in keep.items():
            setattr(t, n, v)
        t.h = h0 + h1 * k
    return f


def royal(m, C, k0=1.0, bone='head', eye=EYE):
    # a helm, not a face: hard brow, lit slits, no mouth: two golden jaws close below the nose guard
    """The death mask of a king in the striped cloth, with beard and brow cobra. C: the middle of the mask; at k0 = 1 it is .63 m high."""
    C = np.asarray(C, float); HD = np.zeros(3)

    def put(g):
        a = g.art
        g = g.scale(k0).move(*C)
        g.art = scaled(a, C, k0) if a else None
        m.add(g, bone)
    q_ = lambda x, y, z: HD + A(x, y, z)
    sk = [ball((.235, .245, .315), 36, 26).move(*q_(0, .0, .03)), ball((.165, .150, .150), 26, 18).move(*q_(0, -.055, -.185)), ball((.062, .050, .045), 16, 10).move(*q_(0, -.180, -.285)),
          tube([q_(0, -.225, .070), q_(0, -.262, .0), q_(0, -.300, -.062), q_(0, -.262, -.092)], [(.024, .026), (.027, .030), (.036, .034), (.030, .018)], 16, 6)]
    for s_ in (1, -1):
        sk += [ball((.075, .055, .070), 16, 12).move(*q_(s_ * .125, -.150, -.075)), tube([q_(s_ * .035, -.228, .085), q_(s_ * .105, -.225, .112), q_(s_ * .185, -.150, .085)], [.018, .022, .012], 12, 5)]


    def mask(t):
        x, y, z = np.abs(t.wx), t.wy - HD[1], t.wz - HD[2]
        gold(t, 1., v=np.clip(.55 + z * .8 + .22 * t.n[:, 2] - .10 * (t.n[:, 1] > 0), 0, 1))
        t.shade(.45, t.hollow, '#6a2a10')
        F = (x, y, z)
        for pts, w in (([(.030, .096), (.105, .128), (.195, .096)], .026), ([(.030, .012), (.075, .050), (.125, .050), (.170, .022), (.235, .030)], .022), ([(.030, .012), (.080, -.004), (.130, .000), (.170, .022)], .018)):
            l = t.line(pts, w, 'front', on=F, soft=.004, taper=.5); t.paint(LAP0, l); t.raise_(.004, l)
        e_ = np.hypot((x - .105) / .085, (z - .035) / .040); dk = np.maximum(smoothstep(e_, 1.15, .55), t.soft(.060 - x) * t.soft(-.095 - z)) * (y < 0); t.paint('#0a0a1c', dk * .96); t.raise_(-.010, t.soft(.060 - x) * t.soft(-.095 - z) * (y < 0))


    put(beast(sk, .0165, 4, 7000).brush(mask))
    for s_ in (1, -1):
        slit(m, C + q_(s_ * .108, -.205, .036) * k0, (s_ * .36, -.93, .02), (s_ * 1, .25, .34), bone, .145 * k0, .17, eye)
        w_ = np.interp(np.linspace(0, 1, 16), [0, .3, .6, 1], [.014, .030, .032, .004]) * k0                                                        # the brow, a blade over each eye
        bp_ = C + spline(np.array([q_(s_ * .012, -.292, .030), q_(s_ * .055, -.262, .085), q_(s_ * .150, -.215, .130), q_(s_ * .250, -.120, .175)]), 5) * k0
        g = sweep(bp_, A(s_ * .3, -.8, .7), w_, w_ * .55 + .003, .1, 12); m.add(g.paint('#ffffff').use('metal').surface('smooth').brush(lambda t: gold(t, v=.75 + .2 * t.n[:, 2])), bone)
        J_ = [C + q_(s_ * a_, b_, c_) * k0 for a_, b_, c_ in ((.195, -.110, .02), (.165, -.205, -.09), (.112, -.262, -.20), (.040, -.292, -.36))]          # cheek guards, upright, with a dark slot between them
        sickle(m, J_, [.034 * k0, .080 * k0, .092 * k0, .008 * k0], (s_ * .62, -.78, .05), bone, thick=.045 * k0)
    br = tube([q_(0, -.185, -.300), q_(0, -.215, -.42), q_(0, -.235, -.56), q_(0, -.285, -.66)], [(.040, .034), (.043, .036), (.050, .042), (.026, .024)], 18, 6, sharp=180)


    def plait(t):
        t.paint(LAP); f = ((t.z + np.abs(t.x) * .5) / .060) % 1
        g = t.soft(.12 - np.abs(f - .5), .06); gold(t, g); t.raise_(.006, g)
        gold(t, t.soft(.035 - t.z))


    put(br.paint('#ffffff').use('bone').surface('smooth').brush(plait))

    # ---- the royal cloth: broad wings beside the cheeks, two lappets on the breast, a plait on the back
    N = 72
    an = np.linspace(-pi, pi, N, endpoint=False); aa = np.abs(an)
    # how far down each strand reaches from the crown: to the brow before the face, on the breast, over the shoulder, on the back
    T_ = .225 + (1.18 - .225) * smoothstep(aa, .70, .78) + (.92 - 1.18) * smoothstep(aa, 1.36, 1.55) + (1.24 - .92) * smoothstep(aa, 2.0, 2.6)
    top = HD[2] + .395
    ks = np.concatenate([[0, .03, .09, .18, .30], np.linspace(.42, 1, 12)])
    rows, qs = [], []


    def hang(k, o=0.0):
        d = np.where(T_ < .42, k * T_, np.where(k < .42, k / .42 * .40, .40 + (k - .42) / .58 * (T_ - .40)))
        zz = top - d
        X_, G_ = [0, .02, .06, .13, .24, .40, .62, .80, 1.0, 1.4], np.interp
        r = G_(d, X_, [.015, .10, .175, .235, .275, .315, .395, .420, .370, .33])
        side = np.abs(sin(an))
        x = sin(an) * (r * (1 + .16 * side ** 3 * G_(d, [.2, .6, .9, 1.4], [0, 1, .6, 0])) - o)
        ry = G_(d, X_, [.015, .10, .175, .235, .268, .285, .28, .29, .34, .42])
        back = G_(d, [0, .3, .8, 1.3], [0, .02, .06, .20])
        Y = -cos(an) * (ry - o + np.where(cos(an) > 0, 0, back)) + HD[1] + .045
        lap = smoothstep(d, .52, .86) * smoothstep(aa, 1.62, 1.40) * (aa > .5)      # the two lappets draw together on the breast
        xl = np.sign(an) * (.085 + np.clip((aa - .74) / .66, 0, 1) * .235)
        yl = HD[1] - .175 + o + .16 * np.clip((aa - .74) / .66, 0, 1) ** 2 + .05 * smoothstep(d, .8, 1.2)
        return np.stack([x * (1 - lap) + xl * lap, Y * (1 - lap) + yl * lap, zz], 1)


    for k in ks:
        rows.append(hang(k)); qs.append(k)
    rows.append(hang(1.0, .025)); qs.append(1.0)
    for k, o in ((1.0, .040), (.80, .045), (.55, .045)):
        rows.append(hang(k, o)); qs.append(1.05)
    g = _stitch(rows, True, 180)
    q = np.concatenate([np.repeat(qs, N), [0, 1.05]])
    ed = np.concatenate([np.tile(top - T_, len(rows)), [0, 0]])
    g.p0 = np.stack([ed, 0 * q, q], 1)


    def cloth(t):
        x, y = t.wx, t.wy - HD[1] - .045
        a = np.arctan2(x, -y); dn = top - t.wz
        fan = np.hypot(np.abs(x), dn * .9 + .02)                                  # stripes fan out from the crown, then run level on the lappets
        s = np.where(dn < .55, fan, .55 + (dn - .55) * 1.0 + np.abs(x) * .25)
        s = fan * (1 - smoothstep(dn, .45, .75)) + (dn + .10) * smoothstep(dn, .45, .75)
        nemes(t, s, .108, 1., .010)
        b = t.soft(.036 - np.abs(t.wz - HD[2] - .215 - .02 * np.cos(a))) * (np.cos(a) > .2) * 0
        e = t.soft(.045 - (t.wz - t.x)); gold(t, e); t.raise_(.008, e)
        bands(t, t.wz - t.x, .135, t.soft(-t.wy + HD[1] - .03) * t.soft(HD[2] - .5 - t.wz), .036, .014)
        t.shade(.4, t.hollow, '#1a0a40'); t.shade(.7, smoothstep(t.z, 1.0, 1.03), '#140a30')


    put(g.paint('#ffffff').use('bone').surface('smooth').brush(cloth))
    # the band on the brow and the small cobra that rises from it
    a_ = np.linspace(-1.25, 1.25, 30)
    bp = np.stack([.292 * sin(a_), HD[1] + .045 - .287 * cos(a_), HD[2] + .165 + .03 * cos(a_)], 1)
    bn = np.stack([sin(a_), -cos(a_), 0 * a_], 1)
    put(sweep(bp, bn, .036, .013, 0, 12).use('bone').surface('smooth').brush(lambda t: (gold(t), inlay(t, np.minimum(.020 - np.abs(t.x), cells(t.z, t.z, .066, 9)[0]), [BLUES, REDS, GREENS], t.soft(.022 - np.abs(t.x)) * (t.y < .05), .009, (np.floor(t.z / .066) % 3 + .5) / 3))))
    ur = tube([q_(0, -.245, .19), q_(0, -.305, .24), q_(0, -.300, .32), q_(0, -.285, .385), q_(0, -.315, .43), q_(0, -.375, .425)], [(.024, .020), (.034, .022), (.062, .020), (.040, .022), (.028, .024), (.012, .012)], 16, 6, up=(0, 1, 0), sharp=180)
    put(ur.use('bone').surface('smooth').brush(lambda t: (gold(t), inlay(t, .030 - np.hypot(t.wx, (t.wz - HD[2] - .315) * .55), REDS, t.soft(.034 - np.hypot(t.wx, (t.wz - HD[2] - .315) * .55)) * (t.n[:, 1] < 0), .010))))


def dye(t, on):
    """The brush, but it reaches only where `on` is."""
    class M:
        def __getattr__(s, n):
            return getattr(t, n)

        def paint(s, c, q=1.):
            t.paint(c, np.asarray(q, np.float32) * on); return s

        def shade(s, a, q=1., tint='#6a2f6e'):
            t.shade(a, np.asarray(q, np.float32) * on, tint); return s

        def light(s, a, q=1., tint='#fff0d8'):
            t.light(a, np.asarray(q, np.float32) * on, tint); return s
    return M()


def grow(m, k):
    """Makes a finished monster k times larger, painting, bones and movement together. Call it after the last clip."""
    m.bones = {n: (h * k, t * k, p) for n, (h, t, p) in m.bones.items()}
    for g in m.parts:
        g.v = g.v * k; g.p0 = g._p0() * k
        if g.art:
            g.art = scaled(g.art, (0, 0, 0), k)
    big = lambda v: tuple(np.asarray(v, float) * k)
    for pose in [m._stance] + [p for c in m.clips.values() for p in c['keys'].values()]:
        for q in pose.values():
            if 'loc' in q:
                q['loc'] = big(q['loc'])
    for c in m.clips.values():
        c['ik'] = {n: {f: v if np.isscalar(v) else big(v) for f, v in t.items()} for n, t in c['ik'].items()}
    for n, (b, follow, at) in m._ik.items():
        m._ik[n] = (b, follow, at if at is None else big(at))
    return m


def merged(keys, extra):
    """Two key tables in one."""
    out = {f: dict(p) for f, p in keys.items()}
    for f, p in extra.items():
        out.setdefault(f, {}).update(p)
    return out


def track(hold, move):
    """Keys of a planted foot: hold {frame: 0..1} and offsets {frame: (x, y, z)} in one table."""
    t = dict(hold)
    for f, v in move.items():
        while f in t:
            f += 1
        t[f] = v
    return t


def breastplate(t, C, r0, W, n=34, mask=1., front=(0, -1, 0), up=(0, 0, 1), **kw):
    """The broad collar on any round body: rings by the distance from a point C under the chin."""
    w = t.w - np.asarray(C, float)
    f, u = unit(front), unit(up)
    sd = np.cross(f, u) * -1
    r = np.linalg.norm(w, axis=1)
    t.r = np.maximum(r, .02)
    v = r - r0
    collar(t, np.arctan2(w @ sd, -(w @ u) + 1e-4), np.clip(v, .001, W * .999), W, t.soft(np.minimum(v + .0, W - v)) * mask, n=n, **kw)


def slit(m, at, look, out, bone, L=.10, h=.17, col=EYE, socket=True):
    """An eye that is no human eye: a narrow lit gem, pointed at both ends, in a dark socket. out: the way its outer corner points."""
    n = unit(look); x = unit(np.asarray(out, float) - n * (np.asarray(out, float) @ n)); u = np.cross(n, x)
    a = np.linspace(0, 2 * pi, 24, endpoint=False)
    o = np.stack([cos(a) * L / 2, np.sign(sin(a)) * np.abs(sin(a)) ** 1.5 * L * h * np.where(sin(a) > 0, .55, 1.0)], 1)
    at = np.asarray(at, float)
    for k, c, mat, lift in (((1.25, 1.7), KOHL, 'gem', 0), ((1.0, 1.0), col, 'glow:' + col, L * .06))[0 if socket else 1:]:
        g = flat(o * np.array(k), L * .05, L * .09).paint(c).use(mat)
        g = Geo(at + g.v[:, :1] * x + g.v[:, 2:] * u - (g.v[:, 1:2] - lift) * n, g.f, g.col, g.mat, 180)
        if np.sum(g.normals() @ n) < 0:
            g.f = [q[::-1] for q in g.f]
        m.add(g, bone)


def plate_(m, o, d, n, L, W, bone, bend=30, field=lapis, stone_=REDS, cup=.30, curl=0, pointed=.8, mirror=False, thick=.03, wide_=.40):
    """One shell of armour, grown like a wing case: pointed, domed, gold-rimmed, one stone at its root. o, d, n: root, direction, outside."""
    g = petal(np.asarray(o, float), unit(d), unit(n), L, W, bend, bud(16, pointed, .55, wide_), thick, cup, 18, curl)

    def art(t):
        k = t.z / L; w_ = W / 2 * np.interp(k, *bud(40, pointed, .55, wide_))
        field(t, np.clip(1 - .75 * k, 0, 1))
        e = np.minimum(np.minimum(w_ - np.abs(t.x), (1 - k) * L * .8), k * L + .004)
        rim = .055 * W ** .5 * .6 + .008
        t.light(.25, t.soft(.05 * W - np.abs(np.abs(t.x) - .12 * W), .05 * W) * (k < .7), '#a8ccff')
        g_ = t.soft(rim - e); gold(t, g_); t.raise_(.012, t.soft(rim - e, .012))
        if stone_:
            q = .15 * W - np.hypot(t.x, t.z - .24 * L); gold(t, t.soft(q + .02)); inlay(t, q, stone_, t.soft(q), .012)
        t.shade(.5, (t.y > .05) * 1.0, '#1a0a30')
    m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(art), bone, mirror=mirror)


def sickle(m, P, W, n, bone, mirror=False, thick=.045, field=LAP, back=1.0):
    """A curved blade of gold: P its middle line, W half widths, n the way its flat side looks; the edge lies on the inside of the curve."""
    P = spline(np.asarray(P, float), 7); W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(W)), W)
    T, S, N = frame_along(P, n)
    c = np.gradient(T, axis=0).sum(0)
    if np.sum(S * np.gradient(T, axis=0)) < 0:
        S = -S
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = s_[-1]
    ks = np.array([-1, -.6, -.1, .45, 1.])
    pts = np.stack([P + S * (W * k)[:, None] for k in ks], 1)              # along the blade, across
    uv = np.stack([np.stack([W * k, s_], 1) for k in ks], 1)
    g = sheet(pts, uv, np.outer(np.clip(W / W.max() * 1.5, .03, 1), np.array([.35, .95, 1, .6, .08]) * thick), 'metal')

    def art(t):
        w_ = np.interp(t.z, s_, W)
        gold(t, v=.35 + .5 * t.z / L)
        t.paint('#fff6d8', t.soft(t.x - w_ * .52))                       # the ground edge
        d = np.minimum(w_ * .30 - np.abs(t.x + w_ * .28), np.minimum(t.z - .05 * L, .80 * L - t.z))
        inlay(t, d, BLUES, t.soft(d + .012), .013)
    m.add(g.brush(art), bone, mirror=mirror)


def facets(m, at, r, bone, cols=(TURQ0, TURQ, TURQ2), seg=11, rings=8, turn=(0, 0, 0)):
    """A compound eye: one cut stone with flat faces."""
    g = ball(r, seg, rings, sharp=5).rot(*turn).move(*at)
    h = smoothstep(g.v[:, 2], at[2] - r[2], at[2] + r[2])
    g.col[:, :3] = ramp([(0, cols[0]), (.55, cols[1]), (1, cols[2])], h)
    m.add(g.use('gem'), bone)


class Insect(Quad):
    """Noble insects: few smooth forms, painted. Bones: root, body, then whatever the parts bring along."""

    def leg(s, k, q, r, parent='body', plant=True, bandat=.55, art=None, sides=14, foot=GOLD1, spur=1.0):
        """One leg from its joints q (left side; three or four points, the last is the tip), both sides at once."""
        q = [A(*x) for x in q]
        for n, (a, b) in enumerate(zip(q[:-1], q[1:])):
            s.bone(f'{"ulfx"[n]}{k}.L', a, b, f'{"ulfx"[n - 1]}{k}.L' if n else parent)
            s.bone(f'{"ulfx"[n]}{k}.R', a * [-1, 1, 1], b * [-1, 1, 1], f'{"ulfx"[n - 1]}{k}.R' if n else parent)
        nb = len(q) - 1
        if plant:
            for d in ('.L', '.R'):
                s.ik(k + d, (f'u{k}{d}', f'l{k}{d}', f'f{k}{d}'))
        P, R_ = [q[0]], [r[0]]
        for i in range(nb):
            P.append(q[i] * .55 + q[i + 1] * .45); R_.append((r[i] * .5 + r[i + 1] * .5) * (1.34 if i == 0 else 1.16))
            P.append(q[i + 1]); R_.append(r[i + 1])
        g = tube(P, R_, sides, 4, sharp=180)
        L = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(q[:-1], q[1:])])
        k_ = max(r) / .075

        def paintleg(t):
            z = t.z
            lapis(t, np.clip(.35 + .45 * z / L[-1] * 0 + .30 * t.n[:, 2] + .15, 0, 1))
            c = t.soft(.062 * k_ - np.abs(z - L[1])); gold(t, c); t.raise_(.012, t.soft(.062 * k_ - np.abs(z - L[1]), .012))      # one broad cuff at the knee, the rest stays plain
            gold(t, t.soft(z - L[-1] + (L[-1] - L[-2]) * .55))
        g.paint('#ffffff').use('bone').surface('smooth').brush(art or paintleg)
        s.add(g, bones=[f'{"ulfx"[n]}{k}.L' for n in range(nb)], power=8, mirror=True)
        if spur:                                                            # a golden thorn on every knee: the leg is a weapon, not a tube
            a, b = unit(q[1] - q[0]), unit(q[1] - q[2]); d = unit(a * .55 + b * .9); n_ = np.linalg.norm(q[2] - q[1]) * .36 * spur
            s.add(tube([q[1] - d * r[1] * .4, q[1] + d * n_ * .5, q[1] + d * n_ + a * n_ * .16], [r[1] * 1.02, r[1] * .62, .003], 9, 3, sharp=180).paint(GOLD1).use('bone').surface('smooth'), f'l{k}.L', mirror=True)
        return s

    def wing(s, name, E, ang, ln, nf, art, parent='body', down=(0, 1, -.25), thick=.022, split=.45, curve=.0, scallop=.09, nv=9, mat='bone', out=None, wide=1.0):
        """A pair of wings: E = leading edge from the root (left side), ang = how far the feathers lean outwards along it (degrees),
        ln = their lengths, down = the way they hang at 0 degrees. Bones name1, name2 (.L .R).
        The painter gets t.u along the edge, t.v down the feather, t.end its length there, t.k = u in 0..1, t.back."""
        S1 = np.linspace(0, 1, max(nf, 1) * 4 + 1 if nf else 41)
        E = np.array(E, float); E[:, 0] = E[0, 0] + (E[:, 0] - E[0, 0]) * wide
        E_ = spline(E, 40)
        e_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E_, axis=0), axis=1))]); WL = e_[-1]
        E_ = np.stack([np.interp(S1 * WL, e_, E_[:, i]) for i in range(3)], 1)
        xs = np.linspace(0, 1, 201); kern = np.hanning(63); kern /= kern.sum()        # soft outlines: no corner where two lengths meet
        soft_ = lambda y: np.convolve(np.pad(np.interp(xs, np.linspace(0, 1, len(y)), y), 31, 'reflect', reflect_type='odd'), kern, 'valid')
        lk = lambda y, x: np.interp(x, xs, soft_(y))
        a = np.radians(lk(ang, S1)); d0 = unit(down); o0 = unit(A(1, 0, 0) if out is None else out)
        D_ = sin(a)[:, None] * o0 + cos(a)[:, None] * d0
        L0 = lk(ln, S1); L_ = L0 * (1 - scallop * (2 * np.abs((S1 * nf) % 1 - .5)) ** 2.2) if nf else L0
        nrm = -unit(np.cross(d0, o0)); V1 = np.linspace(0, 1, nv)
        pts = np.stack([E_ + D_ * (L_ * v)[:, None] + nrm * curve * sin(v * pi) for v in V1], 1)
        uv = np.stack([np.stack([S1 * WL, L_ * v], 1) for v in V1], 1)
        g = sheet(pts, uv, (thick * (1 - .55 * V1))[None])

        def fn(t):
            t.u, t.v, t.k = t.x, t.z, np.clip(t.x / WL, 0, 1)
            t.end = lk(ln, t.k).astype(np.float32); t.WL = WL; t.back = t.soft(t.y - .5, .1)
            art(t)
        i1 = int(np.argmin(np.abs(S1 - split)))
        b_ = smoothstep(g.p0[:, 0] / WL, split - .16, split + .16)
        for sx, d in ((1, '.L'), (-1, '.R')):
            f = A(sx, 1, 1)
            s.bone(name + '1' + d, E_[0] * f, E_[i1] * f, parent); s.bone(name + '2' + d, E_[i1] * f, E_[-1] * f, name + '1' + d)
            h = g.copy()
            if sx < 0:
                h.v[:, 0] *= -1; h.f = [q[::-1] for q in h.f]
            h.w = ('map', {name + '1' + d: 1 - b_, name + '2' + d: b_}, 0); h.sharp = 181
            s.add(h.brush(fn))
        return s

    def helm(s, C, k, bone='head', w=1.0, ml=1.0, drop=.24, horn=1.0, rise=.50, jaws=1.0, crest=.16, gem=0.0, feel=1.0, eye=EYE, slitL=.25, spread_=1.0, tips=None):
        """The head of the insects of the tomb: a wedge of lapis under a hard golden brow that runs out into two swept horns, narrow lit eyes in its
        shadow, a golden nose guard, a pair of jaws. w: width; ml, drop: length and fall of the snout; horn, rise: length and height of the brow horns;
        crest: height of the comb; tips: the last two points of each horn (left side, in head heights) when a species carries its horns its own way; gem: size of the cut-stone eyes (0 = lit slits only); feel: length of the feelers, laid back; spread_: how wide the jaws stand."""
        C = A(*C); q = lambda x, y, z: C + A(x, y, z) * k
        P_ = [ball((.33 * k * w, .42 * k, .30 * k), 30, 20).move(*q(0, .04, .04)),
              tube([q(0, -.10, .02), q(0, -.38 * ml, -.05 - .25 * drop), q(0, -.66 * ml, -.10 - .8 * drop), q(0, -.80 * ml, -.14 - drop)], [(.29 * k * w, .26 * k), (.23 * k * w, .20 * k), (.14 * k * w, .13 * k), (.06 * k, .07 * k)], 24, 6)]
        for sx in (1, -1):
            P_.append(ball((.13 * k, .22 * k, .14 * k), 16, 10).move(*q(sx * .24 * w, -.16, -.12)))

        def art(t):
            x, y, z = np.abs(t.wx - C[0]) / k, (t.wy - C[1]) / k, (t.wz - C[2]) / k
            lapis(t, np.clip(.50 + z * .9 + .15 * t.n[:, 2], 0, 1))
            up = t.n[:, 2] * .9 - t.n[:, 1] * .5
            # the nose guard: gold from the tip to between the horns, then a line over the skull to the neck
            m_ = t.soft((np.interp(-y, [-.5, .10, .35 * ml, .80 * ml], [.045, .055, .11, .10]) - x) * k) * t.soft(up - .1, .1)
            gold(t, m_, v=np.clip(.6 + .5 * z, 0, 1)); t.raise_(.010 * k ** .5, m_)
            for x0 in (.17,):
                l = t.soft((.022 - np.abs(x - x0 * w)) * k) * (y > -.02) * (t.n[:, 2] > -.2); gold(t, l); t.raise_(.006, l)
            # shadow under the brow: the eyes lie in the dark
            e = np.hypot((y + .30) / .26, (z - .06) / .13); t.shade(.85, smoothstep(e, 1.15, .6) * (x > .10), '#060a24')
            lp = t.soft((.022 - np.abs(z - (-.13 - .85 * drop * np.clip(-y / ml, 0, 1)) + .05)) * k) * (y < -.12) * (np.abs(t.n[:, 2]) < .8) * (x > .05)
            t.shade(.8, lp, '#060a24'); t.raise_(-.008, lp)
            t.shade(.4, t.hollow, '#1a0a40')
        s.add(beast(P_, .036 * k, 4, 3400).brush(art), bone)
        for sx in (1, -1):                                                  # brow and horn are one piece
            B = np.array([q(sx * .035, -.60 * ml ** .5, .02), q(sx * .13 * w, -.47, .115), q(sx * .30 * w, -.27, .20), q(sx * (.42 * w + .04 * horn), .02, .26 + .12 * rise), q(sx * (.52 * w + .10 * horn), .34 * horn, .30 + .42 * rise), q(sx * (.50 * w + .06 * horn), .78 * horn, .30 + .95 * rise)])
            if tips:
                B[-2:] = [q(sx * a, b, c) for a, b, c in tips]
            p = spline(B, 5); u = np.linspace(0, 1, len(p))
            wd = np.interp(u, [0, .2, .4, .6, .8, 1], [.030, .085, .115, .095, .060, .004]) * k
            nr = np.stack([np.full(len(p), sx * .35), np.full(len(p), -.25), np.full(len(p), 1.)], 1)
            g = sweep(p, nr, wd, wd * .62 + .004, .10, 14, wd * .25)
            Lb = g.p0[:, 2].max()

            def ab(t, Lb=Lb):
                f = t.z / Lb; gold(t, v=np.clip(.40 + .5 * f + .15 * t.n[:, 2], 0, 1))
                b = t.soft((f - .56) * Lb) * t.soft((.90 - f) * Lb); t.paint(LAP, b)
                for e in (.56, .90):
                    ridge(t, (f - e) * Lb, .035 * k, .008)
            s.add(g.paint('#ffffff').use('metal').surface('smooth').brush(ab), bone)
            if gem:
                facets(s, q(sx * (.25 * w + .05 * gem), -.20 + .05 * gem, .05 + .03 * gem), (.125 * k * gem, .30 * k * gem, .125 * k * gem), bone, turn=(24, 0, -sx * 24))       # an almond, laid back under the brow
            if not gem:
                slit(s, q(sx * (.245 * w + (.17 * gem if gem else .035)), -.345 - .10 * gem, .055 + .02 * gem), (sx * .62, -.78, .10), (sx * .80, .55, .34), bone, slitL * k, .20, eye, socket=not gem)
            if jaws:
                j = jaws
                Jp = [q(sx * .17 * w, -.40 * ml, -.16 - .5 * drop), q(sx * (.20 + .16 * spread_) * w, -.58 * ml - .10 * j, -.22 - .7 * drop), q(sx * (.14 + .16 * spread_) * w, -.74 * ml - .26 * j, -.24 - .9 * drop), q(sx * .03, -.80 * ml - .42 * j, -.24 - 1.0 * drop)]
                sickle(s, Jp, [.075 * k, .105 * k, .075 * k, .004], (0, 0, 1), bone, thick=.10 * k)
            if feel:
                g = tube([q(sx * .10, -.20, .28), q(sx * .20, .06, .46), q(sx * .36, .50 * feel, .56), q(sx * .50, .95 * feel, .46), q(sx * .56, 1.35 * feel, .24)], [.040 * k, .038 * k, .034 * k, .036 * k, .003 * k], 9, 5, sharp=180)
                Lg = g.p0[:, 2].max()
                s.add(g.use('bone').surface('smooth').brush(lambda t, Lg=Lg: (lapis(t, .7 + 0 * t.z), gold(t, t.soft(t.z - Lg * .72)))), bone)
        if crest:
            a = np.linspace(0, 1, 15); sp_ = spline(np.array([q(0, -.62 * ml, -.02 - .7 * drop), q(0, -.36, .15), q(0, -.02, .33), q(0, .30, .30), q(0, .50, .16)]), 4)
            sp_ = np.stack([np.interp(a, np.linspace(0, 1, len(sp_)), sp_[:, i]) for i in range(3)], 1)
            h = crest * k * sin(pi * np.clip(a, 0, 1) ** .8) ** .8 + .004
            d_ = np.stack([0 * a, .55 + 0 * a, 1 + 0 * a], 1) / 1.14
            g = sheet(np.stack([sp_ + d_ * (h * v)[:, None] - d_ * .03 * k for v in (0, .5, 1)], 1), np.stack([np.stack([a, 0 * a + v], 1) for v in (0, .5, 1)], 1), np.array([.075, .05, .012])[None] * k, 'metal')
            s.add(g.brush(lambda t: (gold(t, v=.4 + .5 * t.z), t.paint(CARN, t.soft((.22 - np.abs(t.z - .42)) * .1) * t.soft((.30 - np.abs(t.x - .55)) * .3)))), bone)
        return s

    def visage(s, C, k, bone='head', brow=True, feel=1.0, eye=EYE, w=1.0, jw=1.0, jl=1.0, eb=1.0, es=1.0, dome=False, jaws=False, laid=False):
        """The face of the family's insects: a smooth shield of lapis with a golden mask, long kohl eyes, a sun on the brow, two feelers. Height about .9 k.
        w: width of the skull; jw, jl: width and length of the lower face; eb: size of the eye bulges; es: of the eyes; dome: eyes as round inlaid domes; jaws: two pincers; laid: feelers laid back."""
        C = A(*C)
        q = lambda x, y, z: C + A(x, y, z) * k
        P_ = [ball((.40 * k * w, .34 * k, .36 * k), 30, 20).move(*C), ball((.20 * k * jw, .22 * k, .30 * k * jl), 20, 14).move(*q(0, -.14, -.24 * jl))]
        for sx in (1, -1):
            P_.append(ball((.20 * k * eb, .23 * k * eb, .25 * k * eb), 18, 12).move(*q(sx * .31 * w, -.08, .07)))

        def face(t):
            x, y, z = np.abs(t.wx - C[0]) / k, (t.wy - C[1]) / k, (t.wz - C[2]) / k
            lapis(t, np.clip(.62 + z * .7, 0, 1))
            x0_, z0_ = x, z
            sc = w + (jw - w) * smoothstep(-z, .05, .30)                   # the drawing follows the shape of the head
            x, z = x / sc, np.where(z < 0, z / jl, z)
            F = (x, y, z); FF = ((t.wx - C[0]) / k / sc, y, z)
            px = t.px; t.px = px / k
            m_ = t.shape([(0, .21), (.10, .14), (.20, .05), (.29, -.10), (.20, -.34), (.09, -.54), (0, -.58), (-.12, -.40), (-.12, .0)], 'front', on=F, soft=.012)
            gold(t, m_, v=np.clip(.62 + .5 * z, 0, 1)); t.raise_(.006, m_)
            for lw, c in () if dome else ((.090, None), (.052, KOHL)):
                a = t.line([(.075, -.030), (.17, .085), (.29, .130), (.42, .085), (.56, .10)], lw, 'front', on=F, soft=.008, taper=.5) + t.line([(.075, -.030), (.18, -.035), (.30, .000), (.42, .085)], lw, 'front', on=F, soft=.008, taper=.5)
                a = np.clip(a, 0, 1); t.paint(c, a) if c else gold(t, a)
            for zz in (-.40, -.47):
                l = t.line([(0, zz - .03), (.07, zz), (.12, zz + .05)], .022, 'front', on=F, soft=.006); t.shade(.75, l, '#5a1a08')
            if dome:                                                       # round eyes like two bowls of turquoise in a gold ring
                cx = np.array([.31 * w, -.08, .07]); v_ = np.stack([x0_, y, z0_], 1) - cx; r_ = np.linalg.norm(v_ / np.array([.20, .23, .25]), axis=1) / eb
                e_ = np.arccos(np.clip((v_ @ unit(A(.55, -.80, .10))) / np.maximum(np.linalg.norm(v_, axis=1), 1e-3), -1, 1)) * .22 * eb * k
                on = t.soft((1.12 - np.abs(r_ - 1)) * .02) * t.soft(.30 * eb * k - e_) * (r_ > .90)
                inlay(t, .285 * eb * k - e_, GREENS, on, .040 * k); ridge(t, e_ - .20 * eb * k, .030 * k, .006, on)
            # gold lines run from the brow over the skull to the neck: the own player sees the back
            top = 1 - m_
            for x0 in (.0, .20):
                l = t.soft(.026 - np.abs(x - x0 * (1 - .4 * np.clip(-z, 0, 1)))) * top * ((z > .12) | (y > 0)); gold(t, l); t.raise_(.005, l)
            t.px = px
            if brow:
                r = np.hypot(FF[0], z - .27) * k; on = (y < .05) * 1.0
                gold(t, t.soft(.105 * k - r) * on); inlay(t, .085 * k - r, REDS, t.soft(.09 * k - r) * on, .018 * k)
            t.shade(.35, t.hollow, '#1a0a40')
        s.add(beast(P_, .042 * k, 5, 3600).brush(face), bone)
        for sx in (1, -1):
            almond(s, q(sx * (.285 * w + .10 * (eb - 1)), -.08 - (.222 if dome else .185) * eb, .055 + .02 * (eb - 1)), (sx * (.22 if dome else .52), -.95 if dome else -.85, .08), (-sx * .22, 0, 1), bone, .30 * k * es, eye)
            if jaws:
                j = tube([q(sx * .13 * jw, -.26, -.30 * jl), q(sx * .30, -.36, -.42 * jl), q(sx * .30, -.44, -.62 * jl), q(sx * .10, -.48, -.76 * jl)], [.075 * k, .080 * k, .058 * k, .008 * k], 12, 5, sharp=180)
                s.add(j.use('bone').surface('smooth').brush(lambda t: (gold(t), t.paint(LAP, t.soft(.14 * k - t.z)), ridge(t, t.z - .15 * k, .030 * k, .008))), bone)
            if feel:
                way_ = [q(sx * .15, -.06, .32), q(sx * .24, .10, .52), q(sx * .38, .42, .60 * feel), q(sx * .54, .76, .54 * feel), q(sx * .66, 1.02, .42 * feel)] if laid else None
                g = tube(way_ or [q(sx * .13, -.12, .30), q(sx * .22, -.30, .62), q(sx * .40, -.38, .92), q(sx * .66, -.28, 1.08 * feel), q(sx * .84, -.12, 1.02 * feel)], [.040 * k, .034 * k, .030 * k, .030 * k, .050 * k], 10, 5, sharp=180)
                Lg = g.p0[:, 2].max()
                s.add(g.use('bone').surface('smooth').brush(lambda t, Lg=Lg: (lapis(t, .7 + 0 * t.z), gold(t, t.soft(t.z - Lg * .74)))), bone)
        return s

    def ringed(s, P, R_, art, bones, sides=28, res=7, bead=0.0, segs=0, up=(1, 0, 0), power=5):
        """A tail or abdomen: one tube, swelling between its joints (bead) ; the painter gets t.s = metres along, t.q = 0..1, t.top."""
        P, R_ = np.asarray(P, float), np.asarray(R_, float)
        if R_.ndim == 1:
            R_ = np.stack([R_, R_], 1)
        p, r = spline(P, res), np.maximum(spline(R_, res), 0)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        if segs:
            n = segs * 6 + 1; u = np.linspace(0, d[-1], n)
            p = np.stack([np.interp(u, d, p[:, i]) for i in range(3)], 1); r = np.stack([np.interp(u, d, r[:, i]) for i in range(2)], 1)
            r = r * (1 - bead * (1 - np.abs(sin(np.linspace(0, segs * pi, n))) ** .7))[:, None]
        g = tube(p, r, sides, 1, up=up, sharp=180); L = g.p0[:, 2].max()

        def fn(t):
            t.s, t.q, t.L = t.z, np.clip(t.z / L, 0, 1), L
            art(t)
        s.add(g.paint('#ffffff').use('bone').surface('smooth').brush(fn), bones=bones, power=power)
        return s


# ---------------------------------------------------------------- the dark style: black stone, thin gold, one warm light

OBS0, OBS, OBS2 = '#030409', '#0b0e1a', '#1c2338'


def obsidian(t, v, course=0., z=None):
    """Black polished stone, blue where it takes the light; course: height of the block layers, metres."""
    t.paint(t.ramp(np.clip(v + .14 * t.noise(.9, 4, 2) - .07, 0, 1), [(0, OBS0), (.5, OBS), (1, OBS2)]))
    vein = smoothstep(np.abs(t.noise(1.1, 7, 3) - .5), .020, .0); t.paint('#6a4a1e', vein * .55)
    if course:
        f = z / course; r = np.floor(f); d = np.minimum(f - r, 1 - (f - r)) * course
        j = t.soft(.010 - d); t.shade(.9, j, '#000000'); t.raise_(-.012, j)
    return t.shade(.4, t.hollow, '#000000')


def box(z0, z1, w0, w1, y=0.):
    """A square step: half width w0 below, w1 above."""
    c = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    v = [(a * w0, b * w0, z0) for a, b in c] + [(a * w1, b * w1, z1) for a, b in c]
    return Geo(v, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], mat='bone', sharp=30).surface('smooth')


def side(t):
    """(way along the side, height, is it a side) for a step with square plan."""
    n = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    return np.where(n, t.wy, t.wx), t.wz, (np.abs(t.n[:, 2]) < .85)


INK, NIGHT, SEA, GLOSS = '#060a16', '#102446', '#1a5874', '#56b8bc'


def enamel(t, v, violet=.55):
    """Black shell under clear glaze: ink, then sea blue where it turns to the light, a breath of violet along the flanks."""
    t.paint(t.ramp(np.clip(v, 0, 1), [(0, INK), (.45, NIGHT), (.8, SEA), (1, GLOSS)]))
    t.paint('#33256e', violet * smoothstep(np.abs(t.n[:, 0]), .45, .95) * (t.n[:, 2] > -.2))
    return t.shade(.5, t.hollow, '#02030a')


def shank(m, k, q, w, parent='body', plant=True, teeth=(.35, .62, .88), long=1.0, out=None, claws=True):
    """The leg of a real insect, both sides: a swollen thigh, a thin shin with thorns, a foot of beads, two claws. q: four joints (left), w: half width.
    Bones u l f + k, as Insect.leg makes them."""
    q = [A(*x) for x in q]
    for sx, d in ((1, '.L'), (-1, '.R')):
        f = A(sx, 1, 1)
        for i, n in enumerate('ulf'):
            m.bone(f'{n}{k}{d}', q[i] * f, q[i + 1] * f, f'{"ulf"[i - 1]}{k}{d}' if i else parent)
        if plant:
            m.ik(k + d, (f'u{k}{d}', f'l{k}{d}', f'f{k}{d}'))
    chitin = lambda t: (enamel(t, .42 + .38 * t.n[:, 2], .3), t.light(.25, smoothstep(np.abs(t.n[:, 2] - .75), .2, 0), '#6fc4c8'))
    put = lambda g, b: m.add(g.use('bone').surface('smooth'), b, mirror=True)
    put(tube([q[0], q[0] * .5 + q[1] * .5, q[1]], [w * .8, w * 1.3, w * .62], 12, 4, sharp=180).paint('#ffffff').brush(chitin), f'u{k}.L')
    put(tube([q[1], q[1] * .6 + q[2] * .4, q[2]], [w * .60, w * .72, w * .52], 10, 4, sharp=180).paint('#ffffff').brush(chitin), f'l{k}.L')
    d = unit(q[2] - q[1]); o = unit(np.cross(d, (0, 1, 0))) if out is None else unit(out); o = o * np.sign(o[0] + 1e-6)
    for u in teeth:
        b = q[1] * (1 - u) + q[2] * u; L_ = w * 1.7 * long
        put(tube([b, b + o * L_ * .6 + d * L_ * .3, b + o * L_ + d * L_ * .9], [w * .36, w * .24, .002], 7, 2, sharp=180).paint(NIGHT), f'l{k}.L')
    u = np.linspace(0, 1, 13); fp = q[2][None] * (1 - u[:, None]) + q[3][None] * u[:, None]
    put(tube(fp, w * (.24 + .16 * np.abs(sin(u * 3 * pi)) ** .8) * (1 - .45 * u), 8, 1, sharp=180).paint('#1d2438'), f'f{k}.L')
    return m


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


def dense(keys, L):
    """Poses at a few frames -> a key on every frame, smooth and without overshoot. A bone that is not named rests at 0 at both ends."""
    tr = {}
    for f, p in keys.items():
        for b, k in p.items():
            for w, v in (k if isinstance(k, dict) else dict(rot=k)).items():
                tr.setdefault(b, {}).setdefault(w, {})[f] = (v,) * 3 if np.isscalar(v) else v
    out = {f: {} for f in range(L + 1)}
    for b, ws in tr.items():
        for w, t in ws.items():
            for e in (0, L):
                t.setdefault(e, (1, 1, 1) if w == 'scale' else (0, 0, 0))
            x = sorted(t); y = np.stack([pchip(x, [t[q][i] for q in x], np.arange(L + 1)) for i in range(3)], 1)
            for f in range(L + 1):
                out[f].setdefault(b, {})[w] = tuple(float(v) for v in y[f])
    return out


def sickle(R=.9, w=.27, t=.075):
    """What a cut of black glass sends out: an upright crescent, its bulge towards -Y, dark inside, its outer edge burning gold. Solid, so that it is seen from every side."""
    a = np.radians(np.linspace(-82, 82, 23)); P = np.stack([0 * a, .62 * R - R * cos(a), R * sin(a)], 1)
    g = sweep(P, A(1, 0, 0), w * cos(a * .98) ** .7 + .004, t * cos(a * .98) ** .6 + .003, 0, 10)
    k = np.clip((np.hypot(g.v[:, 1] - .62 * R, g.v[:, 2]) - R + w * .9) / (1.8 * w), 0, 1)
    g.col = np.concatenate([ramp([(0, '#1c1a3c'), (.45, '#0b1026'), (.66, '#ff8f24'), (1, '#fff0b8')], k), np.ones((len(k), 1))], 1); g.sharp = 180
    return g.use('fx')

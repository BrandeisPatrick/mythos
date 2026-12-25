"""garden - what every plant fighter of the Garden deck shares: leaves and petals as curved sheets with painted veins, stems, fruit, bark,
the eyes, the sign of the family (a ring of three pale leaves at the throat), and an actor that moves them with planted feet.

    from garden import *
    m = Monster(...); A = rig(m, hip=.6, ...)            # skeleton with hands and feet that reach for true points
    m.add(strip(path, up, W, shape).brush(leafart(L, W)), bones=[...])
    A.play('attack', 60, {0: {}, 14: {'hand.R': (..)}, ...}, hit=24)
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

_tube = tube


def tube(path, r, *a, **k):
    """forge's tube, but round and oval radii may be mixed."""
    if not np.isscalar(r):
        r = [(q, q) if np.isscalar(q) else tuple(q) for q in r]
    return _tube(path, r, *a, **k)


# ---- the colours of the family
G0, G1, G2, G3 = '#17502a', '#2f8a34', '#4fa83d', '#a6d95a'      # leaf green, from the deep to the light
PALE, PALE2 = '#eef6c4', '#cfe69a'                               # the sign, veins, undersides
DEEP = '#0c2a1c'                                                 # eye seats
EYE = '#ffe58a'
BARK0, BARK1, BARK2 = '#3b2a22', '#6f5138', '#b08a5c'
UP, FRONT = np.array([0, 0, 1.]), np.array([0, -1., 0])
sin, cos, pi = np.sin, np.cos, np.pi
A_ = lambda *q: np.array(q, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ---------------------------------------------------------------- sheets: leaves and petals
class Lay:
    """Lays a flat drawing (x across, z along, h above) over a curved midrib. nrm: roughly the way the upper side looks.
    cup: bends the sides up, 1 / radius; wave: (height, length) of a ripple along the rim, for width W; fold: the sides rise like a V."""

    def __init__(s, path, nrm, cup=0., wave=None, fold=0., W=1.):
        s.P = spline(path, 12)
        s.d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))])
        s.L, s.cup, s.wave, s.fold, s.W = s.d[-1], cup, wave, fold, W
        T = unit(np.gradient(s.P, axis=0))
        n = unit(np.asarray(nrm, float))
        N = []
        for t in T:
            n = unit(n - t * (n @ t))
            N.append(n)
        s.T, s.N = T, np.array(N)

    def __call__(s, x, z, h=0.):
        x, z, h = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, z, h)))
        at = lambda X: np.stack([np.interp(z, s.d, X[:, i]) for i in range(3)], -1)
        P, T, N = at(s.P), unit(at(s.T)), unit(at(s.N))
        P = P + T * (np.minimum(z, 0) + np.maximum(z - s.L, 0))[..., None]
        S = np.cross(T, N)
        if abs(s.cup) > 1e-4:
            a = x * s.cup
            r = 1 / s.cup - h
            X, H = np.sin(a) * r, 1 / s.cup - np.cos(a) * r
        else:
            X, H = x, h
        H = H + np.abs(x) * s.fold
        if s.wave:
            H = H + s.wave[0] * (np.abs(x) / (s.W / 2)) ** 2 * np.sin(2 * pi * z / s.wave[1] + (x > 0) * 1.3)
        return P + S * X[..., None] + N * H[..., None]


SHAPES = {  # half width 0..1 along the length 0..1
    'leaf': lambda t: np.sin(pi * np.clip(t, 0, 1) ** .72) ** .85 * (1 - .15 * t),
    'petal': lambda t: (.30 + .70 * smoothstep(t, 0, .6)) * np.sqrt(np.maximum(1 - (np.maximum(t - .62, 0) / .38) ** 2.2, 0)),
    'ray': lambda t: (.45 + .55 * smoothstep(t, 0, .4)) * np.maximum(1 - (np.maximum(t - .45, 0) / .55) ** 2.0, 0) ** .75,
    'blade': lambda t: (.30 + .70 * smoothstep(t, 0, .22)) * np.maximum(1 - (np.maximum(t - .22, 0) / .78) ** 1.5, 0) ** .9,
    'lotus': lambda t: (.42 + .58 * smoothstep(t, 0, .5)) * np.maximum(1 - (np.maximum(t - .5, 0) / .5) ** 2.4, 0) ** .7,
}


def strip(path, nrm, W, shape='leaf', cup=0., wave=None, fold=0., thick=.014, n=14, k=9):
    """A long leaf or petal. The painter sees x across, z along in metres, y = 1 on the upper side and -1 below."""
    lay = path if isinstance(path, Lay) else Lay(path, nrm, cup, wave, fold, W)
    f = SHAPES[shape] if isinstance(shape, str) else shape
    t = (1 - np.cos(np.linspace(0, pi, n))) / 2 * .55 + np.linspace(0, 1, n) * .45
    a = np.sin(np.linspace(-pi / 2, pi / 2, k))
    R, F = [], []
    for ti in t:
        w = max(float(f(np.array(ti))), .02 if ti > .5 else .10) * W / 2
        x, z, q = a * w, np.full(k, ti * lay.L), np.sqrt(np.maximum(1 - a * a, 0)) * .8 + .2
        q = q * min(1, w / thick)
        R.append(np.vstack([lay(x, z, thick / 2 * q), lay(x[-2:0:-1], z[1:-1], -thick / 2 * q[-2:0:-1])]))
        F.append(np.vstack([np.stack([x, np.where(np.abs(a) > .999, 0, 1), z], 1), np.stack([x[-2:0:-1], np.full(k - 2, -1.), z[1:-1]], 1)]))
    from forge import _stitch
    g = _stitch(R, True, 180, F)
    g.shape_ = (f, W, lay.L)
    return g.use('bone').surface('smooth').paint('#ffffff')


def disc(outline, path, nrm, rings=6, seg=48, thick=.016, cup=0., wave=None, fold=0., bump=0.):
    """A broad leaf from any outline that is star shaped about (0, 0): outline(angle) -> radius, angle 0 along the midrib.
    (0, 0) lies on the path's beginning; what is behind it hangs back. The painter sees the same coordinates as in strip."""
    lay = path if isinstance(path, Lay) else Lay(path, nrm, cup, wave, fold, 1.)
    A = np.linspace(-pi, pi, 1441)
    q = outline(A)
    way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(q * np.sin(A)), np.diff(q * np.cos(A))))])
    half = np.interp(0, A, way)                                        # points at equal steps along the rim; one of them is the tip
    a = np.concatenate([np.interp(np.linspace(half, way[-1], seg // 2, endpoint=False), way, A), np.interp(np.linspace(0, half, seg - seg // 2, endpoint=False), way, A)])
    r = outline(a)
    R, F = [], []
    in_ = np.append(np.linspace(0, .95, rings + 1), 1.)
    for sd, qs in ((1, in_), (-1, in_[::-1][1:])):
        for q in qs:
            if q == 0:
                R.append(lay(np.zeros(1), np.zeros(1), thick / 2 * sd)), F.append(A_([0, sd, 0]))
                continue
            x, z = r * q * np.sin(a), r * q * np.cos(a)
            h = 0 if q == 1 else thick / 2 * sd * math.sqrt(1 - .8 * q ** 6)
            R.append(lay(x, z, h + bump * q * (1 - q) * 4)), F.append(np.stack([x, np.full(seg, 0. if q == 1 else sd), z], 1))
    from forge import _stitch
    g = _stitch(R, False, 180, F)
    # _stitch turns closed bodies outwards by volume; a thin sheet has hardly any, so ask the upper middle itself
    if g.normals()[0] @ lay.N[0] < 0:
        g.f = [q[::-1] for q in g.f]
    return g.use('bone').surface('smooth').paint('#ffffff')


def heart(L, W, back=.20):
    """Outline of a heart-shaped leaf: L from the stalk to the tip, W wide; its two lobes hang back by the share `back`."""
    ang = np.radians([0, 9, 24, 45, 70, 95, 120, 143, 160, 172, 180])
    rad = np.array([1, .90, .70, W / L * .66, W / L * .53, W / L * .50, W / L * .50, W / L * .42 + back * .35, back * 1.35, back * .85, back * .35]) * L
    d = np.linspace(0, pi, 361)
    r = np.interp(d, ang, rad)
    for _ in range(3):
        q = np.pad(r, 14, mode='reflect'); r = np.convolve(q, np.hanning(29) / np.hanning(29).sum(), 'valid')
    r = r + (L - r[0]) * np.exp(-(d / .10) ** 1.2)                     # a drawn-out tip
    return lambda a: np.interp(np.abs(a), d, r)


# ---- the painters of leaf and petal
def _line(t, d, w):
    """A drawn line where |d| (metres) is below w / 2."""
    return t.soft(w / 2 - np.abs(d), .002)


def leafart(L, W, veins='pinnate', cols=(G0, G1, G3), vein=PALE2, under=PALE2, pairs=6, slope=.75, vw=.012, rim=PALE2, edge=None, speck=0, stripe=None, extra=None, mid=.026, quilt=.35):
    """Paints a leaf. veins: pinnate, parallel or palmate. edge(x, z) -> metres to the rim, for the pale line along it."""
    def fn(t):
        x, z, ax = t.x, t.z, np.abs(t.x)
        up = t.soft(t.y, .05)
        w = np.interp(z / L, np.linspace(0, 1, 60), np.maximum(SHAPES['leaf'](np.linspace(0, 1, 60)), .05)) * W / 2
        t.paint(t.ramp(z / L + .25 * ax / (W / 2), [(-.2, cols[0]), (.05, cols[0]), (.50, cols[1]), (1.12, cols[2])]))
        if veins == 'pinnate':
            sp = L / (pairs + 1.)
            ph = (z - slope * ax - .5 * ax * ax / W + .3 * sp) / sp
            d = (np.abs(ph % 1 - .5) - .5) * -sp / math.hypot(1, slope)          # metres to the next side vein
            taper = np.clip(1 - ax / (W * .56), .15, 1)
            v = t.soft(vw / 2 * taper - d, .002)
            t.shade(quilt, np.exp(-(d / (sp * .14)) ** 2), cols[0]).light(.16 * quilt / .35, smoothstep(d, sp * .16, sp * .36) * up, '#f4ffb0')
            t.raise_(.006, smoothstep(d, 0, sp * .3) * up)
        elif veins == 'parallel':
            u = x / np.maximum(w, .01) * pairs
            d = np.abs(u % 1 - .5)
            v = smoothstep(d, .40, .5) * .5
            t.shade(quilt, smoothstep(d, .2, .5), cols[0]).raise_(.003, 1 - smoothstep(d, .2, .5))
        else:                                                                     # palmate: from the stalk out to every lobe
            a, r = np.arctan2(x, z), np.hypot(x, z)
            v, dm = 0, 9.
            for b in palm(pairs):
                da = np.angle(np.exp(1j * (a - b)))
                q, p = r * np.cos(da), np.abs(r * np.sin(da))
                on = np.abs(da) < 1.2
                d = np.where(on, p, 9)
                dm = np.minimum(dm, d)
                v = np.maximum(v, t.soft(vw * .8 * np.clip(1.3 - r / L, .3, 1) - d, .002))
                sp = L / 5
                ph = (q - .8 * p) / sp
                e = np.abs(ph % 1 - .5) * sp
                near = np.abs(da) < (.32 if b != pi else .4)
                v = np.maximum(v, t.soft(vw * .3 - (sp / 2 - e), .002) * near * .7)
            t.shade(quilt, np.exp(-(dm / .05) ** 2), cols[0])
            t.raise_(.005, smoothstep(dm, 0, .06))
        if stripe:                                                                 # a variegated band beside the midrib
            t.paint(stripe, t.soft(w * .30 - np.abs(ax - w * .45), .004) * up * .85)
        if veins != 'palmate':
            v = np.maximum(v, t.soft(mid / 2 * np.clip(1.1 - z / L, .2, 1) - ax, .002))
        t.paint(vein, v * .9).raise_(.004, v)
        t.paint(under, (1 - up) * .55)
        if rim and edge:
            t.paint(rim, t.soft(.011 - edge(x, z), .002) * .9)
        if speck:
            s, _ = t.spots(.075, .010, 3, on=(x, z, z * 0), vary=.5)
            t.light(.45 * speck, s * up * smoothstep(z / L, .2, .5), '#fbffd8')
        t.light(.12, np.exp(-((z / L - .62) / .16) ** 2) * up * (1 - v))
        t.shade(.35, smoothstep(t.hollow, .35, 1), cols[0])
        if extra:
            extra(t)
    return fn


def palm(n):
    """The angles of the main veins of a palmate leaf with n lobes."""
    return {5: (0, .95, -.95, 1.95, -1.95), 7: (0, .62, -.62, 1.25, -1.25, 1.95, -1.95), 3: (0, .55, -.55)}[n]


def petalart(L, W, cols, streak=None, under=None, speck=None, base=.35, tip=None, lines=9, amount=.35, eye=None):
    """Paints a petal. cols from the claw to the tip; fine streaks fan out from the claw; speck: colour of freckles near the claw."""
    def fn(t):
        q = t.z / L
        x = t.x / (W / 2)
        up = t.soft(t.y, .05)
        t.paint(t.ramp(q + .10 * np.abs(x), [(i / (len(cols) - 1), c) for i, c in enumerate(cols)]))
        u = x / (.35 + .65 * smoothstep(q, 0, .65)) * lines / 2
        d = np.abs(u % 1 - .5)
        s = smoothstep(d, .36, .5) * (1 - smoothstep(q, .55, .95))
        t.paint(streak or cols[0], s * amount).raise_(.0035, 1 - smoothstep(d, .15, .5))
        t.shade(.25, np.exp(-(x / .07) ** 2) * (1 - smoothstep(q, .6, .95)), cols[0])
        if eye:
            t.paint(eye, 1 - smoothstep(q + .06 * np.cos(u * 2 * pi), base * .7, base))
        if speck:
            m_, _ = t.spots(.055, .010, 7, on=(t.x, t.z, t.z * 0), vary=.5)
            t.paint(speck, m_ * (1 - smoothstep(q, base, base + .3)) * up * .85)
        if tip:
            t.paint(tip, smoothstep(q + .16 * np.abs(x), .86, 1.06))
        if under:
            t.paint(under, (1 - up) * .6)
        t.light(.18, np.exp(-((q - .70) / .13) ** 2) * up)
        t.shade(.35, smoothstep(t.hollow, .4, 1), cols[0])
    return fn


def sign(t, ang, s, size=.16, on=1., col=PALE, turn=0., wide=.66):
    """The sign of the family: three pale leaves in a ring. ang: angle about the throat (0 = front), s: metres from the throat outwards."""
    b = np.angle(np.exp(3j * (ang + turn))) / 3                                    # -60..60 degrees, one leaf each
    q = s / size
    wd = np.where((q > 0) & (q < 1), np.maximum(np.sin(pi * np.clip(q, 0, 1) ** .66), 0) ** .95, -.2) * wide
    x = b * 3 / pi                                                                 # -1..1 within a third
    d = (wd - np.abs(x)) * size * .55
    lf = t.soft(d, .003) * on
    t.shade(.55, t.soft(d + .018, .008) * (1 - lf) * on, G0)
    t.paint(t.ramp(q, [(0, '#b9dc7c'), (.35, col), (.8, col), (1, '#d3ea9c')]), lf).raise_(.007, t.soft(d, .012) * on)
    r = np.maximum(t.soft(.006 - np.abs(x) * size * .55, .002), t.soft(.0045 - np.abs(((q * 4 - np.abs(x) * 2.2) % 1) - .5) * size / 4, .002) * .6)
    t.paint('#4a8a34', r * lf * (q < .9) * .9)
    band = t.band(s, -.004, .020, .003) * on
    t.paint(col, band)
    return t


def stemart(cols=(G0, G1, G2), z0=0., z1=1.5, every=.05, axis='z', at=(0, 0), extra=None, on='w', tint=.30):
    """A living stem: gradient, soft ribs along it, small pale pores, a band of light on the shoulder."""
    def fn(t):
        t.paint(t.ramp(t.wz, [(z0, cols[0]), ((z0 + z1) / 2, cols[1]), (z1, cols[2])]))
        t.shade(tint, smoothstep(t.hollow, .25, .9), cols[0])
        q = t.noise(every * .7, 4, 1, on=on, stretch=(1, 1, 16))
        t.shade(.34, smoothstep(q, .1, .7), cols[0]).light(.20, smoothstep(-q, .25, .75), '#d8f58a').raise_(.004, smoothstep(-q, -.2, .6))
        t.light(.15, smoothstep(t.n[:, 2], .45, .95), '#f2ffb8')
        if extra:
            extra(t)
    return fn


# ---------------------------------------------------------------- faces and small things
class Skin:
    """The surface of a finished part, to lay eyes and marks on it."""

    def __init__(s, *parts):
        g = parts[0]
        for p in parts[1:]:
            g = g + p
        s.b = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)

    def hit(s, o, d):
        p, n, _, _ = s.b.ray_cast(Vector(o), Vector(d))
        if p is None:
            p, n, _, _ = s.b.find_nearest(Vector(o) + Vector(d))
        return np.array(p), np.array(n)

    def decal(s, outline, lift=.006, dome=.01, rings=4, d=(0, 1, 0), y=-5.):
        """A thin domed patch of the outline [(x, z)...] pressed onto the surface from the front."""
        o = spline(np.vstack([outline, outline[:1]]), 5)[:-1]
        if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
            o = o[::-1]
        c = o.mean(0)
        R = []
        for i, q in enumerate(np.linspace(1, 0, rings + 1)):
            R.append(np.array([(lambda pn: pn[0] - A_(*d) * (lift * (i > 0) + dome * math.sqrt(1 - q * q)))(s.hit((x, y, z), d)) for x, z in (c + (o - c) * q if q else c[None])]))
        from forge import _stitch
        g = _stitch(R, False, 180)
        if g.normals()[-1] @ A_(*d) > 0:
            g.f = [q[::-1] for q in g.f]
        return g


def almond(x, z, w, h, slant=0.):
    """The eye of the family: narrow, its outer corner higher, a sharp inner corner."""
    p = np.array([(-.5, -.18), (-.2, .28), (.18, .5), (.5, .42), (.36, -.02), (.05, -.36), (-.25, -.36)]) * [w, h]
    c, s = math.cos(math.radians(slant)), math.sin(math.radians(slant))
    return p @ np.array([[c, s], [-s, c]]) + [x, z]


def eyes(m, skin, x, z, w, h, bone='head', slant=14, lift=.006, col=EYE, y=-5.):
    """Two lit almond eyes; each has a bone of its own, so that it can close."""
    for q, n in ((1, '.L'), (-1, '.R')):
        p, _ = skin.hit((q * x, y, z), (0, 1, 0))
        m.bone('eye' + n, p + A_(0, .03, 0), p + A_(0, .03, .1), bone)
        o = almond(x, z, w, h, slant) * [q, 1]
        g = skin.decal(o, lift, h * .16, y=y)
        c = o.mean(0)
        r = np.hypot((g.v[:, 0] - c[0]) / w, (g.v[:, 2] - c[1]) / h) * 2
        g.col[:, :3] = mix('#fffbe0', col, smoothstep(r, .05, .55))
        m.add(g.use('glow:' + col), 'eye' + n)


def eyeseat(t, x, z, w, h, slant=14, col=DEEP, grow=1.55, on=1.):
    """The dark painted seat round both eyes, with a pale line above it like a brow."""
    for q in (1, -1):
        o = almond(x, z, w * grow, h * grow * 1.25, slant) * [q, 1]
        k = t.shape(o, soft=.006) * on
        t.shade(.6, t.shape(o, grow=.03, soft=.03) * on, G0)
        t.paint(col, k).raise_(-.008, t.shape(o, soft=.015) * on)
    return t


def tendril(p0, d0, L, R=.10, turns=2.5, r=.012, up=(0, 0, 1), n=44, straight=.45):
    """A climbing tendril: runs out, then winds into an open spiral."""
    d0 = unit(d0)
    s = unit(np.cross(d0, up)); u = np.cross(s, d0)
    q = np.linspace(0, 1, n)
    k = np.clip((q - straight) / (1 - straight), 0, 1)
    a = k * turns * 2 * pi
    rr = R * (1 - .72 * k)
    P = np.asarray(p0) + np.outer(q.clip(0, straight) / straight * L, d0) + np.outer(sin(a) * rr, d0) + np.outer(R * smoothstep(k, 0, .01) * 0 + (R - cos(a) * rr) * (k > 0), u) + np.outer(k * R * .5, s)
    return tube(P, r * (1 - .7 * q) + .002, 7, 1, sharp=180)


# ---------------------------------------------------------------- effects: calm, short, made of leaves
def fxring(R=1., w=.12, c0='#e9ffb0', c1=G2, a0=.75, seg=56):
    """Flat ring of light about Z, soft on both sides."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    v, f, c = [], [], []
    for r, al, k in ((R, 0, 0), (R - w * .25, a0, 0), (R - w, 0, 1)):
        v.append(np.stack([r * cos(a), r * sin(a), 0 * a], 1))
        c.append(np.tile(np.append(mix(c0, c1, k), al), (seg, 1)))
    for q in range(2):
        f += [(q * seg + i, q * seg + (i + 1) % seg, (q + 1) * seg + (i + 1) % seg, (q + 1) * seg + i) for i in range(seg)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


_far = {}


class Monster(Monster):
    """Effects far from the body rest inside it while they are hidden, so that the monster's measured size stays true."""

    def add(s, geo, bone=None, *a, **k):
        if bone in _far:
            geo = geo.copy().move(*-_far[bone])
        if geo.art and not geo.grain:                                       # matt wax: nothing of a plant shines like lacquer unless its script says so
            geo = geo.copy().tile('hide', plain=True)
        return super().add(geo, bone, *a, **k)


def fxbone(m, name, p, d=(0, 0, 1), L=.3):
    """The bone of an effect that is modelled at p; show() takes its keys relative to p."""
    p = np.asarray(p, float)
    if np.hypot(p[0], p[1]) > .5 or p[2] > 1.6:
        home = A_(0, 0, min(p[2], 1.))
        _far[name], p = p - home, home
    return m.bone(name, p, p + unit(d) * L, 'root')


def petals_fx(m, name, at, n, L, W, art, shape='leaf', r0=.05):
    """n small leaves or petals, each on its own hidden bone at `at` -> [(bone, way it flies)]."""
    out = []
    for i in range(n):
        a = 2 * pi * (i + .5) / n
        d = unit(A_(cos(a), .25 * sin(3 * a), sin(a) * .8 + .25))
        b = fxbone(m, f'fx_{name}{i}', at)
        s = unit(np.cross(d, A_(.2, 1, .3)))
        p = A_(*at) - d * L / 2
        g = strip([p, p + d * L * .5 + s * L * .1, p + d * L], s, W, shape, cup=1.5, thick=.010, n=7, k=5)
        g.fxbody = True
        m.add(g.brush(art), b)
        out.append((b, d))
    return out


# ---------------------------------------------------------------- the actor
quat = lambda r: Euler([math.radians(v) for v in r], 'XYZ').to_quaternion()
deg = lambda q: tuple(math.degrees(v) for v in q.to_euler('XYZ'))
V = lambda p: Vector([float(a) for a in p])


def frame(z, y):
    """Rotation matrix whose z looks along z and whose y is as near as possible to y."""
    z = V(z).normalized()
    y = V(y)
    y = (y - z * y.dot(z))
    y = y.normalized() if y.length > 1e-6 else z.orthogonal().normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed()


def pchip(x, y, q):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return float(y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    s = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            s[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = min(max((q - x[i]) / h[i], 0), 1)
    return float(y[i] * (1 + 2 * t) * (1 - t) ** 2 + s[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + s[i + 1] * h[i] * t * t * (t - 1))


class Actor:
    """Poses are dicts of numbers; what a key leaves out keeps the value of `ready`.
      'bone': (x, y, z)       turn in degrees, about the monster's own axes, on top of its parent
      '@bone': (x, y, z)      shift in metres;   '*bone': n or (x, y, z)   scale
      'hand.L': (x, y, z)     true point the hand goes to (it travels with the root);  'pole.L' the way the elbow points
      'tip.L', 'palm.L'       the true way the hand's own axis and back look (rest: see grip); left out = the hand follows the forearm
      'foot.L': (x, y, z)     true point of the ankle; 'knee.L' the way the knee points; 'sole.L' the foot's own turn"""

    def __init__(s, m, arms=('L', 'R'), legs=('L', 'R')):
        s.m, s.arms, s.legs = m, arms, legs
        s.ready, s.soft, s.grip = {}, [], {}
        s.pole0 = {}                                       # a limb whose joint rests bent another way: leg -> its way at rest
        s.hinge = {}                                       # petals that open and close: bone -> (axis, angle when shut, group, lag)

    def rest(s):
        s.h = {b: V(q[0]) for b, q in s.m.bones.items()}
        s.t = {b: V(q[1]) for b, q in s.m.bones.items()}
        s.par = {b: q[2] for b, q in s.m.bones.items()}
        s.order = [b for b in s.m.bones if not b.startswith('fx')]

    def _limb(s, D, pos, out, up, lo, end, target, pole, pole0):
        """Two bones reach for a point."""
        a, b, c = s.h[up], s.h[lo], s.h[end]
        P, par = pos[up], s.par[up]
        l1, l2 = (b - a).length, (c - b).length
        d = V(target) - P
        r = min(max(d.length, abs(l1 - l2) + 1e-3), (l1 + l2) * .9995)
        u = d.normalized()
        pole = V(pole)
        pole = (pole - u * pole.dot(u)).normalized()
        x = (l1 * l1 + r * r - l2 * l2) / (2 * r)
        K = P + u * x + pole * math.sqrt(max(l1 * l1 - x * x, 0))
        E = P + u * r
        D[up] = (frame(K - P, pole) @ frame(b - a, pole0).transposed()).to_quaternion()
        D[lo] = (frame(E - K, pole) @ frame(c - b, pole0).transposed()).to_quaternion()
        out[up] = D[par].inverted() @ D[up]
        out[lo] = D[up].inverted() @ D[lo]
        pos[lo], pos[end] = K, E

    def solve(s, p):
        """-> the turn of every bone against its parent, and against the world."""
        D, pos, out, done = {}, {}, {}, set()
        lead = {}
        for q in s.arms:
            if f'hand.{q}' in p:
                lead[f'arm1.{q}'] = ('arm1.' + q, 'arm2.' + q, 'hand.' + q, p[f'hand.{q}'], p.get(f'pole.{q}', ((.8 if q[0] == 'L' else -.8), .7, -.5)), (0, 1, 0))
        for q in s.legs:
            if f'foot.{q}' in p:
                lead[f'leg1.{q}'] = ('leg1.' + q, 'leg2.' + q, 'foot.' + q, p[f'foot.{q}'], p.get(f'knee.{q}', ((.35 if q[-1] == 'L' else -.35), -1, 0)), s.pole0.get(q, (0, -1, 0)))
        for b in s.order:
            par = s.par[b]
            if b in done:
                continue
            if par is None:
                D[b], pos[b] = quat(p.get(b, (0, 0, 0))), s.h[b] + V(p.get('@' + b, (0, 0, 0)))
                out[b] = D[b]
                continue
            if b not in pos:
                pos[b] = pos[par] + D[par] @ (s.h[b] - s.h[par] + V(p.get('@' + b, (0, 0, 0))))
            if b in lead:
                e = lead[b]
                to = pos['root'] + D['root'] @ (V(e[3]) - s.h['root'])         # points and poles travel with the root
                s._limb(D, pos, out, *e[:3], to, D['root'] @ V(e[4]), e[5])
                done |= {b, lead[b][1]}
                continue
            if b in s.hinge:
                ax, an, gr, lag = s.hinge[b]
                v = p.get('%' + gr, (0, 0, 0))[0]
                out[b] = Quaternion(V(ax), math.radians(an * v + lag * max(0, min(v, 1)) * (1 - max(0, min(v, 1)))))
                D[b] = D[par] @ out[b]
                continue
            k, _, q = b.partition('.')
            if k == 'hand' and f'tip.{q}' in p:
                z0, y0 = s.grip.get(q, ((0, 0, 1), (0, 1, 0)))
                D[b] = D['root'] @ (frame(p[f'tip.{q}'], p.get(f'palm.{q}', (0, 1, 0))) @ frame(z0, y0).transposed()).to_quaternion()
                out[b] = D[par].inverted() @ D[b]
            elif k == 'foot' and b in p:
                D[b] = D['root'] @ quat(p.get(f'sole.{q}', (0, 0, 0)))
                out[b] = D[par].inverted() @ D[b]
            else:
                out[b] = quat(p.get(b, (0, 0, 0)) if k not in ('hand', 'foot') else (0, 0, 0))
                D[b] = D[par] @ out[b]
        return out, D, pos

    def follow(s, bones, gain=.5, lag=2.5, sway=3., axis='x', cycles=1, phase=0., most=40):
        """These bones, one hanging on the other, swing after the body and breathe."""
        s.soft.append(dict(bones=bones, gain=gain, lag=lag, sway=sway, axis='xyz'.index(axis), cycles=cycles, phase=phase, most=most))

    def play(s, name, L, keys, fx=(), loop=False, step=2, live=None, blink=(), fxkeys=None, **events):
        s.rest()
        full = {f: dict(s.ready) | dict(k) for f, k in keys.items()}
        full.setdefault(0, dict(s.ready)); full.setdefault(L, dict(full[0]) if loop else dict(s.ready))
        names = {n for k in full.values() for n in k}
        base = lambda n: s.ready.get(n, (1, 1, 1) if n[0] == '*' else (0, 0, 0))
        tab, x = {}, sorted(full)
        for n in names:
            tab[n] = [np.broadcast_to(np.asarray(full[f].get(n, base(n)), float), 3) for f in x]

        def at(f):
            f = f % L if loop else min(max(f, 0), L)
            p = {n: tuple(pchip(x, [q[i] for q in t], f) for i in range(3)) for n, t in tab.items()}
            for w in s.idle_(f / L * 2 * pi, 1. if loop else math.sin(pi * f / L)):
                n, d = w
                p[n] = tuple(np.array(p.get(n, (0, 0, 0))) + d)
            if live:
                live(p, f)
            return p
        out = {}
        memo = {}
        sv = lambda f: memo.setdefault(round(f, 2), s.solve(at(f)))
        for f in sorted(set(range(0, L + 1, step)) | {L} | set(keys)):
            p = at(f)
            loc, D, pos = sv(f)
            loc = dict(loc)
            for c in s.soft:
                par = s.par[c['bones'][0]]
                for i, b in enumerate(c['bones']):
                    q = D[par].inverted() @ sv(f - c['lag'] * (i + 1))[1][par]
                    if q.w < 0:
                        q.negate()
                    ang = q.angle * c['gain'] / (1 + .3 * i)
                    ang = min(ang, math.radians(c['most']))
                    q = Quaternion(q.axis, ang) if ang > 1e-4 else Quaternion()
                    env = 1 if loop else math.sin(pi * f / L)
                    r = [0, 0, 0]
                    r[c['axis']] = env * c['sway'] * math.sin(2 * pi * c['cycles'] * f / L - .8 * i + c['phase'])
                    loc[b] = q @ quat(r) @ loc[b]
            row = {}
            for b in s.order:
                e = dict(rot=deg(loc[b]))
                if '@' + b in p:
                    e['loc'] = p['@' + b]
                if '*' + b in p:
                    e['scale'] = tuple(max(v, .001) for v in p['*' + b])
                row[b] = e
            for f0 in blink:
                k = max(0, 1 - abs(f - f0) / 3)
                if k > 0:
                    for n in ('eye.L', 'eye.R'):
                        if n in row and 'scale' not in row[n]:
                            row[n]['scale'] = (1, 1 - .92 * k, 1)
            for n in ('eye.L', 'eye.R'):
                if n in row and blink and 'scale' not in row[n]:
                    row[n]['scale'] = 1
            out[f] = row
        for f, k in (fxkeys or {}).items():
            out.setdefault(f, {}).update(k)
        s.m.clip(name, L, out, fx=list(fx), loop=loop, **events)

    def idle_(s, w, e):
        return ()


def show(K, bone, *k):
    """Keys of an effect bone: (frame, scale, loc, rot)..."""
    b0 = k[0][0]
    K.setdefault(max(b0 - 1, 0), {})[bone] = dict(scale=HIDDEN_, **_lr(k[0], bone))
    for q in k:
        K.setdefault(q[0], {})[bone] = dict(scale=max(q[1], HIDDEN_) if np.isscalar(q[1]) else q[1], **_lr(q, bone))
    return K


HIDDEN_ = 1e-6


def _lr(q, bone):
    return dict(loc=tuple(A_(*(q[2] if len(q) > 2 else (0, 0, 0))) + _far.get(bone, 0)), rot=tuple(q[3]) if len(q) > 3 else (0, 0, 0))


def fly(K, flock, f0, f1, at=(0, 0, 0), far=1., fall=.5, size=1., spin=160):
    """Leaves of petals_fx burst softly from `at` (an offset) and sink."""
    for i, (b, d) in enumerate(flock):
        r = far * (.8 + .15 * (i % 3))
        m_ = (f0 + f1) // 2
        o = A_(*at)
        show(K, b, (f0, .3 * size, o, (0, 0, 0)), (f0 + (f1 - f0) // 3, size, o + d * r * .65, (spin * .4, 30 * i, spin * .3)),
             (f0 + 2 * (f1 - f0) // 3, size, o + d * r * .92 - A_(0, 0, fall * .35), (spin * .8, 30 * i, spin * .6)), (f1, .05, o + d * r - A_(0, 0, fall), (spin, 30 * i, spin * .8)))


def rig(m, hip=.6, waist=.75, chest=1.0, neck=1.25, head=1.35, top=1.7, sh=.25, armz=1.15, elbow=(.5, .02, .95), hand=(.72, -.02, .78), fist=(.82, -.03, .70), leg=.14, knee=.34, ankle=.08, foot=.2, y=0.):
    """The skeleton of a plant that walks: hips, chest, neck, head; arms held a little out; legs straight down."""
    m.bone('root', (0, 0, 0), (0, 0, .2))
    m.bone('hips', (0, y, hip), (0, y, waist), 'root')
    m.bone('chest', (0, y, waist), (0, y, chest), 'hips')
    m.bone('neck', (0, y, neck), (0, y, head), 'chest')
    m.bone('head', (0, y, head), (0, y, top), 'neck')
    m.bone('arm1.L', (sh, y, armz), elbow, 'chest')
    m.bone('arm2.L', elbow, hand, 'arm1.L')
    m.bone('hand.L', hand, fist, 'arm2.L')
    m.bone('leg1.L', (leg, y, hip), (leg, y - .02, knee), 'hips')
    m.bone('leg2.L', (leg, y - .02, knee), (leg, y, ankle), 'leg1.L')
    m.bone('foot.L', (leg, y, ankle), (leg, y - foot, ankle * .6), 'leg2.L')
    m.mirror_bones()
    return Actor(m)


def fist(q, wrist, way, size=.09, back=(0, 1, 0)):
    """A strong closed hand: palm, three thick fingers rolled in, a thumb laid over them. To be fused with the arm. way: from wrist to knuckles."""
    w, z = A_(*wrist) * [q, 1, 1], unit(A_(*way) * [q, 1, 1])
    y = unit(np.cross(np.cross(z, A_(*back)), z))
    x = np.cross(y, z) * -q
    P = lambda a, b, c: tuple(w + (x * a + y * b + z * c) * size)
    out = [tube([P(0, 0, -.6), P(0, .1, .3), P(0, .1, 1.1)], [size * .55, (size * .95, size * .75), (size * .95, size * .7)], 12, 4, up=y)]
    for i in (-1, 0, 1):
        out.append(tube([P(i * .62, .25, 1.0), P(i * .64, .1, 1.75), P(i * .60, -.75, 1.85), P(i * .56, -1.0, 1.15), P(i * .52, -.62, .75)], size * np.array([.40, .42, .42, .38, .30]), 10, 4))
    out.append(tube([P(.8, -.1, .4), P(1.15, -.7, .9), P(.7, -1.25, 1.25), P(.15, -1.4, 1.3)], size * np.array([.40, .42, .38, .28]), 10, 4))
    return out


def hands(m, wrist, way, size=.09, back=(0, 1, 0), cols=(G0, G1, G2), cuff=PALE2):
    """Both fists as parts of their own, with a painted cuff."""
    w, d = A_(*wrist), unit(way)

    def art(t):
        s = (np.stack([np.abs(t.wx), t.wy, t.wz], 1) - w) @ d / size
        t.paint(t.ramp(s, [(-.6, cols[1]), (.8, cols[2]), (2.2, cols[1])]))
        t.shade(.6, smoothstep(t.hollow, .3, .95), cols[0]).light(.14, smoothstep(t.n[:, 2], .3, .9), '#f2ffb8')
        t.paint(cuff, t.band(s, .10, .22, .03)).raise_(.006, t.band(s, .10, .3, .08))
    g = fuse(fist(1, wrist, way, size, back), voxel=size * .10, smooth=1, tris=1300)
    m.add(g.paint('#ffffff').surface('smooth').brush(art), 'hand.L', mirror=True)


def budhands(m, wrist, way, size=.12, tip='#ffd24a'):
    """Hands that are closed buds: four green sepals over the colour of the flower."""
    w, d = A_(*wrist), unit(way)
    g = lathe([(0, -.25), (.42, -.10), (.72, .45), (.70, 1.0), (.42, 1.65), (.14, 2.05), (0, 2.12)], 18, 3, 180).scale(size)

    def art(t):
        z, a = t.z / size, np.arctan2(t.y, t.x)
        t.paint(t.ramp(z, [(.6, '#e88a10'), (2.1, tip)]))
        k = np.abs(((a * 4 / (2 * pi)) % 1) - .5) * 2
        s = t.soft((1.75 - z - 1.05 * k ** 1.5) * size, .003)
        t.shade(.5, t.soft((1.85 - z - 1.05 * k ** 1.5) * size, .01) * (1 - s), G0)
        t.paint(t.ramp(z, [(-.2, G0), (.6, G1), (1.7, G3)]), s).shade(.4, s * smoothstep(k, .8, 1), G0).raise_(.008, s)
        t.paint(PALE2, t.band(z, .0, .16, .04))
    m.add(g.aim(w, d).paint('#ffffff').use('bone').surface('smooth').brush(art), 'hand.L', mirror=True)


def chestleaf(t, z0, z1, w, col=G3, vein=G0, x=0., view='front', k=.55, pairs=4):
    """A big leaf painted on chest or back like a breastplate, its tip down."""
    L = z0 - z1
    q = np.linspace(0, 1, 9)
    h = np.sin(pi * np.clip(q, 0, 1) ** .62) ** .8 * w / 2
    P = [(x + a, z0 - b * L) for a, b in zip(h, q)] + [(x - a, z0 - b * L) for a, b in zip(h[-2:0:-1], q[-2:0:-1])]
    on = t.shape(P, view, soft=.003, res=4)
    rim = on - t.shape(P, view, soft=.003, res=4, grow=-.012)
    s, ax = (z0 - t.wz) / L, np.abs(t.wx - x)
    ph = (s * L - .7 * ax) / (L / (pairs + 1.))
    v = np.maximum(t.soft(.008 - ax, .002), t.soft(.0045 - np.abs(ph % 1 - .5) * L / (pairs + 1.), .002) * (s < .92))
    t.shade(.5, t.shape(P, view, soft=.02, res=4, grow=.012) * (1 - on), G0)
    t.paint(t.ramp(s, [(0, G2), (1, col)]), on * k).raise_(.008, on)
    t.paint(vein, v * on * .7).paint(PALE2, rim * .9)
    return t


def rootfoot(q, x, y=0., ankle=.09, L=.22, r=.055, toes=(-34, 0, 34), heel=.6):
    """A foot of three roots that grip the ground and one behind."""
    out = []
    for a, k in [(a, 1.) for a in toes] + [(180, heel)]:
        d = A_(sin(math.radians(a)) * q, -cos(math.radians(a)), 0)
        b = A_(q * x, y, 0)
        out.append(tube([b + UP * ankle * 1.25, b + d * L * .35 * k + UP * ankle * .85, b + d * L * .75 * k + UP * r * .62, b + d * L * 1.12 * k + UP * r * .22], [r * 1.05, r * 1.0, r * .72, r * .16], 10, 4))
    return out


def bloom(m, A, base, axis, n, tilt, L, W, art, group, bone, shape='petal', cup=1.0, bend=0., r0=0., shut=80., lag=0., phase=0., up=(0, 0, 1), dn=9, dk=7, thick=.012, wave=None, extra=None, skip=(), rigid=False):
    """A ring of n petals about `axis`, each on a hinge of its own. tilt: degrees from the plane of the ring towards the axis; bend: how far
    the tip turns on (+ towards the axis). shut: degrees the petal swings towards the axis when the group's value is 1."""
    base, z = A_(*base), unit(axis)
    x = unit(np.cross(z, up)) if abs(z @ A_(*up)) < .98 else unit(np.cross(z, (0, 1, 0)))
    y = np.cross(z, x)
    names = []
    for i in range(n):
        if i in skip:
            continue
        a = 2 * pi * (i + phase) / n
        o = x * sin(a) + y * cos(a)
        t0, t1 = math.radians(tilt), math.radians(tilt + bend)
        P = [base + o * r0]
        for t in (t0, (t0 * .6 + t1 * .4), t1):
            P.append(P[-1] + (o * cos(t) + z * sin(t)) * L / 3)
        nrm = z * cos(t0) - o * sin(t0)
        g = strip(P, nrm, W, shape, cup=cup, thick=thick, n=dn, k=dk, wave=wave)
        b = f'{group}{i}'
        if rigid:
            b = bone
        else:
            m.bone(b, P[0], P[1], bone)
            ax = np.cross(o, z)
            A.hinge[b] = (tuple(ax), shut, group, lag * (i % 3 - 1))
        m.add(g.brush(art(i) if callable(art) and art.__code__.co_varnames[:1] == ('i',) else art), b)
        names.append(b)
    return names


# ---------------------------------------------------------------- bamboo and sunflower: shared by the cobra, the stag and their fusion
H0, H1, H2, H3 = '#5a3350', '#a8784e', '#e6cd96', '#f7ecc4'                 # the husk: violet root, straw, cream


def culm(path, r, nodes, res=9, sides=20, cap='flat', flare=1.13):
    """Joints of bamboo along a path; nodes: shares of the length where a node sits. Returns the part and its nodes in metres."""
    P = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L = d[-1]
    z = set(np.linspace(0, L, 14))
    for n in nodes:
        z |= {n * L + o for o in (-.034, -.018, -.007, .0, .012, .024, .040) if 0 < n * L + o < L}
    z = np.array(sorted(z))
    rr = np.interp(z, np.linspace(0, L, len(np.atleast_1d(r))), r) if not np.isscalar(r) else np.full(len(z), r)
    k = np.ones(len(z))
    for n in nodes:
        e = z - n * L
        k *= 1 + (flare - 1) * np.exp(-(e / .016) ** 2) + .05 * np.exp(-((e - .024) / .012) ** 2)
    g = tube(np.stack([np.interp(z, d, P[:, i]) for i in range(3)], 1), rr * k, sides, 1, cap=cap, sharp=50)
    return g, [n * L for n in nodes]


def culmart(nodes, stripe=0., dark=0., cut=None, extra=None):
    def fn(t):
        a = np.arctan2(t.y, t.x)
        t.paint(G2)
        ns = [-9] + list(nodes) + [99]
        for lo_, hi_ in zip(ns[:-1], ns[1:]):                                # each joint runs from yellow green above its node to deep green
            on = (t.z >= lo_) & (t.z < hi_)
            q = (t.z - max(lo_, 0)) / max(min(hi_, t.z.max()) - max(lo_, 0), .05)
            t.paint(t.ramp(q, [(0, '#8cc54a'), (.25, G2), (.75, '#388f35'), (1, G1)]), on * 1.)
        f = np.abs((a * 22 / (2 * pi)) % 1 - .5) * 2
        t.shade(.14, smoothstep(f, .4, 1), G0)
        fl = t.noise(.05, 7, 2, on=(np.cos(a) * .3, np.sin(a) * .3, t.z), stretch=(1, 1, 9))
        t.shade(.24, smoothstep(fl, .3, .9), G0)
        s = np.abs(np.angle(np.exp(1j * (a - .6))))                          # the pale groove above every branch
        t.paint('#d9dc6a', t.soft(.17 - s, .03) * .85).shade(.5, t.band(s, .19, .035, .01), G0).raise_(-.006, t.soft(.17 - s, .05))
        for n in nodes:
            e = t.z - n
            t.paint('#eef5df', smoothstep(e, -.085, -.018) * (e < -.004) * .85)          # the white bloom below the node
            t.paint('#5b3a2a', t.band(e, -.001, .013, .003)).paint('#c9d873', t.band(e, .024, .016, .004) * .8)
            t.shade(.4, t.band(e, .010, .009, .003), G0)
        t.shade(.5, smoothstep(t.hollow, .3, .95), G0).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f4ffc0')
        if extra:
            extra(t)
    return fn


def husk(L, W):
    base = leafart(L, W, 'parallel', (H0, H1, H2), vein=H3, under=H3, pairs=6, vw=.008, rim=None, mid=.0, quilt=.30)

    def fn(t):
        base(t)
        q = t.z / L
        s, _ = t.spots(.055, .012, 5, on=(t.x, t.z, t.z * 0), vary=.8)
        t.paint(H0, s * smoothstep(-q, -.75, -.1) * (t.y > 0) * .75)
        t.paint(H0, smoothstep(-q, -.12, 0) * .8).paint(G2, smoothstep(q, .82, .95) * .9)       # the green blade at its tip
    return fn


HS = lambda t: (.72 + .28 * np.sin(pi * np.clip(t, 0, 1) ** .7)) * np.maximum(1 - (np.maximum(t - .52, 0) / .48) ** 1.7, 0) ** .8
BL = lambda L, W: leafart(L, W, 'parallel', (G0, G1, G3), vein=PALE2, pairs=3, vw=.007, rim=None, mid=.016, stripe=None)


def florets(R, seat=None):
    """The disc of a sunflower: florets on Vogel's spiral, green behind. seat(t, front) paints what lies on it."""
    def discart(t):
        r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
        back = t.soft(-.02 - t.z, .004)
        # florets on Vogel's spiral: the nearest of the points r = c sqrt(n), a = n * 137.5 degrees
        c = R / math.sqrt(420)
        n0 = (r / c) ** 2
        best, idn, bd = np.full(len(r), 9., np.float32), np.zeros(len(r)), 0
        base = np.floor(n0)
        for k in range(-46, 47):
            n = np.maximum(base + k, 0)
            pr, pa = c * np.sqrt(n + .5), n * 2.399963
            d = np.sqrt(np.maximum(r * r + pr * pr - 2 * r * pr * np.cos(a - pa), 0))
            on = d < best
            best, idn = np.where(on, d, best), np.where(on, n, idn)
        q = r / R
        t.paint(t.ramp(q, [(0, '#5d7a1e'), (.22, '#6b4a14'), (.45, '#3a1c0c'), (.70, '#53270b'), (.84, '#b8650c'), (1, '#ffb921')]))
        dome_ = 1 - smoothstep(best / c, .35, .95)
        t.shade(.65, 1 - dome_, '#230d08').light(.42, smoothstep(dome_, .75, 1) * (.35 + .65 * smoothstep(q, .1, .9)), '#ffd978').raise_(.011, dome_ * (1 - back))
        if seat:
            seat(t, 1 - back)
        t.paint(t.ramp(r, [(0, G2), (.16, G1), (.30, G2)]), back)
        v = np.abs((a / (2 * pi) * 13) % 1 - .5)
        t.shade(.4, smoothstep(v, .3, .5) * back, G0)
    return discart


CORE = ['hips', 'chest', 'neck', 'head', 'arm1.L', 'arm2.L', 'hand.L', 'arm1.R', 'arm2.R', 'hand.R', 'leg1.L', 'leg2.L', 'foot.L', 'leg1.R', 'leg2.R', 'foot.R']


def rise(A, L=56, low=.0, extra0=None, extra1=None, **kw):
    """The entrance of the family: a bud in the ground that swells, breaks open with a turn, and settles into the ready pose."""
    a = {'*root': .42, 'root': (0, 0, -70)} | (extra0 or {})
    b = {'*root': 1.05, 'root': (0, 0, 8)} | (extra1 or {})
    return {0: a, 8: a | {'*root': .46}, 24: b, 34: b | {'*root': 1.0, 'root': (0, 0, 0)}, L: {'*root': 1., 'root': (0, 0, 0)}}


def leafring_fx(m, n=6, R=.75, L=.5, W=.24, art=None):
    """Leaves that break out of the ground round the feet, for the entrance and the guard -> bones."""
    out = []
    for i in range(n):
        a = 2 * pi * (i + .5) / n
        d = A_(sin(a), -cos(a), 0)
        p = d * R * .55
        b = fxbone(m, f'fx_leaf{i}', p, (0, 0, 1))
        g = strip([p, p + d * L * .45 + UP * L * .38, p + d * L * .95 + UP * L * .30], UP - d * .4, W, 'leaf', cup=1.6, thick=.012, n=9, k=7)
        m.add(g.brush(art or leafart(L * 1.1, W, pairs=4)), b)
        out.append(b)
    return out


def ring_up(K, bones, f0, f1, f2, size=1., turn=25):
    for i, b in enumerate(bones):
        q = i % 3
        show(K, b, (f0 + q, .1), (f1 + q, size, (0, 0, 0), (0, 0, turn)), (f2 - 8 + q, size * .95, (0, 0, 0), (0, 0, turn)), (f2 + q, .02, (0, 0, -.05), (0, 0, turn * 1.6)))
    return K

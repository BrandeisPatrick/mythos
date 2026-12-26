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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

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
        s.trip = {}                                        # limbs whose bones have other names: leg -> (upper, lower, end)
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
        ends = {v[2]: k for k, v in s.trip.items()}
        for q in s.arms:
            if f'hand.{q}' in p:
                lead[f'arm1.{q}'] = ('arm1.' + q, 'arm2.' + q, 'hand.' + q, p[f'hand.{q}'], p.get(f'pole.{q}', ((.8 if q[0] == 'L' else -.8), .7, -.5)), (0, 1, 0))
        for q in s.legs:
            if f'foot.{q}' in p:
                T3 = s.trip.get(q, ('leg1.' + q, 'leg2.' + q, 'foot.' + q))
                lead[T3[0]] = (*T3, p[f'foot.{q}'], p.get(f'knee.{q}', ((.35 if q[-1] == 'L' else -.35), -1, 0)), s.pole0.get(q, (0, -1, 0)))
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
            elif b in ends or (k == 'foot' and b in p):
                q = ends.get(b, q)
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


def culmart(nodes, stripe=0., dark=0., cut=None, extra=None, pal=None):
    C = pal or ('#8cc54a', G2, '#388f35', G1, G0, '#d9dc6a')               # above the node ... below it, the dark, the groove
    def fn(t):
        a = np.arctan2(t.y, t.x)
        t.paint(C[1])
        ns = [-9] + list(nodes) + [99]
        for lo_, hi_ in zip(ns[:-1], ns[1:]):                                # each joint runs from yellow green above its node to deep green
            on = (t.z >= lo_) & (t.z < hi_)
            q = (t.z - max(lo_, 0)) / max(min(hi_, t.z.max()) - max(lo_, 0), .05)
            t.paint(t.ramp(q, [(0, C[0]), (.25, C[1]), (.75, C[2]), (1, C[3])]), on * 1.)
        f = np.abs((a * 22 / (2 * pi)) % 1 - .5) * 2
        t.shade(.14, smoothstep(f, .4, 1), C[4])
        fl = t.noise(.05, 7, 2, on=(np.cos(a) * .3, np.sin(a) * .3, t.z), stretch=(1, 1, 9))
        t.shade(.24, smoothstep(fl, .3, .9), C[4])
        s = np.abs(np.angle(np.exp(1j * (a - .6))))                          # the pale groove above every branch
        t.paint(C[5], t.soft(.17 - s, .03) * .85).shade(.5, t.band(s, .19, .035, .01), C[4]).raise_(-.006, t.soft(.17 - s, .05))
        for n in nodes:
            e = t.z - n
            t.paint('#eef5df', smoothstep(e, -.085, -.018) * (e < -.004) * .85)          # the white bloom below the node
            t.paint('#5b3a2a', t.band(e, -.001, .013, .003)).paint('#c9d873', t.band(e, .024, .016, .004) * .8)
            t.shade(.4, t.band(e, .010, .009, .003), C[4])
        t.shade(.5, smoothstep(t.hollow, .3, .95), C[4]).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f4ffc0')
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


# ================================================================ second generation: grown armour (see garden.md, "Armour")
# Deep green below, hard leaf plates with one pale gold trim line above, amber gems, helm-like heads with slits of light.
import dragon as D                                                          # the workshop of the Dragon deck: melted bodies, limb coordinates, feet with claws, skulls from sections

K0, K1, K2, K3, K4 = '#0a2a1d', '#12492b', '#2a7737', '#62a644', '#b4dc6e'   # hide and plate, from the deep to the light
TRIM, TRIM0 = '#ecdf9a', '#a88a3e'                                         # the one trim line of the deck
IVO0, IVO1, IVO2 = '#8f8a58', '#d8d3a0', '#f7f3d2'                         # rind, claw, thorn
AMB0, AMB1, AMB2 = '#b04a08', '#ff9e1c', '#ffe07a'                         # gem and eye
VOID = '#07130e'


def leafscales(t, u, v, px=.03):
    """Pointed scales like the leaves of a bud, in counted coordinates (one unit = one scale), their points towards lower v.
    -> (relief, shadow under each rim, a number for each, midrib)"""
    b = v * 2.
    k = np.floor(b).astype(np.int32)
    from brush import _hash

    def row(q):
        off = (q % 2) * .5
        c = np.floor(u - off).astype(np.int32)
        return u - off - c - .5, q - b, _hash(c, q, q * 0, 3)
    fx, fy, i1 = row(k + 2)
    gx, gy, i2 = row(k + 1)
    half = lambda y: .52 * np.cos(pi / 2 * np.clip(y - 1, 0, 1) ** 1.25)
    d = half(fy) - np.abs(fx)
    on = smoothstep(d, -px, px)
    rel = lambda x, y: (.25 + .75 * y / 2) * (1 - 1.5 * x * x)
    rib = lambda x, y: smoothstep(-np.abs(x), -.075, -.035) * smoothstep(-y, -1.85, -1.4)
    return ((rel(gx, gy) * (1 - on) + rel(fx, fy) * on).astype(np.float32), ((1 - smoothstep(-d, 0, .20)) * (1 - on)).astype(np.float32),
            np.where(on > .5, i1, i2), (rib(gx, gy) * (1 - on) + rib(fx, fy) * on).astype(np.float32))


def leafhide(sk, cols=(K0, K1, K2, K3), belly=(TRIM0, '#cfd89a', '#eef2c8'), keep=.60, size=1., over=None, glove=None, light=.30, raise_=.012):
    """The hide of a plant beast: leaf scales on the back and the outside of the limbs, that dissolve into calm flanks; pale plates under throat and
    belly. Give it to D.beast(paint=...)."""
    def fn(t):
        c = sk.where(t)
        up = np.clip(1 - c.aa / pi, 0, 1)
        k = .55 * up + .45 * (t.n[:, 2] * .5 + .5)
        t.paint(t.ramp(k, [(.05, cols[0]), (.36, cols[1]), (.66, cols[2]), (1.0, cols[3])]))
        low = smoothstep(-t.wz, -.9, 0)
        t.shade(.35, low, cols[0]).shade(.55, smoothstep(t.hollow, .22, .85), '#04201c')
        r, rim, n, rib = leafscales(t, c.aa * c.N / (2 * pi), c.v / size)
        show = t.soft((1 - c.aa / pi) - (1 - keep) + (n - .5) * .30, .02) * c.edge * smoothstep(c.r, .035, .09)
        t.shade(.78, rim * show, '#04201c').light(light, smoothstep(r, .55, .95) * show, '#d8f08a').shade(.22, (n > .7) * show, cols[0])
        t.paint(cols[3], rib * show * .55).raise_(raise_, r * show)
        if belly is not None:
            d = (c.aa - c.belly * pi) * c.r
            y = (c.v * .62 + .10 * np.cos((c.aa - pi) * 1.6)) % 1
            m_ = t.soft(d, .006) * (c.belly < 1)
            t.shade(.8, t.band(d, -.004, .030, .006) * (c.belly < 1) * c.edge, '#04201c')
            t.paint(t.ramp(y, [(0, belly[0]), (.18, belly[1]), (.8, belly[2]), (1, belly[2])]), m_)
            t.shade(.5, (smoothstep(-y, -.10, 0) + smoothstep(y, .965, 1.)) * m_, '#3a4a1e').shade(.35, smoothstep(-d, -.10, 0) * m_, '#5a7a34').raise_(.012, y ** .7 * m_)
        if glove:
            for i, a in enumerate(sk.ax):
                if a.mirror and a.belly >= 1:
                    t.paint(glove[0], (c.k == i) * smoothstep(c.s, glove[1], .97) * .92)
        if over:
            over(t, c)
    return fn


def blade(path, w, th, up=(0, 0, 1), art=None, sides=12, res=5, prof=None, hook=True):
    """A hard pointed blade of leaf or thorn: broad after the root, both edges keen, a ridge along the middle. w, th: greatest half width and half thickness."""
    n = len(path)
    k = np.linspace(0, 1, n)
    f = np.interp(k, [0, .25, .5, .78, 1], [.55, 1., .92, .52, 0.]) if prof is None else np.interp(k, np.linspace(0, 1, len(prof)), prof)
    sec = np.array([(1, 0), (.62, .52), (.16, .92), (0, 1), (-.16, .92), (-.62, .52), (-1, 0), (-.62, -.42), (0, -.6), (.62, -.42)])
    g = _tube(path, [(max(w * q, .002), max(th * min(1, q * 1.2), .002)) for q in f], sides, res, up=up, section=sec, sharp=60)
    L = float(np.sum(np.linalg.norm(np.diff(spline(path, res), axis=0), axis=1)))
    fr_ = spline(np.stack([w * f] * 2, 1), res)[:, 0]
    g.blade_ = (L, np.linspace(0, L, len(fr_)), np.maximum(fr_, .004))
    return g.paint('#ffffff').use('bone').surface('smooth').brush((art or bladeart)(g.blade_))


def bladeart(b, cols=(K0, K1, K2, K3), trim=TRIM, tip=None, ribs=0, wide=.012):
    """Green blade with a pale gold edge, a light ridge and a dark hollow beside it."""
    L, zz, ww = b

    def fn(t):
        q = np.clip(t.z / L, 0, 1)
        w = np.interp(t.z, zz, ww)
        e = w - np.abs(t.x)
        t.paint(t.ramp(q, [(0, cols[0]), (.30, cols[1]), (.72, cols[2]), (1, cols[3])]))
        t.shade(.35, smoothstep(np.abs(t.x) / w, .1, .45) * smoothstep(-np.abs(t.x) / w, -.85, -.5), cols[0])
        t.light(.35, t.soft(.10 * w - np.abs(t.x), .004), cols[3])
        if ribs:
            y = np.abs(((t.z - .9 * np.abs(t.x)) / (L / ribs)) % 1 - .5)
            t.shade(.35, smoothstep(y, .40, .5), cols[0]).raise_(.004, 1 - smoothstep(y, .3, .5))
        if tip:
            t.paint(tip, smoothstep(q, .55, .9))
        if trim:
            t.shade(.6, t.soft(wide * 2.0 - e, .004), cols[0]).paint(trim, t.soft(wide - e, .003)).raise_(.006, t.soft(wide - e, .006))
        t.shade(.45, smoothstep(t.hollow, .3, .95), cols[0])
    return fn


thornart = lambda b: bladeart(b, (K0, IVO0, IVO1, IVO2), None)


def armourart(L, W, shape, cols=(K0, K1, K2, K3), trim=TRIM, wide=.016, ribs=4, extra=None, inner=.030):
    """A plate of leaf: dark at the root, light at the lower edge, raised midrib, few veins, a gold trim line and a fine second line inside it."""
    f = SHAPES[shape] if isinstance(shape, str) else shape
    zz = np.linspace(0, 1, 80)
    ww = np.array([max(float(f(np.array(q))), .02) for q in zz]) * W / 2

    def fn(t):
        q, ax = t.z / L, np.abs(t.x)
        up = t.soft(t.y, .05)
        w = np.interp(q, zz, ww)
        slope = np.interp(q, zz, np.gradient(ww, zz * L))
        e = (w - ax) / np.sqrt(1 + slope ** 2)
        t.paint(t.ramp(q + .10 * ax / (W / 2), [(0, cols[0]), (.30, cols[1]), (.70, cols[2]), (1.02, cols[3])]))
        sp = L / ribs
        y = np.abs(((t.z - 1.0 * ax) / sp) % 1 - .5) * sp / 1.4
        t.shade(.38, (1 - smoothstep(sp / 2.8 - y, .006, .026)) * up, cols[0]).light(.16, smoothstep(sp / 2.8 - y, .03, .06) * smoothstep(-(sp / 2.8 - y), -.12, -.06) * up, cols[3])
        t.raise_(.006, smoothstep(sp / 2.8 - y, 0, .04) * up)
        t.shade(.5, t.soft(.034 * (1.1 - q) - ax, .008) * up, cols[0]).paint(cols[3], t.soft(.014 * np.clip(1.2 - q, .3, 1) - ax, .003) * up).raise_(.010, t.soft(.02 - ax, .012) * up)
        t.light(.20, np.exp(-((q - .74) / .09) ** 2) * up, '#e8f8a8')
        t.shade(.7, t.soft(wide * 2. - e, .005), cols[0])
        if trim:
            t.paint(trim, t.soft(wide - e, .003)).raise_(.008, t.soft(wide - e, .006))
            t.paint(TRIM0, t.band(e, wide + inner, .008, .002) * up * (q > .06))
        t.shade(.55, (1 - up), cols[0]).shade(.5, smoothstep(t.hollow, .3, .95), cols[0])
        if extra:
            extra(t, q, ax, e, up)
    return fn


ARM = lambda t: (.62 + .38 * np.sin(pi * np.clip(t, 0, 1) ** .62)) * np.maximum(1 - (np.maximum(t - .42, 0) / .58) ** 1.55, 0) ** .9          # broad shoulder, one long point


def armour(path, nrm, W, cup=-1.2, thick=.035, shape=ARM, n=13, k=11, **kw):
    """One grown plate along a path: a broad root, domed, ending in a point."""
    lay = Lay(path, nrm, cup, None, 0, W)
    g = strip(lay, nrm, W, shape, thick=thick, n=n, k=k)
    return g.brush(armourart(lay.L, W, shape, **kw))


def gem(m, at, nrm, r, bone, up=(0, 0, 1), tall=1.35, setting=True):
    """The one stone of the deck: a pointed amber drop in a pale gold rim, lit from inside."""
    n, at = unit(nrm), A_(*at)
    y = unit(A_(*up) - n * (A_(*up) @ n)); x = np.cross(y, n)
    o = [(0, 1.), (.62, .30), (.66, -.30), (.34, -.82), (0, -1.), (-.34, -.82), (-.66, -.30), (-.62, .30)]
    ringp = lambda k, h: np.array([at + (x * a + y * b * tall) * r * k + n * h * r for a, b in o])
    g = _st([ringp(1., -.25), ringp(1., .12), ringp(.62, .42), (at + n * .50 * r)[None]])
    if g.normals()[24] @ n < 0:                                             # 24: the point of the stone
        g.f = [q[::-1] for q in g.f]
    d = np.array([[(p - at) @ y / (r * tall)] for p in g.v])[:, 0]
    k = (smoothstep(d, .1, 1.) * .8)[:, None]
    g.col[:, :3] = mix(AMB0, AMB1, smoothstep(d, -1, .1)) * (1 - k) + rgb(AMB2) * k
    g.sharp = 20
    m.add(g.use('glow:' + AMB1), bone)
    if setting:
        rim = [ringp(k, h) for k, h in ((1.0, -.28), (1.30, -.22), (1.34, .04), (1.18, .22), (1.0, .16))]
        q = _st(rim, False)
        if q.normals()[len(o) * 2] @ n < -.2:
            q.f = [z[::-1] for z in q.f]
        m.add(q.paint(TRIM).use('metal').surface('smooth'), bone)
    return at


def _st(rings, close=True):
    from forge import _stitch
    return _stitch(rings, close, 30)


# ---- heads: a skull from sections (as in the Dragon deck), hard plates over it, two slits of light
def helmhead(m, fr, SK, JW, bone='head', jaw='jaw', cols=(K0, K1, K2, K3), eye=(.215, .20, .150), eyel=.150, eyeh=.050, fall=18, lip=-.075, up_teeth=(), low_teeth=(), tris=4600, over=None, throat=(TRIM0, '#cfd89a', '#eef2c8'), extra=(), mouth='#2a0a10', scale=.085):
    """fr: D.Frame. SK, JW: sections as D.SKULL. eye: place in head lengths; eyel, eyeh: length and height of the slit; fall: degrees it falls towards the nose.
    up_teeth, low_teeth: [(f, length, radius)]. over(t, x, f, z) paints on."""
    K = fr.k
    g = D.melt([D.hull(fr, D.section(SK)), *extra], .0165 * K, 4, tris)
    lz = lambda f: np.interp(f, [q[0] for q in SK], [q[4][1] for q in SK])
    sx = lambda f, R: np.interp(f, [q[0] for q in R], [q[4 if R is SK else 2][0] for q in R])
    n_e = lambda q: fr.dir(q * .90, .32, .22)
    sk_ = Skin(g)

    def paint(t):
        x, f, z = fr.loc(t.w); ax = np.abs(x)
        k = smoothstep(z, -.14, .30)
        t.paint(t.ramp(k, [(0, cols[1]), (.4, cols[2]), (1, cols[3])]))
        inner = (z < lz(f) + .012) * (t.n @ fr.z < -.35) * (f > -.15)
        r, rim, n, rib = leafscales(t, ax / scale, (f + .15 * ax) / -scale / 1.05)
        on = t.soft((.22 - f) + (n - .5) * .16, .02) * smoothstep(t.n @ fr.f, -.85, -.45) * (1 - inner)
        t.shade(.7, rim * on, '#04201c').light(.28, smoothstep(r, .55, .95) * on, '#d8f08a').raise_(.008 * K, r * on)
        d = np.sqrt(((ax - eye[0]) / .16) ** 2 + ((f - eye[1]) / (eyel * .95)) ** 2 + ((z - eye[2]) / .085) ** 2)
        t.shade(.92, smoothstep(-d, -1.35, -.7), VOID)                                                       # the deep socket
        l_ = np.abs(z - lz(f) - .010)
        t.paint(VOID, smoothstep(-l_, -.030, -.012) * (f > -.18) * (1 - inner))
        t.paint(mouth, inner * 1.)
        t.shade(.55, smoothstep(t.hollow, .3, .95), '#04201c')
        if over:
            over(t, x, f, z)
    m.add(g.use('cloth').brush(paint), bone)
    if JW:
        def jp(t):
            x, f, z = fr.loc(t.w)
            t.paint(t.ramp(z, [(-.30, throat[1]), (-.20, throat[2]), (-.15, cols[1]), (-.08, cols[2])]))
            y = (f / .14) % 1
            lo_ = smoothstep(-z, .150, .175)
            t.shade(.5, smoothstep(y, .84, 1) * lo_, '#3a4a1e').raise_(.006, y * lo_).shade(.8, t.band(z, -.155, .018, .004), '#04201c')
            t.paint(mouth, (t.n @ fr.z > .5) * (f > -.15) * (np.abs(x) < sx(f, JW) * .9))
        m.add(D.hull(fr, D.section(JW), 4, 3).use('cloth').surface('smooth').brush(jp), jaw)
    for q, nn in ((1, '.L'), (-1, '.R')):                                   # the slit: a flat lens, its upper side cut by the brow
        o, _ = sk_.hit(fr(q * eye[0], eye[1], eye[2]) + n_e(q) * K, -n_e(q))
        a_ = math.radians(fall)
        ax_ = fr.dir(0, math.cos(a_), -math.sin(a_))
        ax_ = unit(ax_ - n_e(q) * (ax_ @ n_e(q)))
        uu = np.cross(ax_, n_e(q)); uu = uu if uu @ fr.z > 0 else -uu
        pts = np.array([(-.52, .10), (-.20, .30), (.20, .26), (.52, -.06), (.26, -.34), (-.16, -.36)]) * [eyel, eyeh] * K
        pts = spline(np.vstack([pts, pts[:1]]), 4)[:-1]
        on_ = lambda u, v, h: sk_.hit(o + ax_ * u + uu * v + n_e(q) * K * .3, -n_e(q))[0] + n_e(q) * h * K
        R_ = [np.array([on_(u * s, v * s, h) for u, v in pts]) for s, h in ((1., -.02), (1., .006), (.6, .016))] + [on_(0, 0, .020)[None]]
        e = _st(R_); e.sharp = 180
        if e.normals()[3 * len(pts)] @ n_e(q) < 0:
            e.f = [z[::-1] for z in e.f]
        rr = np.linalg.norm((e.v - o), axis=1) / (eyel * K * .5)
        e.col[:, :3] = mix(AMB2, AMB1, smoothstep(rr, .15, .95))
        m.bone('eye' + nn, o, o + uu * .1, bone)
        m.add(e.use('glow:' + AMB1), 'eye' + nn)
    for R, b, T, s_ in ((SK, bone, up_teeth, -1), (JW, jaw, low_teeth, 1)):   # one row of curved teeth, three sizes, grown out of the edge; each side one piece
        for q in (1, -1):
            g = None
            for f, L, r in T:
                w = sx(f, R) * .93
                z0 = lz(f) + .014 if s_ < 0 else np.interp(f, [c[0] for c in JW], [c[2][1] for c in JW]) + .004
                h = tube([fr(q * w, f, z0), fr(q * w * 1.0, f + .018, z0 + s_ * L * .55), fr(q * w * .95, f - .012, z0 + s_ * L)], [r * K, r * .72 * K, .0015], 8, 3, sharp=180)
                g = h if g is None else g + h
            if g is not None:
                m.add(g.paint(IVO2).use('bone').surface('smooth'), b)
    return fr


def legs4(m, HL, FL, hips='hips', chest='chest'):
    """Two pairs of legs with the bone names of D.beast, and an actor that plants them: feet are called hL hR fL fR."""
    for name, P, par in (('h', HL, hips), ('f', FL, chest)):
        for i, b in enumerate(('thigh', 'shin', 'foot')):
            m.bone(f'{name}{b}.L', P[i], P[i + 1], f"{name}{('thigh', 'shin')[i - 1]}.L" if i else par)


def beast(m, SP, SR, names, legs, paint, **k):
    """D.beast, but a hind paw never listens to a front leg: the weights of both halves are reckoned apart."""
    out = D.beast(m, SP, SR, names, legs, paint, **k)
    g, spine = out[0], out[1]
    mean = lambda q: float(np.mean(q))
    info = [(q['name'], q['pts'], [mean(q['r'][1]), mean(q['r'][2]), mean(q['r'][4]) * 1.3, mean(q['r'][5]) * 3.2]) for q in legs]
    y = g.v[:, 1]
    mid = (max(q[1] for q in legs[1]['pts']) + min(q[1] for q in legs[0]['pts'])) / 2
    k_ = smoothstep(y, mid - .10, mid + .10)
    H_, F_ = (D.body_weights(g.v, spine, SP, names, [i])[1] for i in info)
    W = g.w[1]
    W.clear()
    for b in {**H_, **F_}:
        W[b] = np.broadcast_to(H_.get(b, 0.), len(y)) * k_ + np.broadcast_to(F_.get(b, 0.), len(y)) * (1 - k_)
    for p in m.parts:                                                       # hide is matt, also on the card
        if p.w and p.w[0] == 'map' and p.w[1] is W:
            p.mat = 'cloth'
    return out


def actor4(m, HL, FL):
    A = Actor(m, arms=(), legs=('hL', 'hR', 'fL', 'fR'))
    for n in ('h', 'f'):
        for q in 'LR':
            A.trip[n + q] = tuple(f'{n}{b}.{q}' for b in ('thigh', 'shin', 'foot'))
    A.pole0 = {'fL': (0, 1, 0), 'fR': (0, 1, 0)}
    A.ready |= {'knee.hL': (.35, -1, 0), 'knee.hR': (-.35, -1, 0), 'knee.fL': (.45, 1, 0), 'knee.fR': (-.45, 1, 0)}
    return A


# ---- more grown parts
RIND = lambda b: bladeart(b, (K0, IVO0, IVO1, IVO2), None)
GOLDB = lambda b: bladeart(b, ('#7a2c06', '#e07a10', '#ffbe2a', '#ffe88c'), '#fff2b8', wide=.012)
CAPE = lambda t: (.40 + .60 * smoothstep(t, 0, .42)) * np.maximum(1 - (np.maximum(t - .46, 0) / .54) ** 1.7, 0) ** .85


def sunhalo(m, A, SC, NX, bone, R=.60, n=15, L=(.92, .62), W=(.125, .105), low=-.80, k=.16, art=None, group='ray'):
    """The sunflower as a halo: a dark disc of florets and two rings of golden blades on hinges (group), seen from the front along NX."""
    SC, NX = A_(*SC), unit(NX)
    ex, ey = A_(1, 0, 0), np.cross(NX, (1, 0, 0))
    ey = ey if ey[2] > 0 else -ey
    for ring_, tl in enumerate((.10, .34)):
        for i in range(n):
            a = 2 * pi * (i + .5 * ring_) / n
            d = ex * sin(a) + ey * cos(a)
            if d[2] < low:
                continue
            l_ = L[ring_] * (1 + k * cos(a))
            o = SC + d * R * (.87 - .04 * ring_) + NX * .05 * R * ring_
            P = [o, o + d * l_ * .35 + NX * tl * .3 * R, o + d * l_ * .75 + NX * tl * .6 * R, o + d * l_ - NX * (.10 if not ring_ else -.10) * R]
            b = m.bone(f'{group}{ring_}_{i}', o, P[1], bone)
            A.hinge[b] = (tuple(np.cross(d, NX)), 74 if ring_ else 88, group, 6)
            m.add(blade(P, W[ring_], .030, up=tuple(NX), art=art or GOLDB, prof=(.55, 1., .80, 0), res=4, sides=8), b)
    q = R / .60
    dsc = lathe([(r * q, z * q) for r, z in ((0, -.16), (.30, -.15), (.52, -.07), (.585, .0), (.55, .055), (.40, .075), (.16, .085), (0, .085))], 40, 3, 180)
    m.add(dsc.aim(SC, NX, UP).paint('#ffffff').use('cloth').surface('smooth').brush(florets(R)), bone)


def capeleaf(m, A, P, nrm, W, bone, name, cup=-.35, ribs=6, wide=.022, cols=(K0, K1, K2, K3), axis='y', phase=0., shape=None, thick=.026, extra=None, n=17, k=13, wave=(.03, .55)):
    """One great leaf with a gold line, hung on three bones like a cape or a wing. -> the bones"""
    P = [A_(*p) for p in P]
    c = []
    for i in range(3):
        c.append(m.bone(name.replace('#', str(i + 1)), P[i], P[i + 1], c[-1] if c else bone))
    lay = Lay(P, nrm, cup, wave, 0, W)
    g = strip(lay, nrm, W, shape or CAPE, thick=thick, n=n, k=k)
    m.add(g.use('cloth').brush(armourart(lay.L, W, shape or CAPE, cols=cols, ribs=ribs, wide=wide, inner=wide * 2, extra=extra)), bones=c, power=3)
    A.follow(c[1:], .4, 3, 2.5, axis, phase=phase)
    return c


def talon(m, wrist, way, palm, size, bone='hand.L', curl=.35, spread=.34, cols=(K0, K1, K2), mirror=True, thumb=True):
    """A clawed gauntlet: broad back, three fingers and a thumb, thick at the root and ending in long claws. way: wrist to knuckles, palm: the way the palm looks."""
    w, z = A_(*wrist), unit(way)
    y = unit(A_(*palm) - z * (A_(*palm) @ z)); x = np.cross(y, z)
    P = lambda a, b, c: w + (x * a + y * b + z * c) * size
    parts = [tube([P(0, 0, -.5), P(0, -.05, .35), P(0, -.02, 1.05)], [(size * .62, size * .52), (size * 1.0, size * .62), (size * 1.05, size * .52)], 14, 4, up=y)]
    tips = []
    fingers = [(a, a * spread, 1. - .10 * abs(a)) for a in (-1, 0, 1)]
    for a, s, l in fingers:
        p = [P(a * .66, 0, .85), P(a * .72 + s * .5, -.10, 1.55 * l), P(a * .76 + s, curl * .7, 2.15 * l), P(a * .78 + s * 1.15, curl * 1.9, 2.55 * l)]
        parts.append(tube(p, size * np.array([.44, .42, .34, .24]), 10, 4))
        tips.append((p[2] * .25 + p[3] * .75, unit(p[3] - p[2]), l))
    if thumb:
        p = [P(1.0, .15, .15), P(1.45, .45, .70), P(1.45, .95, 1.15)]
        parts.append(tube(p, size * np.array([.42, .38, .24]), 10, 4))
        tips.append((p[1] * .2 + p[2] * .8, unit(p[2] - p[1]), .8))
    g = fuse(parts, voxel=size * .12, smooth=2, tris=1300).paint('#ffffff').use('cloth').surface('smooth')

    def art(t):
        q = np.stack([np.abs(t.wx) * np.sign(w[0]) if w[0] else t.wx, t.wy, t.wz], 1) - w
        s_ = q @ z / size
        b = -(np.stack([np.abs(t.n[:, 0]) * 1., t.n[:, 1], t.n[:, 2]], 1) @ y)
        t.paint(t.ramp(s_, [(-.6, cols[1]), (.6, cols[2]), (2.4, cols[0])]))
        k = np.abs(((s_ * 2.1) % 1) - .5)
        t.shade(.55, smoothstep(k, .40, .5) * smoothstep(s_, 1.0, 1.2), cols[0]).shade(.6, smoothstep(t.hollow, .3, .95), cols[0])
        t.shade(.6, t.band(s_, .0, .34, .05), cols[0]).paint(TRIM, t.band(s_, .0, .16, .03)).raise_(.008, t.band(s_, .0, .2, .06))
    m.add(g.brush(art), bone, mirror=mirror)
    for o, d, l in tips:
        dn = unit(y - d * (y @ d))
        m.add(D.claw(o, d, dn, size * 1.25 * l, size * .23, ('#1d2a16', IVO0, IVO2)), bone, mirror=mirror)


def plate(m, q, P, nrm, W, bone, **k):
    """An armour plate given for the left side; q = -1 puts it on the right."""
    f = A_(q, 1, 1)
    m.add(armour([A_(*p) * f for p in P], A_(*nrm) * f, W, **k), bone if bone in m.bones else bone + ('.L' if q > 0 else '.R'))


# ================================================================ third generation: one plant, one danger (drafts in garden_drafts.py)
BARKD = ('#0d0705', '#33211a', '#7a5a40')
matt = lambda g: g.paint('#ffffff').use('cloth').surface('smooth')
around = lambda a, X, Y: X * sin(a) + Y * cos(a)


def alight(g, core, rim, at, r):
    """A glowing body: core at `at`, rim at the distance r."""
    g.col[:, :3] = mix(core, rim, smoothstep(np.linalg.norm(g.v - A_(*at), axis=1), 0, r))
    return g.use('glow:' + rim)


def fibre(cols=BARKD, size=.05, stretch=9):
    """Bark, root or stem: fibres along the part, dark hollows."""
    def fn(t):
        f = t.noise(size, 3, 2, on=None, stretch=(1, 1, stretch))
        t.paint(cols[1]).light(.35, smoothstep(-f, .1, .8), cols[2]).shade(.75, smoothstep(f, .1, .7), cols[0]).raise_(.012, smoothstep(-f, -.2, .6)).shade(.6, smoothstep(t.hollow, .3, .95), cols[0])
    return fn


def thorn(m, p, n, L, r, bone, bend=(0, 0, 0), cols=('#5a1e08', '#f0981e', '#ffe9a8'), sides=7, res=3):
    """One thick thorn from p along n: dark at the root, light at the point."""
    p, n = A_(*p), unit(n); b = A_(*bend)
    g = tube([p - n * r, p + n * L * .35 + b * .1, p + n * L * .7 + b * .45, p + n * L + b], [r, r * .78, r * .45, .002], sides, res, sharp=180)
    z = np.clip(np.linalg.norm(g.v - p, axis=1) / L, 0, 1)
    g.col[:, :3] = mix(cols[0], cols[1], smoothstep(z, .04, .36)) * (1 - smoothstep(z, .5, 1.)[:, None]) + rgb(cols[2]) * smoothstep(z, .5, 1.)[:, None]
    return m.add(g.use('bone').surface('smooth'), bone)


def roots(m, O, bone, n=6, L=1., r=.24, turn=.3, cols=BARKD, trunk=None):
    """The claw of root that holds the ground, one melted piece."""
    P = [trunk] if trunk is not None else [ball((r * 1.3, r * 1.3, r)).move(O[0], O[1], O[2] + r * .7)]
    for i in range(n):
        a = 2 * pi * i / n + turn; d = A_(sin(a), -cos(a), 0); l_ = L * (1 - .14 * (i % 2)); o = A_(*O) + UP * r * .9
        P.append(tube([o, o + d * l_ * .4 + UP * r * .4, o + d * l_ * .8 - UP * r * .5, o + d * l_ - UP * r * .85], [r, r * .7, r * .4, r * .08], 10, 4))
    g = fuse(P, voxel=r * .17, smooth=3, tris=1700); g.f = list({tuple(sorted(q)): q for q in g.f}.values()); g.v[:, 2] = np.maximum(g.v[:, 2], 0)
    return m.add(matt(g).brush(fibre(cols, .05)), bone)


# ================================================================ effects of the attacks: large, few, of the plant's own stuff
def fxcol(g, k, cols, al=.95, edge=None):
    """Colours along k (0..1) from cols[0] to the last one; al: a number or one for each point."""
    k = np.clip(np.broadcast_to(k, len(g.v)), 0, 1); x = np.linspace(0, 1, len(cols)); C = np.array([rgb(c) for c in cols])
    g.col = np.concatenate([np.stack([np.interp(k, x, C[:, i]) for i in range(3)], 1), np.broadcast_to(al, len(g.v))[:, None]], 1)
    g.sharp = 181
    return g.use('fx')


def spindle(P, r, sides=6, up=(0, 0, 1)):
    """A light body along a few points: only the rings that are named, no caps. What is small, or flies past in a quarter of a second, needs no more."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); a = np.linspace(0, 2 * pi, sides, endpoint=False); V_ = []
    for p, t, q in zip(P, T, r):
        t = unit(t); s = np.cross(t, A_(*up)); s = unit(s if np.linalg.norm(s) > .1 else np.cross(t, A_(1, 0, 0))); n = np.cross(s, t)
        V_.append(p + (s * cos(a)[:, None] + n * sin(a)[:, None]) * max(q, .002))
    return Geo(np.vstack(V_), [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(len(P) - 1) for k in range(sides)], mat='fx', sharp=181)


def comet(m, name, at, L, r, cols):
    """The tail of something that flies towards -Y: it hangs behind it, wide at the head and gone at the end."""
    b = fxbone(m, name, at, (0, -1, 0)); p = A_(*at)
    g = spindle([p - A_(0, r * .6, 0), p, p + A_(0, L * .35, 0), p + A_(0, L, 0)], [.02, r, r * .75, .004]); k = (g.v[:, 1] - p[1]) / L
    m.add(fxcol(g, k, cols, np.clip(.95 - k, 0, .95)), b)
    return b


def jetpiece(m, name, P, r0, r1, cols, al=.95):
    """One piece of a jet along the points P. Its bone lies at the start and points along it, so that it can be drawn out."""
    P = np.asarray(P, float); b = fxbone(m, name, P[0], P[-1] - P[0]); n = len(P)
    g = spindle(P, [(r0 + (r1 - r0) * i / (n - 1)) * (1 + .16 * math.sin(i * 2.1)) for i in range(n)], 8)
    m.add(fxcol(g, np.tile([.1, .3, .8, 1, 1, .9, .6, .2], n) + .15 * np.repeat(np.sin(np.arange(n) * 2.6), 8), cols, al), b)      # white-hot along its back
    return b


def sunburst(m, name, at, R, cols, n=11):
    """A small sun that opens: pointed rays in all directions round a bright core."""
    b = fxbone(m, name, at); p = A_(*at)
    m.add(fxcol(ball((R * .34, R * .34, R * .34), 8, 5).move(*p), 0, cols[:2], 1.), b)
    for i in range(n):
        z = 1 - 1.35 * (i + .5) / n; a = i * 2.39996; h = math.sqrt(1 - z * z); d = A_(h * cos(a), h * sin(a), z)
        g = spindle([p + d * R * .20, p + d * R * .48, p + d * R * (1.0 if i % 2 else .8)], [R * .10, R * .13, .004], 4)
        m.add(fxcol(g, np.linalg.norm(g.v - p, axis=1) / R, cols, 1.), b)
    return b


def splash(m, name, at, R, H, cols, n=11):
    """A crown of something liquid that springs up where it lands."""
    b = fxbone(m, name, at); p = A_(*at); S, N = n * 2, 4; a = np.linspace(0, 2 * pi, S, endpoint=False); V_, k = [], []
    for j in range(N):
        u = j / (N - 1); tip = .5 + .5 * np.cos(a * n); r = R * (.35 + .65 * u ** 1.3) * (1 + .08 * tip * u)
        V_.append(np.stack([r * cos(a), r * sin(a), H * u * (.45 + .55 * tip ** 1.6)], 1) + p); k.append(np.full(S, u))
    g = Geo(np.vstack(V_), [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(N - 1) for i in range(S)], mat='fx', sharp=181); k = np.concatenate(k)
    m.add(fxcol(g, k, cols, .95 - .35 * k), b)
    return b


def gone(K, L):
    """After its last key an effect is really away: otherwise it would creep back to its bone, small but seen, until the clip ends."""
    last = {}
    for f in sorted(K):
        for b, p in K[f].items():
            if b.startswith('fx_') and 'scale' in p:
                last[b] = (f, p)
    for b, (f, p) in last.items():
        if f + 1 < L:
            K.setdefault(f + 1, {})[b] = p | dict(scale=HIDDEN_)
            K.setdefault(L - 1, {})[b] = p | dict(scale=HIDDEN_)
    return K

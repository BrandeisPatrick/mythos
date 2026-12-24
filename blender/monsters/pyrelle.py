"""Pyrelle, Ember Apprentice: a small lantern-headed fire spirit and a spellbook larger than she is.

On top of the kit this script adds:
  onto()   lays flat ornaments (flames, bars, rings) on any curved surface, so patterns follow robe, brim and pages
  Pyrelle  exact weights for the robe: the hem hangs from its own ring of bones and stays on the ground when she ducks
  drag()   springs that let hat, brim, sleeves, hem and bookmark trail behind the body in every clip
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
sin, cos, pi = np.sin, np.cos, np.pi

WINE0, WINE1, WINE2 = '#33166e', '#5e34ac', '#8450d6'
CREAM0, CREAM1 = '#f0cf9c', '#fff3d8'
EMBER0, EMBER1, EMBER2 = '#e8481a', '#ff8a2a', '#ffd272'
GOLD0, GOLD1 = '#b86a1e', '#ffcf6b'
INK = '#2c1050'
GLOW = 'glow:#ff8a2a'


class Pyrelle(Monster):
    def add(s, geo, *a, **kw):
        if geo.mat.startswith('glow'):       # the arena gives glowing parts twice their light: keep the colour below white
            geo = geo.copy()
            geo.col[:, :3] *= .72
        if geo.surf is None and geo.mat == 'metal':
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


import forge as _kit  # noqa: E402
_ao0 = _kit._bake_ao


def _ao_soft(ob, *a, **kw):
    """Broad shade: gentle on her, almost none on the book, whose printed signs would stain the pages below them."""
    me = ob.data
    co, c0, c1 = np.empty(len(me.vertices) * 3), np.empty(len(me.vertices) * 4, np.float32), np.empty(len(me.vertices) * 4, np.float32)
    me.vertices.foreach_get('co', co)
    at = me.color_attributes['Color'].data
    at.foreach_get('color', c0)
    _ao0(ob, *a, **kw)
    at.foreach_get('color', c1)
    k = np.where(co.reshape(-1, 3)[:, 0] > 2.5, .15, .75)[:, None]
    at.foreach_set('color', (c0.reshape(-1, 4) * (1 - k) + c1.reshape(-1, 4) * k).astype(np.float32).ravel())


_kit._bake_ao = _ao_soft

m = Pyrelle('pyrelle', 'Pyrelle, Ember Apprentice', attribute='FIRE', type='Spellcaster', level=4, atk=1600, defense=1500,
            accent='#ff8a2a', deck='Magician', role='small', range='ranged',
            lore='A lamp left burning in the archive read every book by its own light, and one night it asked for a hat. '
                 'Her masters have forbidden her the last chapter, which is why she turns the pages with fire.')

# ---------------------------------------------------------------- skeleton

HC, HR = A(0, 0, 1.035), .222                    # the lantern
HOME = A(1.46, .02, 1.02)                        # where the book floats
BC = A(4.5, .02, 1.02)                           # where it is modelled: far off, so that baked shade does not stain her hand
AHEAD = 1.5                                      # and the boots stand this far in front of the robe
KB = .87                                         # the finished book is drawn in by this much
APART = .6                                       # the loose pages are modelled this far apart, for the same reason
BW, BH, BT = .92, 1.44, .115                     # cover width and height, half the thickness of the closed book
NH = 10                                          # hem bones

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .46), (0, 0, .6), 'root')
m.bone('chest', (0, 0, .6), (0, 0, .8), 'hips')
m.bone('head', (0, 0, .84), (0, 0, 1.1), 'chest')
for q, n in ((1, 'eye.L'), (-1, 'eye.R')):
    m.bone(n, (q * .083, -.2, 1.075), (q * .083, -.2, 1.125), 'head')
m.bone('brow.L', (.09, -.2, 1.15), (.09, -.2, 1.19), 'head')
m.bone('brow.R', (-.09, -.2, 1.15), (-.09, -.2, 1.19), 'head')
SH, EL, WR = A(.135, 0, .735), A(.315, .012, .735), A(.485, 0, .735)
for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    m.bone('arm1' + n, SH * q, EL * q, 'chest')
    m.bone('arm2' + n, EL * q, WR * q, 'arm1' + n)
    m.bone('hand' + n, WR * q, (WR + A(.12, 0, 0)) * q, 'arm2' + n)
    m.bone('sleeve' + n, (EL + A(.05, 0, -.03)) * q, (WR + A(0, 0, -.22)) * q, 'arm2' + n)
    m.bone('foot' + n, A(.115, -.16 - AHEAD, .05) * q, A(.13, -.42 - AHEAD, .05) * q, 'root')
m.bone('skirt', (0, 0, .22), (0, 0, .4), 'root')

# ---------------------------------------------------------------- surfaces and ornaments


def rings(rows, close=False, sharp=60):
    """Closed rows of points (n x 3 each) joined into one skin, with its own unrolled coordinates."""
    rows = [np.asarray(r, float) for r in rows]
    g = _stitch_(rows, close, sharp)
    return g


from forge import _stitch as _stitch_  # noqa: E402


def onto(g, fn):
    """Lay a flat part (XZ plane, front -Y) on a surface: fn(x, z) -> points. Its thickness follows the normal."""
    x, y, z = g.v.T
    e = 1e-3
    p = fn(x, z)
    n = np.cross(fn(x + e, z) - fn(x - e, z), fn(x, z + e) - fn(x, z - e))
    n /= np.linalg.norm(n, axis=1, keepdims=True)      # x cross z = -y, the front
    g.p0 = g.v.copy()
    g.v = p + n * -y[:, None]
    return g


def flame(w, h, lean=0.0, n=5):
    """Outline of one clean flame tongue standing on z = 0: round at the foot, drawn to a soft tip that leans."""
    t = np.linspace(0, 1, n + 3) ** 1.35
    half = w / 2 * (sin(pi * np.minimum(t ** .62, 1)) ** .8) * (1 - .25 * t) * 1.12
    mid = lean * w * sin(pi * t * .5) * t ** 1.5 + .22 * w * lean * sin(2 * pi * t)
    o = np.vstack([np.stack([mid + half, t * h], 1), np.stack([mid - half, t * h], 1)[-2:0:-1]])
    c = np.vstack([o, o[:1]])                      # even steps round the outline, then the tip melts to a small radius
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    q = np.linspace(0, d[-1], 2 * n + 9)[:-1]
    o = np.stack([np.interp(q, d, c[:, k]) for k in (0, 1)], 1)
    for _ in range(2):
        o = o * .5 + (np.roll(o, 1, 0) + np.roll(o, -1, 0)) * .25
    return o


def flat(outline, thick=.012, bulge=.006, rings_=3, res=1):
    """A low pillow with an open back: its rim lies in the surface, so light and colour flow over it without an edge."""
    o = np.asarray(outline, float)
    c, k, h = o.mean(0), len(o), (thick + bulge) * .62
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    lay = lambda t, y: np.stack([(c + (o - c) * t)[:, 0], np.full(k, y), (c + (o - c) * t)[:, 1]], 1)
    T = (1, .90, .70, .38) if rings_ > 2 else (1, .84, .48)
    return _stitch_([lay(t, .0012 - h * (1 - t ** 3)) for t in T] + [np.array([[c[0], .0012 - h, c[1]]])], False, 180)


def bead(P, N, w, h=.006, closed=False):
    """A low rounded band along a path on a surface, open underneath. N: normals. w: half width, one value or one per point."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    S = np.cross(N, T)
    S = S / (np.linalg.norm(S, axis=1, keepdims=True) + 1e-12)
    w = np.broadcast_to(np.asarray(w, float), len(P))[:, None]
    L = (-1, -.62, 0, .62, 1)
    v = np.stack([P + S * w * q + N * (h * (1 - abs(q) ** 2.6) - .0012) for q in L], 1).reshape(-1, 3)
    n = len(P)
    f = [(i * 5 + j, ((i + 1) % n) * 5 + j, ((i + 1) % n) * 5 + j + 1, i * 5 + j + 1) for i in range(n if closed else n - 1) for j in range(4)]
    g = Geo(v, f, sharp=180)
    if (g.normals()[2::5] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def strip(pts, w, h=.004, closed=False):
    """The same band drawn flat in the XZ plane, front -Y, to be laid on a surface with onto()."""
    q = np.asarray(pts, float)
    return bead(np.stack([q[:, 0], 0 * q[:, 0], q[:, 1]], 1), (0, -1, 0), w, h, closed)


def circle(r, n=28, cx=0, cz=0):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([cx + r * cos(a), cz + r * sin(a)], 1)


def band(fn, x0, x1, z0, z1, nx, nz, t=.012, round_=True):
    """A curved strip of surface between x0..x1 and z0..z1, slightly pillowed. x0, x1 may be functions of z."""
    f = lambda q, z: q(z) if callable(q) else np.full_like(z, q)
    z = np.linspace(z0, z1, nz + 1)
    s = np.linspace(0, 1, nx + 1)
    Z, S = np.meshgrid(z, s, indexing='ij')
    X = f(x0, Z) * (1 - S) + f(x1, Z) * S
    v = [(x, -t, q) for x, q in zip(X.ravel(), Z.ravel())] + [(x, 0, q) for x, q in zip(X.ravel(), Z.ravel())]
    k, M = nx + 1, (nx + 1) * (nz + 1)
    F = []
    for i in range(nz):
        for j in range(nx):
            a = i * k + j
            F.append((a, a + 1, a + k + 1, a + k))
    edge = [j for j in range(k)] + [i * k + nx for i in range(1, nz + 1)] + [nz * k + j for j in range(nx - 1, -1, -1)] \
        + [i * k for i in range(nz - 1, 0, -1)]
    for a, b in zip(edge, edge[1:] + edge[:1]):
        F.append((b, a, a + M, b + M))
    return onto(Geo(v, F, sharp=50), fn)


# ---------------------------------------------------------------- robe
# 'cloth' is kept for the thin double layers (robe, cape, sleeves, brim, pages): the light web model leaves up to 38,000 of their
# triangles whole. Solid soft things (hat cone, gloves, cuffs, bow, printed ink) are 'skin', which looks the same.

_PZ = [.055, .10, .16, .24, .33, .42, .50, .57, .64, .70, .76, .81, .85]
_PR = [.485, .462, .418, .350, .285, .235, .203, .182, .174, .168, .150, .118, .080]
_sp = spline(np.stack([_PZ, _PR], 1), 8)
prof = lambda z: np.interp(z, _sp[:, 0], _sp[:, 1])


def robe(a, z, off=0.0):
    """Point of the robe at angle a (0 = front, + = her left) and height z. Ten soft folds open towards the hem."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    f = smoothstep(z, .50, .08)
    r = prof(z) * (1 + .045 * f * cos(NH * a)) + off
    return np.stack([r * sin(a), -r * cos(a), z], -1)


for i in range(NH):
    a = 2 * pi * i / NH
    m.bone(f'hem{i}', robe(a, .36), robe(a, .06), 'skirt')


def robe_w(g):
    """Chest above the belt, hips below it, and the hem on its own ring of bones."""
    x, y, z = g.v.T
    a = np.arctan2(x, -y) % (2 * pi)
    hem = smoothstep(z, .47, .16)
    top = smoothstep(z, .54, .66)
    w = {'chest': (1 - hem) * top, 'hips': (1 - hem) * (1 - top)}
    q = a / (2 * pi) * NH
    k = np.floor(q).astype(int) % NH
    t = smoothstep(q - np.floor(q))
    for i in range(NH):
        w[f'hem{i}'] = hem * ((k == i) * (1 - t) + ((k + 1) % NH == i) * t)
    g.w = ('map', {n: v for n, v in w.items() if v.max() > 0}, 0)
    return g


Nseg = 100
ang = np.linspace(0, 2 * pi, Nseg, endpoint=False)
zs = np.concatenate([np.linspace(.85, .5, 7), np.linspace(.47, .055, 15)])
rows = [robe(ang, z) for z in zs] + [robe(ang, .047, -.008), robe(ang, .055, -.018)] + \
       [robe(ang, z, -.02) for z in np.linspace(.09, .40, 4)]
g = rings(rows)
g.grad(WINE0, WINE1, 'z', .02, .5)
g.tint(WINE2, lambda v, n: .55 * smoothstep(cos(NH * np.arctan2(v[:, 0], -v[:, 1])), .3, 1) * smoothstep(v[:, 2], .5, .15))
inner = np.arange(len(g.v)) >= Nseg * (len(zs) + 1)
g.tint(EMBER0, inner * .75)
m.add(robe_w(g.use('cloth').surface('smooth')))

def robe_n(a, z):
    e = 1e-3
    n = np.cross(robe(a + e, z) - robe(a - e, z), robe(a, z + e) - robe(a, z - e))
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


metric = lambda a0, z0, up=1: (lambda x, z: robe(a0 + x / np.maximum(prof(z0 + z), .1), z0 + z))
gap = lambda z: .034 + .125 * smoothstep(z, .62, .04) ** 1.3        # half the width of the cream front panel, metres
ga = lambda z: gap(z) / prof(z)

# Cream front panel with gold piping.
g = band(robe, lambda z: -ga(z), ga, .058, .80, 8, 28, .010).grad(CREAM1, CREAM0, 'z', .1, .8)
m.add(robe_w(g.use('cloth').surface('smooth')))
for q in (1, -1):
    z = np.linspace(.80, .058, 30)
    m.add(robe_w(bead(robe(q * ga(z), z, .010), robe_n(q * ga(z), z), .015, .010).grad(GOLD0, GOLD1, 'z', .0, .8).use('metal')))
# Ember hem: a band, a gold line and one ordered row of flames.
g = band(robe, lambda z: ga(z) + .02, lambda z: 2 * pi - ga(z) - .02, .056, .116, 100, 3, .010)
m.add(robe_w(g.paint(EMBER1).grad(EMBER0, EMBER1, 'z', .05, .115).use('cloth').surface('smooth')))
a0 = ga(.12) + .02
aa = np.linspace(a0, 2 * pi - a0, 100)
m.add(robe_w(bead(robe(aa, .118, .010), robe_n(aa, .118), .013, .009).paint(GOLD1).use('metal')))
F = 13
for i in range(F):
    a = a0 + (2 * pi - 2 * a0) * (i + .5) / F
    tall = i % 2 == 0
    w, h = (.140, .215) if tall else (.105, .125)
    ln = .5 * float(np.clip((pi - a) * 1.5, -1, 1))
    g = onto(flat(flame(w, h, ln, 11), .016, .008, 3), metric(a, .140)).grad(EMBER0, EMBER2, 'z', .13, .14 + h)
    m.add(robe_w(g.use('cloth').surface('smooth')))
    if tall:
        g = onto(flat(flame(w * .46, h * .52, ln, 8), .010, .006, 2), metric(a, .156)).paint('#ffe08a')
        g.v += robe(np.full(len(g.v), a), .2, .0095) * [1, 1, 0] - robe(np.full(len(g.v), a), .2) * [1, 1, 0]
        m.add(robe_w(g.use('cloth').surface('smooth')))
# One large flame on the front panel.
m.add(robe_w(onto(flat(flame(.15, .22, .5, 13), .014, .008, 4), metric(0, .11)).move(0, -.010, 0).grad(EMBER0, EMBER2, 'z', .1, .33).use('cloth').surface('smooth')))
m.add(robe_w(onto(flat(flame(.07, .115, .5), .012, .006, 3), metric(0, .128)).move(0, -.022, 0).paint('#ffe08a').use('cloth').surface('smooth')))
for z in (.395, .47):
    m.add(robe_w(onto(flat(circle(.021, 18), .009, .006, 3), metric(0, z)).move(0, -.010, 0).paint(GOLD1).use('metal')))

# Sash with a round clasp, and a bow with two long tails on her back.
sash = [robe(ang, z, o) * [1, 1, 0] + [0, 0, z] for z, o in ((.508, .002), (.516, .014), (.534, .024), (.557, .028), (.580, .024), (.598, .014), (.606, .002))]
g = rings(sash, False, 180).grad(EMBER0, EMBER1, 'z', .51, .61).use('skin').surface('smooth')
m.add(robe_w(g))
m.add(robe_w(ball((.050, .024, .050), 28, 12).move(0, -prof(.557) - .024, .557).paint(GOLD1).use('metal')))
m.add(robe_w(ball((.034, .018, .034), 22, 12).move(0, -prof(.557) - .036, .557).grad(EMBER0, EMBER2).use('cloth').surface('smooth')))
for q in (1, -1):
    y = prof(.56) + .035
    loop = ball((.105, .034, .062), 28, 14).warp(lambda v: v * np.stack([1 + 0 * v[:, 0], *2 * [.45 + .55 * smoothstep(v[:, 0], -.10, .03)]], 1)).rot(0, -14, 0).move(.105, 0, .010)
    loop = (loop if q > 0 else loop.mirrored()).move(0, y + .012, .562)          # one plump cushion a side
    m.add(loop.grad(EMBER0, EMBER1, 'z', .49, .64).use('skin').surface('smooth'), 'hips')
    z = np.linspace(.545, .2, 9)
    t = (.545 - z) / .345
    path = robe(pi - q * (.12 + .28 * t), z, .026 + .012 * sin(pi * t))
    tl = tube(path, [(.012 + .036 * k ** .7 * (1 - .55 * max(k - .86, 0) / .14), .012) for k in t], 14, 3, up=(0, 1, 0), sharp=180).grad(EMBER1, EMBER0, 'z', .2, .5)
    m.add(robe_w(tl.use('skin').surface('smooth')))
m.add(ball((.036, .03, .036), 20, 10).move(0, prof(.56) + .045, .56).paint(GOLD1).use('metal'), 'hips')

# ---------------------------------------------------------------- capelet, collar

NC = 9


def cape(a, t):
    """Short shoulder cape: t runs from the neck (0) to its scalloped edge (1)."""
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    r = np.interp(t, [0, .15, .4, .7, 1], [.085, .135, .205, .245, .275])
    z = np.interp(t, [0, .15, .4, .7, 1], [.862, .848, .795, .715, .625]) - .013 * t ** 4 * (1 + cos(NC * a))
    r = r + .010 * t * t * cos(NC * a)
    return np.stack([r * sin(a) * 1.06, -r * cos(a), z], -1)


def cape_w(g):
    x = g.v[:, 0]
    s = smoothstep(np.abs(x), .10, .26) * .55
    g.w = ('map', {'chest': 1 - s, 'arm1.L': s * (x > 0), 'arm1.R': s * (x < 0)}, 0)
    return g


ts = np.linspace(0, 1, 10)
ca = np.linspace(0, 2 * pi, 108, endpoint=False)
rows = [cape(ca, t) for t in ts]
rows += [cape(ca, 1.0) * [.985, .985, 1] + [0, 0, -.007], cape(ca, .97) * [.955, .955, 1]] + [cape(ca, t) * [.93, .93, 1] for t in (.8, .5)]
g = rings(rows).grad(WINE0, WINE2, 'z', .56, .84)
m.add(cape_w(g.use('cloth').surface('smooth')))
m.add(cape_w(rings([      # one plump rolled edge
    cape(ca, .97) * [k, k, 1] + [0, 0, dz] for k, dz in ((1.002, .034), (1.028, .032), (1.052, .016), (1.058, -.004), (1.044, -.020), (1.012, -.026), (.985, -.020))], False, 180
).paint(CREAM1).use('cloth').surface('smooth')))
for i in range(NC):       # one ember drop in every scallop
    a = 2 * pi * (i + .5) / NC
    fn = lambda x, z, a=a: cape(a + x / .25, .83 - z / .33)
    m.add(cape_w(onto(flat(flame(.064, .094, 0, 9), .014, .008, 3), fn).grad(EMBER0, EMBER2, 'z').use('cloth').surface('smooth')))
m.add(lathe([(.07, .835), (.125, .842), (.132, .856), (.122, .87), (.108, .876), (.112, .89), (.15, .905), (.158, .918), (.148, .93), (.09, .93)],
            36, 2, sharp=180).grad(GOLD0, GOLD1, 'z', .82, .93).use('metal'), 'head')
m.add(ball((.036, .02, .036), 24, 12).move(0, -.185, .795).paint(GOLD1).use('metal'), 'chest')
m.add(ball((.023, .014, .023), 18, 10).move(0, -.20, .795).grad(EMBER0, EMBER2).use('cloth').surface('smooth'), 'chest')

# ---------------------------------------------------------------- lantern head


def globe(x, z, r=HR):
    """Point on the glass; x and z are metres along the surface from the middle of the face."""
    az, el = np.asarray(x, float) / HR, np.asarray(z, float) / HR + .16
    return HC + r * np.stack([sin(az) * cos(el), -cos(az) * cos(el), sin(el)], -1)


face = lambda lift, dx=0, dz=0: (lambda x, z: globe(x + dx, z + dz, HR + lift))
sm = lambda o, k=5: spline(np.vstack([o, o[:1]]), k)[:-1]
# The flame lives inside the glass: one skin whose rings follow the outline of the flame, then widen into the sphere.
o = A((0, -.158), (.078, -.144), (.136, -.095), (.160, -.02), (.154, .055), (.160, .140), (.118, .112), (.088, .125), (.054, .172), (.010, .240),
      (-.020, .172), (-.052, .125), (-.088, .112), (-.130, .152), (-.146, .06), (-.158, -.02), (-.134, -.095), (-.077, -.144))
o = spline(np.vstack([o, o[:1]]), 5)[:-1] - [0, -.01]
oa, od = np.arctan2(o[:, 1], o[:, 0]), np.hypot(o[:, 0], o[:, 1]) / HR
k = np.argsort(oa)
pa = np.linspace(-pi, pi, 80, endpoint=False)
pd = np.interp(pa, oa[k], od[k], period=2 * pi)
rows, col = [], []
for t, c in ((0, '#ffac3a'), (.3, '#ffac3a'), (.52, '#ffa636'), (.70, '#ff9f30'), (.78, '#ff962a'), (.92, '#ff8c24'), (.985, '#fb821e'), (1.03, '#f06412')):
    rows.append((t * pd, c))
for t in np.linspace(.08, 1, 17):
    th = (1.03 * pd) * (1 - t) ** 1.5 + (1 - (1 - t) ** 1.5) * (1.0 + (pi - 1.0) * t)
    rows.append((th if t < 1 else th * 0 + pi, mix('#ee6212', '#a82c0e', smoothstep(t, .05, .8))))
Rf = np.array(Euler((-.115, 0, 0)).to_matrix())        # the middle of the face looks up a little
pt = []
for th, c in rows:
    v = np.stack([sin(th) * cos(pa), -cos(th), sin(th) * sin(pa)], 1) * HR
    v = v[:1] if np.ptp(th) == 0 and (th[0] == 0 or th[0] == pi) else v
    pt.append(HC + v @ Rf.T)
    col += [rgb(c)] * len(v)
g = rings(pt, False, 180)
g.col[:, :3] = np.array(col)
n = (g.v - HC) / HR                                    # soft light on the glass, high on one side, faint below on the other
for az, el, wa, we, c, k in ((-50, 16, 9, 20, '#ffd9a0', .8),):
    u, w = np.degrees(np.arctan2(n[:, 0], -n[:, 1])) - az, np.degrees(np.arcsin(np.clip(n[:, 2], -1, 1))) - el
    g.tint(c, smoothstep(np.hypot(u / wa, w / we), 1.25, .2) * k)
m.add(g.use('glow:#ff9a2e'), 'head')
# A stern face: narrow slanted sockets with burning slits, heavy brows that press down on them, a thin closed mouth.
EYE_ = A((-.038, -.016), (-.014, .004), (.018, .021), (.050, .032), (.043, .006), (.018, -.014), (-.012, -.022))      # from the nose outwards
for q, n in ((1, '.L'), (-1, '.R')):
    ex = q * .064
    sock = EYE_ * [q, 1]
    m.add(onto(flat(sm(sock, 5), .003, .005, 4), face(.010, ex, .020)).paint(INK).use('glow:#2c1050'), 'eye' + n)
    mid = A(q * .006, .003)
    m.add(onto(flat(sm(mid + (sock - mid) * [.74, .56], 5), .003, .003, 3), face(.0165, ex, .020)).grad('#ffe886', '#fffdf0', 'z').use('glow:#ffd25a'), 'eye' + n)
    m.add(onto(flat(circle(1, 16) * [.0052, .0115], .003, .002, 2), face(.021, ex + q * .008, .024)).paint(INK).use('glow:#2c1050'), 'eye' + n)
    b = spline([(q * .018, .033), (q * .052, .055), (q * .090, .079), (q * .124, .086)], 6)
    m.add(onto(strip(b, [.0030 + .0085 * sin(pi * min(k * 1.15 + .16, 1)) ** .7 for k in np.linspace(0, 1, len(b))], .007), face(.010)).paint(INK).use('glow:#2c1050'), 'brow' + n)
b = spline([(-.048, -.058), (-.018, -.056), (.016, -.057), (.050, -.058)], 6)
m.add(onto(strip(b, [.0008 + .0042 * sin(pi * k) for k in np.linspace(.04, .96, len(b))], .003), face(.004)).paint(INK).use('glow:#2c1050'), 'head')
# Lantern frame behind the face: two broad ribs and an equator, laid on the glass.
for a in (150, 210):
    e, a = np.radians(np.linspace(-58, 60, 20)), math.radians(a)
    n = np.stack([sin(a) * cos(e), -cos(a) * cos(e), sin(e)], 1)
    m.add(bead(HC + (HR + .002) * n, n, .019, .013).grad(GOLD0, GOLD1, 'z').use('metal'), 'head')
a = np.radians(np.linspace(103, 257, 36))
n = np.stack([sin(a), -cos(a), 0 * a], 1)
m.add(bead(HC + (HR + .004) * n, n, .019, .013).paint(GOLD1).use('metal'), 'head')
for q in (1, -1):
    m.add(ball((.024, .034, .034), 24, 14).move(q * (HR + .008), .054, HC[2]).paint(GOLD1).use('metal'), 'head')
# Two flame locks escape under the hat on each side.
for q, n in ((1, '.L'), (-1, '.R')):
    p = [(q * .20, -.045, 1.10), (q * .262, -.06, 1.085), (q * .30, -.075, 1.02), (q * .285, -.085, .955), (q * .325, -.095, .905)]
    m.bone('lock' + n, p[0], p[3], 'head')
    m.add(tube(p, [.032, .044, .040, .027, .008], 14, 4, sharp=180).grad(EMBER2, EMBER0, 'z', .92, 1.1).use('skin').surface('smooth'), 'lock' + n)
    p = [(q * .20, .03, 1.10), (q * .27, .04, 1.07), (q * .31, .05, 1.00), (q * .345, .055, .97)]
    m.add(tube(p, [.030, .036, .026, .008], 12, 4, sharp=180).grad(EMBER1, EMBER0, 'z', .97, 1.1).use('skin').surface('smooth'), 'lock' + n)

# A flame ponytail: what she shows to whoever stands behind her.
pt = [(0, .185, 1.030), (0, .32, 1.045), (.02, .475, .985), (-.02, .575, .865), (.03, .660, .735), (-.01, .780, .630)]
pony = m.chain('pony', [pt[0], pt[2], pt[3], pt[5]], 'head')
flute = np.linspace(0, 2 * pi, 30, endpoint=False)
flute = np.stack([cos(flute), sin(flute)], 1) * (1 + .055 * cos(5 * flute))[:, None]       # five shallow strands run down the flame
m.add(tube(pt, [.050, .095, .118, .100, .060, .014], 14, 5, section=flute, twist=50, sharp=180).grad(EMBER2, EMBER0, 'z', .62, 1.06).use('skin').surface('smooth'), bones=pony, power=5)
for q in (1, -1):
    o = [(q * .02, .24, 1.03), (q * .09, .38, 1.01), (q * .14, .48, .92), (q * .12, .55, .83), (q * .19, .64, .76)]
    m.add(tube(o, [.040, .066, .064, .042, .012], 16, 4, sharp=180).grad(EMBER1, EMBER0, 'z', .72, 1.04).use('skin').surface('smooth'), bones=pony, power=5)
m.add(ring(.056, .021, 28, 10, sharp=180).aim((0, .222, 1.034), (0, 1, .1)).paint(GOLD1).use('metal'), 'head')

# ---------------------------------------------------------------- hat (modelled upright, then set back on the head)

TILT = -4
HO = A(0, .015, 1.185)
RT = np.array(Euler((math.radians(TILT), math.radians(-8), 0)).to_matrix())
hat = lambda p: HO + np.asarray(p, float) @ RT.T
RI = .185


def brim(a, t):
    """Top of the brim: t from the crown (0) to the edge (1). A wide saucer, turned up most over the face, so that head and shoulders show from above."""
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    f = (1 + cos(a)) / 2
    R = .485 - .065 * f ** 2
    r = RI + (R - RI) * t
    t = np.maximum(t, 0)
    z = (.135 + .055 * f ** 2) * t ** 2 + .016 * t ** 2 * cos(2 * a)
    return np.stack([r * sin(a), -r * cos(a), z], -1)


m.bone('hat', hat((0, 0, 0)), hat((0, 0, .12)), 'head')
for a, n in ((0, 'brimF'), (pi / 2, 'brim.L'), (pi, 'brimB'), (-pi / 2, 'brim.R')):
    m.bone(n, hat(brim(a, .15)), hat(brim(a, 1)), 'hat')


def brim_w(g):
    p = (g.v - HO) @ RT
    a = np.arctan2(p[:, 0], -p[:, 1])
    t = smoothstep(np.hypot(p[:, 0], p[:, 1]), .22, .47)
    w = {'hat': 1 - t}
    for c, n in ((0, 'brimF'), (pi / 2, 'brim.L'), (pi, 'brimB'), (-pi / 2, 'brim.R')):
        w[n] = t * np.maximum(cos(a - c), 0) ** 2
    g.w = ('map', w, 0)
    return g


ts = np.linspace(-.12, 1, 15)
up_ = A(0, 0, 1)
rows = [hat(brim(ang, t) + up_ * .012) for t in ts] + [hat(brim(ang, 1.012)), hat(brim(ang, 1) - up_ * .012)]
k = len(rows)
tb = ts[::-2]
rows += [hat(brim(ang, t) - up_ * .012) for t in tb]
g = rings(rows)
top = np.arange(len(g.v)) < Nseg * k
t = np.concatenate([np.repeat(ts, Nseg), np.ones(Nseg * 2), np.repeat(tb, Nseg)])
g.col[:, :3] = np.where(top[:, None], mix(WINE1, WINE2, smoothstep(t, .0, 1)), mix(EMBER0, EMBER1, smoothstep(t, .1, .9)))
m.add(brim_w(g.use('cloth').surface('smooth')))
aa = np.append(ang, 0)
sec = np.linspace(0, 2 * pi, 10, endpoint=False)


def hoop(t, r, up=0.0, squash=1.0):
    """A round trim that runs along the brim."""
    c = brim(ang, t) + up_ * up
    o = unit(A(1, 0, 0))
    d = brim(ang, t + .01) - brim(ang, t)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    e = np.cross(np.roll(c, -1, 0) - np.roll(c, 1, 0), d)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    q = [hat(c + d * r * cos(s) + e * r * squash * sin(s)) for s in sec]
    return rings(q + [q[0]], False, 180)


m.add(brim_w(hoop(1.0, .0215).paint(GOLD1).use('metal')))
NB = 10
for i in range(NB):        # flames stand on the inlaid line and point to the edge of the crown
    a = 2 * pi * (i + .5) / NB
    big = i % 2 == 0
    w, h = (.112, .158) if big else (.084, .104)

    def fn(x, z, a=a):
        L = .30
        return hat(brim(a + x / .40, .80 - z / L) + up_ * .012)
    s = .5 if a < pi else -.5
    g = onto(flat(flame(w, h, s, 10), .016, .008, 3), fn)
    g.col[:, :3] = mix(EMBER0, EMBER2, smoothstep(g.p0[:, 2], 0, h))
    m.add(brim_w(g.use('cloth').surface('smooth')))

# The crown rises, leans over and ends in one bold curl, on her right side, away from the book.
E = A(-1, 0, 0)        # seen side on from all four battle diagonals
curl = [(0, -.01), (.0, .11), (.0, .225), (.035, .345), (.125, .445), (.265, .480), (.400, .425), (.455, .305), (.400, .200), (.290, .195), (.265, .285)]
rad = [.194, .165, .137, .112, .090, .072, .058, .047, .037, .028, .018]
UP = unit(A(0, -.26, 1))       # upright once the head leans back
P0 = hat((0, 0, 0))
curl = [(a * 1.08, b * 1.05) for a, b in curl]
P = np.array([P0 + E * a + (UP if i > 1 else unit(UP + RT[:, 2] * (2 - i))) * b for i, (a, b) in enumerate(curl)])
crown = m.chain('hat', [P[1], P[3], P[4], P[5], P[6], P[8], P[10]], 'hat')
g = tube(P, rad, 36, 5, up=(0, 1, 0), sharp=180)
arc_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
g.col[:, :3] = mix(WINE1, WINE2, smoothstep(g.v[:, 2], 1.15, 1.6))
near = np.linalg.norm(g.v - P[-1], axis=1)
g.tint(EMBER1, smoothstep(near, .16, .03) * .9)
m.add(g.use('skin').surface('smooth'), bones=['hat'] + crown, power=5)
m.add(ball(.034, 20, 12).move(*(P[-1] + unit(P[-1] - P[-2]) * .03)).grad(EMBER1, '#ffe08a', 'z').use(GLOW), crown[-1])
hb = P[0]
ax = unit(P[1] - P[0])


def crown_ring(z, off, ang=np.linspace(0, 2 * pi, 60, endpoint=False)):
    """Ring around the crown at height z above the brim."""
    c = P[0] + (P[1] - P[0]) * (z / .12)
    r = np.interp(z, [0, .12, .24], rad[:3]) + off
    x = unit(np.cross(A(0, 1, 0), ax))
    y = np.cross(ax, x)
    return c + r * (np.outer(sin(ang), x) - np.outer(cos(ang), y))


g = rings([crown_ring(z, o) for z, o in ((.056, 0), (.060, .012), (.072, .021), (.088, .024), (.112, .021), (.130, .012), (.136, 0))], False, 180).paint(CREAM1).use('skin').surface('smooth')
m.add(g.grad(CREAM0, CREAM1, 'z'), 'hat')
for z in (.064,):         # one gold cord at its foot
    q = [crown_ring(z + .013 * sin(s), .014 + .013 * cos(s)) for s in sec]
    m.add(rings(q + [q[0]], False, 180).paint(GOLD1).use('metal'), 'hat')
fr = crown_ring(.092, .022)[0]
no = unit(fr - (P[0] + (P[1] - P[0]) * .77))
m.add(ball((.064, .026, .064), 32, 14).aim(fr, ax, no).paint(GOLD1).use('metal'), 'hat')
m.add(flat(flame(.066, .088, .4, 9), .014, .010, 4).move(0, 0, -.040).aim(fr + no * .0225, ax, no).grad(EMBER0, EMBER2, 'z').use('cloth').surface('smooth'), 'hat')

# ---------------------------------------------------------------- sleeves, gloves, boots

for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    X = np.linspace(.10, .50, 14)
    k = (X - .10) / .40
    N = 44
    b = np.linspace(0, 2 * pi, N, endpoint=False)
    ry = .058 + .058 * k ** 1.5
    rz = .062 + .112 * k ** 1.7
    cz = .737 - .070 * k ** 1.7
    ring_ = lambda x, a, c, z, dx=0.0: np.stack([x - .055 * (sin(b) * .5 + .5) * dx, a * cos(b), z + c * sin(b)], 1) * q
    rows = [ring_(x, a, c, z, d) for x, a, c, z, d in zip(X, ry, rz, cz, k ** 2)]
    e = (X[-1], ry[-1], rz[-1], cz[-1], 1)
    rows += [ring_(e[0] + .004, e[1] - .008, e[2] - .008, e[3], 1)]
    kk = len(rows)
    rows += [ring_(x, a - .014, c - .014, z, d) for x, a, c, z, d in list(zip(X, ry, rz, cz, k ** 2))[::-1][:9]]
    g = rings(rows)
    out = np.arange(len(g.v)) < N * kk
    g.col[:, :3] = np.where(out[:, None], mix(WINE1, WINE2, smoothstep(np.abs(g.v[:, 0]), .1, .5)), rgb(EMBER0))

    def sleeve_w(g, n=n):
        x, z = np.abs(g.v[:, 0]), g.v[:, 2]
        up = smoothstep(x, .27, .36)
        sl = smoothstep(z, .74, .60) * smoothstep(x, .36, .47) * .85
        g.w = ('map', {'arm1' + n: 1 - up, 'arm2' + n: up * (1 - sl), 'sleeve' + n: up * sl}, 0)
        return g
    m.add(sleeve_w(g.use('cloth').surface('smooth')))
    e = np.radians(np.linspace(0, 360, 13)[:-1])          # one plump cream roll round the mouth of the sleeve
    cuff = [ring_(X[-1] - .020 + .026 * sin(s), ry[-1] - .003 + .017 * cos(s), rz[-1] - .003 + .017 * cos(s), cz[-1], 1) for s in e]
    m.add(sleeve_w(rings(cuff + [cuff[0]], False, 180).paint(CREAM1).use('skin').surface('smooth')))
    # Glove: a round hand with three fingers and a thumb.
    W0 = WR + A(.0, 0, 0)
    parts = [tube([W0 + A(-.10, 0, 0), W0 + A(.0, 0, 0)], [.034, .032], 16, 4),
             ball((.052, .046, .034), 20, 12).move(*(W0 + A(.045, 0, 0)))]
    for y, l in ((-.030, .060), (0, .070), (.030, .058)):
        parts.append(tube([W0 + A(.07, y * .8, .004), W0 + A(.07 + l * .6, y * 1.15, .000), W0 + A(.07 + l, y * 1.25, -.014)], [.0195, .0185, .0165], 12, 4))
    parts.append(tube([W0 + A(.025, -.035, 0), W0 + A(.055, -.068, .004), W0 + A(.085, -.078, .000)], [.021, .019, .0165], 12, 4))
    parts = [p.warp(lambda v: W0 + (v - W0) * 1.22) for p in parts]
    gl = fuse([p.warp(lambda v: v * q) if q[0] > 0 else p.mirrored() for p in parts], voxel=.0065, smooth=12, tris=2400).paint(CREAM1).use('skin').surface('smooth')
    m.add(gl, bones=['arm2' + n, 'hand' + n], power=8)
    cf = lathe([(.028, -.016), (.042, -.014), (.050, 0), (.042, .014), (.028, .016)], 28, 2, sharp=180).rot(0, 90, 0).move(*(W0 * q + A(-.012, 0, 0) * q))
    m.add(cf.paint(GOLD1).use('metal'), 'hand' + n)
    # Boots with a turned-up toe.
    f = [(.115, -.10, .22), (.115, -.12, .14), (.115, -.15, .075), (.12, -.30, .062), (.128, -.42, .062), (.132, -.505, .085), (.133, -.530, .125)]
    bt = tube([A(*p) * q for p in f], [(.05, .05), (.052, .055), (.06, .062), (.066, .058), (.07, .056), (.048, .044), (.024, .024)], 24, 4, sharp=180).grad(WINE0, WINE2, 'y', -.1, -.5)
    m.add(bt.move(0, -AHEAD, 0).use('skin').surface('smooth'), 'foot' + n)
    m.add(ball(.026, 20, 12).move(*(A(.133, -.532 - AHEAD, .145) * q)).paint(GOLD1).use('metal'), 'foot' + n)
    so = tube([A(.115, -.09, .014) * q, A(.12, -.28, .014) * q, A(.128, -.47, .016) * q], [(.055, .014), (.066, .014), (.052, .014)], 14, 3, sharp=180)
    m.add(so.move(0, -AHEAD, 0).paint(EMBER0).use('skin').surface('smooth'), 'foot' + n)

# ---------------------------------------------------------------- the book (modelled open and flat, pages to the front)

bk = lambda p: BC + np.asarray(p, float)
m.bone('book', bk((0, 0, -.2)), bk((0, 0, .2)), 'root')
m.bone('bookA', bk((BT, 0, 0)), bk((BT + .5, 0, 0)), 'book')       # her left half
m.bone('bookB', bk((-BT, 0, 0)), bk((-BT - .5, 0, 0)), 'book')     # her right half; its cover is the shield
for i in (1, 2, 3):
    y = -.03 - APART * i
    m.bone(f'page{i}', bk((0, y, 0)), bk((.45, y, 0)), 'book')
    m.bone(f'page{i}b', bk((.45, y, 0)), bk((.95, y, 0)), f'page{i}')
rib = m.chain('ribbon', [bk((0, -.075, .1)), bk((.01, -.085, -.45)), bk((.02, -.06, -.80)), bk((.03, -.05, -1.05))], 'book')


def rrect(x0, x1, z0, z1, r, n=6):
    """Rectangle with round corners."""
    o = []
    for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for t in np.radians(np.linspace(a, a + 90, n)):
            o.append((cx + r * cos(t), cz + r * sin(t)))
    return np.array(o)


def path_tube(o, y, r, **kw):
    """Round trim along a closed outline in the XZ plane."""
    o = np.vstack([o, o[:1]])
    return tube(np.stack([o[:, 0], np.full(len(o), y), o[:, 1]], 1), r, 6, 1, cap='none', up=(0, 1, 0), **kw)


ptop = lambda s: np.interp(s, *spline(np.stack([[0, .05, .14, .28, .5, .75, 1], [.052, .090, .118, .120, .110, .099, .090]], 1), 6).T)
PX, PZ = BT + BW - .050, BH / 2 - .045


def page_w(g, q):
    x = (g.v[:, 0] - BC[0]) * q
    t = smoothstep(x, .0, .20)
    g.w = ('map', {'book': 1 - t, 'bookA' if q > 0 else 'bookB': t}, 0)
    return g


for q, bn in ((1, 'bookA'), (-1, 'bookB')):
    side = lambda g: (g if q > 0 else g.mirrored()).move(*BC)
    cx = BT + BW / 2
    # The cover is stitched from nested outlines: round edges, no fans of thin triangles at the corners.
    def ol(d, y):
        o_ = rrect(BT - .01 + d, BT + BW - d, -BH / 2 + d, BH / 2 - d, .05 - d * .1)
        p_ = []
        for k_ in range(24):       # points that spread slowly along the straight sides keep the corners calm when rounded
            a_, b_ = o_[k_], o_[(k_ + 1) % 24]
            p_ += [a_ + (b_ - a_) * t for t in ((0, .02, .06, .15, .35, .65, .85, .94, .98) if k_ % 6 == 5 else (0,))]
        p_ = np.array(p_)
        return np.stack([p_[:, 0], np.full(len(p_), y), p_[:, 1]], 1)
    cv = rings([ol(.26, -.018), ol(.10, -.018), ol(.03, -.018), ol(.010, -.018), ol(.0, -.010), ol(.0, .010), ol(.010, .018), ol(.03, .018), ol(.10, .018), ol(.26, .018)], True, 180)
    c_ = np.array([BT + BW / 2, 0, 0])
    if ((cv.v - c_) * cv.normals()).sum() < 0:
        cv.f = [t[::-1] for t in cv.f]
    cv.grad(WINE0, WINE2, (.4, 0, 1), -.6, 1.2).use('skin').surface('smooth')
    m.add(side(cv), bn)
    o = rrect(BT + .075, BT + BW - .075, -BH / 2 + .075, BH / 2 - .075, .13, 9)      # one gold line follows the cover
    o = spline(np.vstack([o, o[:1]]), 1)[:-1]
    m.add(side(bead(np.stack([o[:, 0], np.full(len(o), .018), o[:, 1]], 1), (0, 1, 0), .015, .010, True).paint(GOLD1).use('metal')), bn)
    for sx, sz in ((0, 1), (0, -1), (1, 1), (1, -1)):       # gold corners, both faces
        x, z = (BT + BW + .008, BT - .012)[sx == 0], sz * (BH / 2 + .008)
        u = -1 if sx else 1
        L = .17 if sx else .11
        o = [(.012, .0), (.05, 0), (L * .6, 0), (L * .93, .0), (L * .98, .02), (L * .90, .05), (L * .52, L * .52), (.05, L * .90), (.02, L * .98), (0, L * .93), (0, L * .6), (0, .05), (0, .012)]
        o = np.array(o) * [u, -sz] + [x, z]
        for _ in range(2):
            o = np.stack([o, (o + np.roll(o, -1, 0)) / 2], 1).reshape(-1, 2) if len(o) < 20 else o
            o = o * .5 + (np.roll(o, 1, 0) + np.roll(o, -1, 0)) * .25
        c_ = o.mean(0)
        lay = lambda t, y: np.stack([(c_ + (o - c_) * t)[:, 0], np.full(len(o), y), (c_ + (o - c_) * t)[:, 1]], 1)
        g = rings([lay(t, y) for t, y in ((.45, -.036), (.76, -.034), (.93, -.027), (1, -.012), (1, .012), (.93, .027), (.76, .034), (.45, .036))], True, 180)
        if ((g.v - [c_[0], 0, c_[1]]) * g.normals()).sum() < 0:
            g.f = [t[::-1] for t in g.f]
        m.add(side(g.paint(GOLD1).use('metal')), bn)
    # Medallion on the outer face: gold ring, dark field, burning flame, eight pearls.
    face_ = lambda g: g.rot(0, 0, 180).move(cx, .019, 0)
    m.add(side(face_(ring(.262, .024, 48, 8, sharp=180).rot(90, 0, 0)).paint(GOLD1).use('metal')), bn)
    m.add(side(face_(flat(circle(.255, 48), .012, .016, 5)).paint(WINE0).use('skin').surface('smooth')), bn)
    m.add(side(face_(flat(flame(.24, .36, .5 * q, 17), .02, .028, 6).move(0, -.018, -.165)).grad(EMBER0, EMBER2, 'z', -.16, .2).use('cloth').surface('smooth')), bn)
    m.add(side(face_(flat(flame(.115, .175, .5 * q, 13), .016, .016, 5).move(0, -.046, -.135)).paint('#ffe08a').use('cloth').surface('smooth')), bn)
    # Page block: smooth top, layered edges.
    s = np.concatenate([np.linspace(0, .3, 12), np.linspace(.34, 1, 14)])
    LY = 4
    lay = lambda k, z: np.stack([s * PX - .012 * (1 - k / LY) * (s > .99) * 0, -(.018 + (ptop(s) - .018) * k / LY), np.full(len(s), z)], 1)
    v, f, col = [], [], []

    def grid(pts, c):
        a, b = pts.shape[:2]
        n0 = len(v)
        v.extend(pts.reshape(-1, 3))
        col.extend(c.reshape(-1, 3))
        for i in range(a - 1):
            for j in range(b - 1):
                w = n0 + i * b + j
                f.append((w, w + 1, w + b + 1, w + b))
    zz = np.linspace(-PZ, PZ, 5)
    T = np.array([lay(LY, z) for z in zz])
    grid(T, np.broadcast_to(mix('#d9a066', CREAM1, smoothstep(s, .0, .22)), T.shape))
    for z, sg in ((PZ, 1), (-PZ, -1)):
        for k in range(LY):
            c = np.array([lay(k, z), lay(k + 1, z)])[::-sg]
            grid(c, np.broadcast_to(rgb(CREAM1 if k % 2 else '#e2b27a'), c.shape))
    for k in range(LY):
        c = np.array([[lay(k, z)[-1] for z in zz], [lay(k + 1, z)[-1] for z in zz]])[::-1]
        grid(c, np.broadcast_to(rgb(CREAM1 if k % 2 else '#e2b27a'), c.shape))
    g = Geo(v, f, sharp=50)
    g.col[:, :3] = np.array(col)
    m.add(page_w(side(g.use('cloth').surface('smooth')), q))

# Spine: a round back with four gold bands.
b = np.linspace(0, pi, 15)
sec = np.array([(BT * 1.06 * cos(t), .004 + .062 * sin(t)) for t in b] + [(BT * q, -.014) for q in (-.98, -.5, 0, .5, .98)])
sc = sec.mean(0)
sp = [np.column_stack([(sc + (sec - sc) * k)[:, 0], (sc + (sec - sc) * k)[:, 1], np.full(len(sec), z)]) for k, z in
      ((.35, -BH / 2), (.80, -BH / 2), (.96, -BH / 2 + .006), (1, -BH / 2 + .022), (1, -BH / 2 + .05), (1, -BH / 2 + .13), (1, -BH / 2 + .4), (1, BH / 2 - .4), (1, BH / 2 - .13), (1, BH / 2 - .05), (1, BH / 2 - .022), (.96, BH / 2 - .006), (.80, BH / 2), (.35, BH / 2))]
spine = rings(sp, True, 180)
if ((spine.v - spine.v.mean(0)) * spine.normals()).sum() < 0:
    spine.f = [t[::-1] for t in spine.f]
m.add(spine.move(*BC).grad(WINE0, WINE2, 'z').use('skin').surface('smooth'), 'book')
for z in (-.40, .40):
    p = [(BT * 1.08 * cos(t), .008 + .068 * sin(t), z) for t in b]
    m.add(tube(p, [(.013, .034)] * len(p), 12, 1, up=(0, 0, 1), sharp=180).move(*BC).paint(GOLD1).use('metal'), 'book')
m.add(flat(flame(.12, .2, .4), .014, .014, 4).rot(0, 0, 180).move(0, .066, -.1).move(*BC).grad(EMBER0, EMBER2, 'z').use('cloth').surface('smooth'), 'book')


def page(q, dy=0.0, lift=0.0):
    """Surface of the open page on side q: x metres from the gutter, z up."""
    return lambda x, z: BC + np.stack([x, -(ptop(np.abs(x) / PX) + dy + lift), z], -1)


# Right-hand page (his right, her right hand): the spell of three fires.
ink = lambda g, c=INK: g.paint(c).use('skin').surface('smooth')
PB = page(-1, .002)
cx = -.56


def flat_ring(R, w, n=52):
    """A printed ring in the XZ plane: a low band without an edge."""
    return strip(circle(R, n), w, .003, True)


CZ = .10
for R, w, c in ((.335, .017, INK), (.285, .010, EMBER0)):
    m.add(page_w(ink(onto(flat_ring(R, w).move(cx, 0, CZ), PB), c), -1))
for i in range(3):
    a = 90 + 120 * i
    fl = flat(flame(.155, .215, .6, 11), .006, .004, 4).move(0, 0, .030).rot(0, 90 - a, 0).move(cx, 0, CZ)
    m.add(page_w(onto(fl, PB).use('skin').surface('smooth').paint(EMBER0), -1))
    a = math.radians(a + 60)
    m.add(page_w(ink(onto(flat(circle(.030, 18), .006, .003, 2).move(cx + .20 * cos(a), 0, CZ + .20 * sin(a)), PB)), -1))

def rune(k, s):
    """Six simple signs of the ember script."""
    bar = lambda x0, x1, z0, z1: flat(rrect(x0 * s, x1 * s, z0 * s, z1 * s, min(x1 - x0, z1 - z0) * s * .48, 4), .003, .002, 1)
    dot = lambda x, z, r=.17: flat(circle(s * r, 10), .003, .002, 1).move(x * s, 0, z * s)
    cup = lambda z, a0, a1: strip([(s * .38 * cos(t), s * (.38 * sin(t) + z)) for t in np.radians(np.linspace(a0, a1, 10))], s * .12, .003)
    return [[flat_ring(s * .42, .011, 20), dot(0, 0)],
            [cup(.15, 180, 360), dot(0, .42)],
            [bar(-.5, .5, -.62, -.38), bar(-.5, .5, -.12, .12), bar(-.5, .1, .38, .62)],
            [bar(-.12, .12, -.62, .35), cup(.45, 180, 360)],
            [cup(-.2, 0, 180), bar(-.5, .5, -.62, -.40)],
            [bar(-.12, .12, -.6, .6), dot(-.42, 0), dot(.42, 0)]][k]


for j in range(5):
    for p in rune((0, 2, 4, 1, 3)[j], .076):
        m.add(page_w(ink(onto(p.move(cx + (j - 2) * .135, 0, -.42), PB)), -1))

# Three loose pages on the other half; the top one is written on.
for i in (1, 2, 3):
    fn = page(1, .004 + .007 * i + APART * i)
    g = band(fn, .012, PX - .02 - .012 * i, -PZ + .01, PZ - .01, 20, 3, .004)
    c = mix('#d9a066', CREAM1, smoothstep(g.v[:, 0] - BC[0], .0, .2))
    g.col[:, :3] = c
    wb = lambda g, i=i: (lambda t: setattr(g, 'w', ('map', {f'page{i}': 1 - t, f'page{i}b': t}, 0)) or g)(smoothstep(g.v[:, 0] - BC[0], .28, .62))
    m.add(wb(g.use('cloth').surface('smooth')))
    if i == 3:
        fn = page(1, .004 + .007 * i + .0068 + APART * i)
        m.add(wb(onto(flat(flame(.17, .24, .5, 11), .006, .005, 4).move(.27, 0, .31), fn).paint(EMBER0).use('skin').surface('smooth')))
        for r, (z, row) in enumerate(((.40, (2, 5)), (.10, (1, 0, 3)), (-.16, (5, 2, 4)), (-.42, (3, 0, 1)))):
            for j, k in enumerate(row):
                for p in rune(k, .108):
                    m.add(wb(ink(onto(p.move((.56 if r == 0 else .26) + j * .235, 0, z), fn), EMBER0 if (r, j) in ((2, 1),) else INK)))

rp = [bk(p) for p in ((0, -.066, .62), (0, -.070, .2), (.004, -.085, -.35), (.012, -.085, -.70), (.022, -.055, -.86), (.03, -.05, -1.06))]
m.add(tube(rp, [(.026, .008)] * 4 + [(.036, .008), (.044, .008)], 12, 6, up=(0, 1, 0), sharp=180).grad(EMBER0, EMBER1, 'z').use('cloth').surface('smooth'),
      bones=['book'] + rib, power=4)
m.add(tube([(0, 0, .012), (0, 0, -.03), (0, 0, -.07), (0, 0, -.115)], [(.046, .012), (.056, .017), (.040, .015), (.010, .007)], 16, 4, up=(0, 1, 0), sharp=180).move(*rp[-1]).paint(GOLD1).use('metal'), rib[-1])

# ---------------------------------------------------------------- stance

BSTAND = Euler([math.radians(v) for v in (-40, 6, -10)], 'XYZ')
STANCE = {
    'hips': (0, 0, 0), 'chest': (-3, 0, 0), 'head': (-10, 5, 0),
    'arm1.L': (0, 12, -16), 'arm2.L': (0, -28, -14), 'hand.L': (0, -10, 0),
    'arm1.R': (0, -34, 26), 'arm2.R': (0, 78, 26), 'hand.R': (0, 6, 0),
    'book': dict(rot=(-40, 6, -10), loc=tuple(HOME - BC)), 'bookA': (0, 0, -13), 'bookB': (0, 0, 13),
    **{f'page{i}': dict(rot=(0, 0, (-3, -8, -15)[i - 1]), loc=(0, APART * i * KB, 0)) for i in (1, 2, 3)}, 'page1b': (0, 0, 2), 'page2b': (0, 0, 5), 'page3b': (0, 0, 9),
    'foot.L': dict(rot=(0, 0, 14), loc=(0, AHEAD, 0)), 'foot.R': dict(rot=(0, 0, -14), loc=(0, AHEAD, 0)),
}
m.stance(STANCE)

rot_of = lambda b: (STANCE.get(b, (0, 0, 0)) if not isinstance(STANCE.get(b), dict) else STANCE[b]['rot'])
quat = lambda r: Euler([math.radians(v) for v in r], 'XYZ').to_quaternion()


def to(bone, rot):
    """The extra rotation that brings a bone to an absolute one, whatever the stance."""
    e = (quat(rot) @ quat(rot_of(bone)).inverted()).to_euler('XYZ')
    return tuple(math.degrees(v) for v in e)


def arms(L=None, R=None):
    """Arm poses as (raise, forward, elbow raise, elbow forward) in degrees from straight out sideways."""
    d = {}
    for n, q, a in (('.L', -1, L), ('.R', 1, R)):
        if a:
            d['arm1' + n] = to('arm1' + n, (0, q * a[0], q * a[1]))
            d['arm2' + n] = to('arm2' + n, (0, q * a[2], q * a[3]))
    return d


def book(pos, rot, open_=1.0, pages=None):
    """Book pose: absolute position and rotation; open_ 1 = as in the stance, 0 = shut."""
    k = 1 - open_
    d = {'book': dict(loc=tuple(np.asarray(pos, float) - HOME), rot=to('book', rot)),
         'bookA': (0, 0, -76.5 * k), 'bookB': (0, 0, 76.5 * k)}
    for i, z in enumerate(pages or [(-87 * k, -82 * k, -75 * k)][0]):
        z, zb = z if isinstance(z, tuple) else (z, -(2, 5, 9)[i] * k)
        d[f'page{i + 1}'], d[f'page{i + 1}b'] = (0, 0, z), (0, 0, zb)
    return d


# ---------------------------------------------------------------- springs

def track(keys, L, b, what):
    t = {0: (0, 0, 0), L: (0, 0, 0)}
    for f, p in keys.items():
        if b in p:
            k = p[b] if isinstance(p[b], dict) else {'rot': p[b]}
            t[f] = k.get(what, (0, 0, 0))
    fr = sorted(t)
    return np.array([[_ez(f, fr, [t[q][i] for q in fr]) for i in range(3)] for f in range(L + 1)], float)


from forge import _ease as _ez  # noqa: E402


def spring(x, w=.55, z=.32, loop=False):
    """Damped follower of a signal, one value a frame."""
    y, v, out = np.zeros(x.shape[1]), np.zeros(x.shape[1]), np.zeros_like(x)
    for r in range(3 if loop else 1):
        for f in range(len(x)):
            for _ in range(4):
                v += (w * w * (x[f] - y) - 2 * z * w * v) / 4
                y = y + v / 4
            out[f] = y
    return out


def drag(L, keys, air=None, loop=False, breeze=1.0, amp=1.0):
    """Add what trails behind the body: hat, brim, locks, sleeves, hem, bookmark. air: {frame: height} of a hop."""
    rad_ = math.pi / 180
    hl, hr, cr, dr = (track(keys, L, *q) for q in (('hips', 'loc'), ('hips', 'rot'), ('chest', 'rot'), ('head', 'rot')))
    lean = hr + cr
    head = hl + np.stack([lean[:, 1] * rad_ * .5, -lean[:, 0] * rad_ * .5, 0 * lean[:, 0]], 1)
    tip = head + np.stack([dr[:, 1], -dr[:, 0], 0 * dr[:, 0]], 1) * rad_ * .4
    vel = lambda p: np.vstack([[0, 0, 0], np.diff(p, axis=0)])
    vt, vh = spring(vel(tip), loop=loop), spring(vel(hl), .5, .35, loop)
    bl = track(keys, L, 'book', 'loc')
    vb = spring(vel(bl), .45, .3, loop)
    env = np.ones(L + 1) if loop else smoothstep(np.arange(L + 1), L, L - 10) * 1.0
    a_f = sorted({0: 0, L: 0, **(air or {})}.items())
    hz = np.array([_ez(f, [q[0] for q in a_f], [q[1] for q in a_f]) for f in range(L + 1)])
    ph0 = 2 * pi / L * (1 if loop else 1)
    cl = lambda v, c: float(np.clip(v, -c, c))
    for f in range(0, L + 1, 2):
        d = keys.setdefault(f, {})
        e, ph = float(env[f]) * amp, ph0 * f
        fl = breeze * (1 if loop else math.sin(pi * f / L))
        tx, ty, tz = vt[f] * e
        for i, b in enumerate(crown):
            g = (.25, .5, .8, 1.0, 1.1, 1.0)[i]
            j = max(f - 2 * i, 0) if not loop else (f - 2 * i) % L
            wx, wy, wz = vt[j] * e
            d[b] = (cl((wy * 260 + wz * 90) * g, 16) + fl * 2.2 * math.sin(ph - .7 * i), cl(-(wx * 260) * g, 16) + fl * 2.6 * math.sin(ph + 1 - .7 * i), 0)
        lift = cl(-tz * 330, 24)
        d['brimF'] = (cl(-lift - ty * 60, 26) * .5 + fl * 1.4 * math.sin(ph + .4), 0, 0)
        d['brimB'] = (cl(lift - ty * 160, 26) - fl * 2.4 * math.sin(ph), 0, 0)
        d['brim.L'] = (0, -lift * .9 - fl * 2.0 * math.sin(ph + .8), 0)
        d['brim.R'] = (0, lift * .9 + fl * 2.0 * math.sin(ph + 1.2), 0)
        for i, b in enumerate(pony):
            wx, wy, wz = vt[max(f - 2 * i, 0)] * e
            d[b] = (cl(-wy * 300 + wz * 160, 20) + fl * 3.5 * math.sin(ph - .9 * i), 0, cl(-wx * 340, 24) + fl * 5 * math.sin(ph + .6 - .9 * i))
        for n, s in (('.L', 1), ('.R', -1)):
            d['lock' + n] = (cl(-ty * 300, 20) + fl * 3 * math.sin(2 * ph + s), cl(tx * 300, 20) + fl * 4 * math.sin(2 * ph + .6 * s), 0)
            d['sleeve' + n] = (cl(-ty * 260, 22) + fl * 3 * math.sin(ph + s), cl(tx * 260, 22) + fl * 2.5 * math.sin(ph + .5), 0)
        # The skirt keeps to the ground under the hips.
        d['skirt'] = dict(loc=(hl[f][0], hl[f][1], float(hz[f])), rot=(0, 0, hr[f][2] * .8))
        sx, sy, sz = vh[f] * e
        for i in range(NH):
            a = 2 * pi * i / NH
            out = cl(-sz * 260 + float(-hl[f][2]) * 55 + hz[f] * 30, 16) + fl * 1.8 * math.sin(ph - 2 * a)
            r = A(-cos(a), -sin(a), 0) * out + A(cl(-sy * 240, 16), cl(sx * 240, 16), 0)
            k = d.get(f'hem{i}')
            if isinstance(k, dict) and 'add' in k:
                d[f'hem{i}'] = dict(rot=tuple(r + k['add']), loc=k.get('loc', (0, 0, 0)))
            else:
                d[f'hem{i}'] = tuple(r)
        for i, b in enumerate(rib):
            wx, wy, wz = vb[max(f - 3 * i, 0)] * env[f]
            d[b] = (cl(-wy * 90, 20) + fl * 3 * math.sin(ph - i), cl(wx * 90, 20) + fl * 4 * math.sin(ph + 1 - i), 0)
    return keys


# ---------------------------------------------------------------- effects

FX0, FX1, FX2, FX3 = '#ff5a14', '#ff9a2e', '#ffd766', '#fff6d0'


def fxg(g, c, al=1.0):
    return g.paint(c, alpha=al).use('fx')


def fireball(r, at, bone, tails=6):
    """A clean round flame flying towards -Y: core, two shells and a swirl of tongues behind it."""
    m.add(fxg(ball(r * .62, 18, 9), FX3).move(*at), bone)
    g = fxg(ball(r * .84, 20, 9), FX2, .6)
    m.add(g.move(*at), bone)
    g = fxg(ball(r, 22, 10), '#ff7a1e', .38)
    m.add(g.move(*at), bone)
    for i in range(tails):         # tongues that grow out of the ball from a point and end in a point
        a = 2 * pi * i / tails
        s = lambda b, q, y: A(r * q * cos(b), r * y, r * q * sin(b))
        L = 3.3 if i % 2 else 2.5
        p = [s(a - .15, .82, -.25), s(a + .20, .82, .45), s(a + .7, .62, L * .45), s(a + 1.15, .36, L * .75), s(a + 1.6, .14, L)]
        g = tube(p, [0, r * .28, r * .27, r * .15, 0], 8, 2, cap='none').use('fx')
        t = smoothstep(g.v[:, 1], r * -.2, r * L)
        g.col[:, :3] = mix(FX1, FX0, t)
        g.col[:, 3] = (1 - .12 * t) * smoothstep(g.v[:, 1], r * .05, r * .85)      # the tongue wells up out of the ball
        m.add(g.move(*at), bone)


ORG = A(1.50, -.70, 1.45)       # where the fires leave the page
MEET, HIT = A(0, -4.4, 1.6), A(0, -7.4, 1.5)
balls = []
for i in range(3):
    b = m.bone(f'fx_ball{i}', ORG, ORG + A(0, -.2, 0), 'root')
    fireball(.38, ORG, b, 5)
    balls.append(b)
    for j in range(2):
        e = m.bone(f'fx_ember{i}{j}', ORG, ORG + A(0, -.1, 0), 'root')
        r = (.105, .070)[j]
        m.add(fxg(ball(r, 12, 6), FX2).move(*ORG), e)
        m.add(fxg(ball(r * 1.6, 12, 7), FX0, .45).move(*ORG), e)
m.bone('fx_big', MEET, MEET + A(0, -.3, 0), 'root')
fireball(.74, MEET, 'fx_big', 8)
m.bone('fx_join', MEET, MEET + A(0, 0, .3), 'root')
m.add(ring(1.02, .042, 48, 5).rot(90, 0, 0).move(*MEET).paint(FX3, .9).use('fx'), 'fx_join')
m.add(ring(1.24, .022, 48, 5).rot(90, 0, 0).move(*MEET).paint(FX1, .8).use('fx'), 'fx_join')

# Burst: a white heart, two crowns of flame petals and a ring.
m.bone('fx_heart', HIT, HIT + A(0, 0, .3), 'root')
m.add(fxg(ball(.72, 32, 16), FX3).move(*HIT), 'fx_heart')
m.add(fxg(ball(.95, 32, 16), FX2, .55).move(*HIT), 'fx_heart')
m.bone('fx_petals', HIT, HIT + A(0, 0, .3), 'root')
m.bone('fx_petals2', HIT, HIT + A(0, 0, .3), 'root')
crown_ = [(2 * pi * i / 8, .10, i % 2) for i in range(8)] + [(2 * pi * (i + .5) / 6, .85, 0) for i in range(6)] \
    + [(2 * pi * i / 4, -.8, 1) for i in range(4)]
for i, (a, el, i_) in enumerate(crown_):
    d = A(cos(el) * cos(a), cos(el) * sin(a), sin(el))
    s = unit(np.cross(d, A(.2, .3, 1)))
    L = (1.25 if i_ else 1.05) if el < .5 else .85
    g = tube([d * .25, d * .55 + s * .05, d * .9 + s * .16, d * L + s * .36], [.14, .21, .12, 0], 8, 3, cap='flat').use('fx')
    t = smoothstep(np.linalg.norm(g.v, axis=1), .35, L)
    g.col[:, :3] = mix(FX2, FX0, t)
    g.col[:, 3] = 1 - .1 * t
    m.add(g.move(*HIT), 'fx_petals' if i_ else 'fx_petals2')
m.bone('fx_shock', HIT, HIT + A(0, 0, .3), 'root')
m.add(ring(1.25, .045, 48, 5).scale(1, 1, .6).move(*HIT).paint(FX2, .85).use('fx'), 'fx_shock')
m.add(ring(1.42, .020, 48, 5).move(*HIT).paint(FX0, .7).use('fx'), 'fx_shock')
sparks = []
for i in range(8):
    b = m.bone(f'fx_spark{i}', HIT, HIT + A(0, 0, .1), 'root')
    m.add(fxg(ball(.075, 12, 6), FX2).move(*HIT), b)
    m.add(fxg(ball(.115, 12, 7), FX0, .45).move(*HIT), b)
    sparks.append(b)

# Stamp: a low crown of flames and a ring on the floor.
SP = A(-.13, -.36, .02)
m.bone('fx_stamp', SP, SP + A(0, 0, .2), 'root')
m.bone('fx_floor', SP, SP + A(0, 0, .2), 'root')
for i in range(14):
    a = 2 * pi * i / 14
    d, h = A(cos(a), sin(a), 0), .40 if i % 2 else .26
    g = tube([SP + d * .60 - A(0, 0, .02), SP + d * .63 + A(0, 0, .03), SP + d * .70 + A(0, 0, h * .45), SP + d * .74 + A(0, 0, h)], [.02, .062, .062, 0], 8, 2, cap='flat').use('fx')
    g.col[:, :3] = mix(FX2, FX0, smoothstep(g.v[:, 2], .02, h))
    g.col[:, 3] = .9
    m.add(g, 'fx_stamp')
m.add(ring(.62, .026, 48, 5).scale(1, 1, .5).move(*SP).paint(FX2, .9).use('fx'), 'fx_floor')
m.add(ring(.84, .016, 48, 5).scale(1, 1, .5).move(*SP).paint(FX1, .7).use('fx'), 'fx_floor')

# Seals. One rises from the open pages, one burns on the closed cover.


def seal(R, at, bone, back=False, petals=12, c0=FX3, c1=FX2, c2=FX1):
    """A clean circular seal in the XZ plane: rings, a crown of flames, three fires in the middle."""
    put = lambda g: (g.rot(0, 0, 180) if back else g).move(*at)
    sl = lambda q, w, c, al: m.add(put(ring(R * q, 0, 60, section=[(-w, -.006), (w, -.006), (w, .006), (-w, .006)]).rot(90, 0, 0)).paint(c, al).use('fx'), bone)
    sl(1.0, .020, c0, .95)
    sl(.70, .014, c1, .95)
    sl(.36, .012, c1, .95)
    for i in range(petals):
        g = flat(flame(R * .20, R * (.24 if i % 2 else .19), 0), .008, .004, 2).move(0, 0, R * .735).rot(0, 360 * i / petals, 0)
        m.add(put(g).paint(c2 if i % 2 else c1, .95).use('fx'), bone)
    for i in range(3):
        g = flat(flame(R * .24, R * .30, .6, 10), .008, .004, 3).move(0, 0, R * .385).rot(0, 120 * i, 0)
        m.add(put(g).paint(c0, .95).use('fx'), bone)


PS = BC + A(0, -.42, 0)
m.bone('fx_pageseal', PS, PS + A(0, 0, .2), 'book')
seal(.62, PS, 'fx_pageseal', c0=FX0, c1='#ff7a1e', c2='#d92f10')
m.bone('fx_pageglow', BC + A(0, -.1, 0), BC + A(0, -.1, .2), 'book')
m.add(ring(.40, .02, 48, 5).rot(90, 0, 0).move(*(BC + A(0, -.2, 0))).paint(FX1, .9).use('fx'), 'fx_pageglow')
CS = BC + A(-(BT + BW / 2), .075, 0)
m.bone('fx_seal', CS, CS + A(0, 0, .2), 'bookB')
seal(.43, CS, 'fx_seal', True)
CO = CS + A(0, .07, 0)
m.bone('fx_halo', CO, CO + A(0, 0, .2), 'bookB')
R = .86
for q, w, c, al in ((1.0, .020, FX2, .95), (.90, .010, FX1, .85)):
    m.add(ring(R * q, 0, 72, section=[(-w, -.008), (w, -.008), (w, .008), (-w, .008)]).rot(90, 0, 0).move(*CO).paint(c, al).use('fx'), 'fx_halo')
for i in range(16):
    g = flat(flame(.12, .19 if i % 2 else .13, 0), .012, .006, 2).move(0, 0, R * 1.04).rot(0, 360 * i / 16, 0).rot(0, 0, 180).move(*CO)
    m.add(g.grad(FX2, FX1, 'x').use('fx'), 'fx_halo')

# The book, drawn in: everything modelled around BC.
for n, (h, t, q) in list(m.bones.items()):
    if h[0] > 2.5:
        m.bones[n] = (BC + (h - BC) * KB, BC + (t - BC) * KB, q)
for g in m.parts:
    if g.v[:, 0].mean() > 2.5:
        g.v = BC + (g.v - BC) * KB

# ---------------------------------------------------------------- idle

blink = lambda k: {'eye.L': dict(scale=(1, k, 1)), 'eye.R': dict(scale=(1, k, 1))}
IDLE = 80
keys = {
    0: {**blink(1)},
    20: {**book(HOME + A(.01, 0, .035), (-41, 7, -9)), 'hips': dict(loc=(.012, 0, -.012), rot=(0, 1.5, 0)), 'chest': (1.5, 1, 1)},
    40: {'head': (1.5, -7, 5), 'arm2.R': (0, 8, 6), 'arm1.R': (0, 5, 0), 'arm1.L': (0, 3, -4), 'arm2.L': (0, -5, 0),
         'hips': dict(loc=(0, 0, -.022)), 'chest': (2, 0, 3), **book(HOME + A(0, 0, .075), (-43, 5, -11)), 'hand.R': (0, 10, 0)},
    46: blink(1), 49: blink(.08), 52: blink(1),
    60: {**book(HOME + A(-.01, 0, .035), (-41, 5, -10)), 'hips': dict(loc=(-.012, 0, -.010), rot=(0, -1.5, 0)), 'chest': (1, -1, 1)},
}
# The top page breathes.
for f, z in ((20, -4), (40, -9), (60, -4)):
    keys[f].update({'page3': (0, 0, z), 'page3b': (0, 0, -z * .8), 'page2': (0, 0, z * .6)})
m.clip('idle', IDLE, drag(IDLE, keys, loop=True), loop=True)
IDLE0 = dict(keys[0])                                    # where every bone stands when the idle begins

# ---------------------------------------------------------------- attack: shut, stamp, open, three fires, one fire

hems = lambda front, lift: {f'hem{i}': {'add': A(-1, 0, 0) * front * max(cos(2 * pi * i / NH + .28), 0) ** 3, 'loc': (0, -.02 * lift, lift * max(cos(2 * pi * i / NH + .28), 0) ** 3)}
                            for i in range(NH)}
ATT, STAMP, OPEN, JOIN, BANG = 70, 16, 19, 34, 40
glare = {'eye.L': dict(scale=(1.08, .88, 1)), 'eye.R': dict(scale=(1.08, .88, 1)),
         'brow.L': dict(loc=(0, 0, -.006), rot=(0, 4, 0)), 'brow.R': dict(loc=(0, 0, -.006), rot=(0, -4, 0))}
over = lambda *z: tuple((v, -16) for v in z)       # pages that have turned to the other side lie bent over it
keys = {
    0: {**hems(0, 0), **blink(1), 'foot.R': dict(loc=(0, 0, 0))},
    6: {**book((1.34, .0, .98), (-22, 2, 20), .12), 'hips': dict(loc=(.02, .03, -.07), rot=(4, 0, -8)), 'chest': (8, 0, -10), 'head': (2, 4, -4),
        **arms((-30, 20, 30, 20), (-40, 20, 40, 20)), 'foot.R': dict(loc=(0, 0, 0)), **hems(0, 0)},
    11: {**book((1.38, .08, 1.22), (-10, 0, 32), 0), 'hips': dict(loc=(.055, .07, .035), rot=(-9, 6, -16)), 'chest': (-12, 5, -14), 'head': (-2, -6, 14),
         **arms((34, 10, 42, 6), (40, 14, 48, 10)), 'foot.R': dict(loc=(-.01, -.07, .17), rot=(-26, 0, 0)), **hems(38, .17),
         'brow.L': dict(loc=(0, 0, .002)), 'brow.R': dict(loc=(0, 0, .002))},
    13: {'foot.R': dict(loc=(-.01, -.08, .18), rot=(-24, 0, 0)), **hems(38, .18), **book((1.37, .09, 1.25), (-8, 0, 33), 0)},
    STAMP: {'foot.R': dict(loc=(-.01, -.05, 0)), **hems(4, 0), 'hips': dict(loc=(-.03, -.09, -.12), rot=(12, -5, 10)), 'chest': (16, -3, 16), 'head': (-20, 4, -12),
            **arms((-20, 24, 0, 10), (8, -34, 6, 0)), **book((1.40, -.08, 1.02), (-26, 2, 12), .05), **glare},
    OPEN: {**book((1.52, -.16, 1.14), (-42, 3, -8), 1.10, (-60, -70, -60)), **hems(0, 0)},
    22: {**book((1.52, -.10, 1.13), (-46, 3, -9), 1.04, over(-118, -95, -60)), 'hips': dict(loc=(-.02, -.11, -.05), rot=(6, -3, 6)), 'chest': (6, -2, 8), 'head': (-14, 4, -8),
         **arms((14, 20, 14, 4), (22, -14, 4, 0))},
    26: {**arms(None, (20, 34, 2, 0)), **book((1.54, -.08, 1.12), (-44, 3, -9), 1.0, over(-134, -122, -98))},
    30: {**book((1.54, -.09, 1.13), (-44, 3, -9), 1.0, over(-134, -124, -112)), 'hips': dict(loc=(-.02, -.12, -.05), rot=(5, -3, 7)), 'chest': (5, -2, 10), 'head': (-12, 4, -10),
         **arms((16, 26, 16, 6), (14, 80, 2, 2))},
    JOIN: {'hips': dict(loc=(-.02, -.05, -.10), rot=(-3, -2, -4)), 'chest': (-5, 0, -6), 'head': (-6, 0, 2), **arms((10, 0, 14, 0), (26, -30, 12, 0))},
    BANG - 2: {'hips': dict(loc=(-.02, -.16, -.06), rot=(9, -3, 12)), 'chest': (10, -2, 16), 'head': (-20, 4, -16), **arms((22, 6, 8, 0), (18, 82, 0, 4)),
               **book((1.54, -.09, 1.13), (-45, 3, -9), 1.0, over(-134, -124, -112))},
    BANG + 6: {'hips': dict(loc=(-.02, -.14, -.05), rot=(8, -3, 11)), 'chest': (9, -2, 15), 'head': (-20, 4, -16), **arms((20, 8, 10, 0), (16, 80, 2, 4)),
               **book((1.54, -.08, 1.12), (-44, 3, -9), 1.0, over(-132, -118, -90)), **glare, 'foot.R': dict(loc=(-.01, -.05, 0))},
    BANG + 12: {**book((1.52, -.04, 1.08), (-42, 5, -10), 1.0, over(-95, -65, -34)), 'foot.R': dict(loc=(-.005, -.025, .05), rot=(-6, 0, 0)), **blink(1.1),
                'brow.L': dict(loc=(0, 0, .002)), 'brow.R': dict(loc=(0, 0, .002))},
    BANG + 17: {**book((1.47, -.01, 1.05), (-40, 6, -10), 1.0, (-45, -20, -8)), 'foot.R': dict(loc=(0, 0, 0)),
                'hips': dict(loc=(0, 0, .0), rot=(-2, 0, 0)), 'chest': (-3, 0, 0), 'head': (2, -6, 4), **arms((-6, 14, 32, 16), (-24, 30, 84, 26))},
}


def aim_v(v):
    """Rotation that turns the flight direction -Y to v."""
    e = Vector((0, -1, 0)).rotation_difference(Vector(v)).to_euler('XYZ')
    return tuple(math.degrees(q) for q in e)


T0 = 20


def fly(i, f):
    """Path of fire i: out of the page, round the common axis one and a quarter turns, into the meeting point."""
    t = np.clip((f - T0) / (JOIN - T0), 0, 1)
    u = t ** 1.25
    c = ORG * (1 - u) + MEET * u + A(0, 0, .22) * sin(pi * t)
    ax_ = unit(MEET - ORG)
    e1 = unit(np.cross(ax_, up_))
    e2 = np.cross(e1, ax_)
    R_ = .95 * sin(pi * min(t * 1.02, 1)) ** .8
    p = 2 * pi * (i / 3 + 1.2 * t) + pi / 2
    return c + R_ * (cos(p) * e1 + sin(p) * e2)


for i, b in enumerate(balls):
    for f in range(T0, JOIN + 1):
        v = fly(i, min(f + .5, JOIN)) - fly(i, max(f - .5, T0))
        s = float(np.interp(f, [T0, T0 + 2, T0 + 6, JOIN - 1, JOIN], [HIDDEN, .5, 1, 1, HIDDEN]))
        keys.setdefault(f, {})[b] = dict(loc=tuple(fly(i, f) - ORG), rot=aim_v(v), scale=s)
    for j in range(2):
        lag = (4.2, 6.2)[j]
        for f in range(T0 + 3, JOIN + 5):
            s = float(np.interp(f, [T0 + 3, T0 + 8, JOIN + 1, JOIN + 4], [HIDDEN, 1, 1, HIDDEN]))
            keys.setdefault(f, {})[f'fx_ember{i}{j}'] = dict(loc=tuple(fly(i, max(f - lag, T0)) - ORG), scale=s)
for f, y, s in ((JOIN - 2, 0, HIDDEN), (JOIN, 0, 1.1), (JOIN + 1, -.12, .95), (JOIN + 2, -.55, 1), (JOIN + 4, -1.8, 1), (BANG, -3.0, 1), (BANG + 1, -3.0, HIDDEN)):
    keys.setdefault(f, {})['fx_big'] = dict(loc=(0, y, y * .02), scale=s)
for i, b in enumerate(sparks):
    a = 2 * pi * i / 8 + .3
    d = A(cos(a), sin(a) * .9, .55 + .35 * (i % 3))
    for f, k in ((BANG, .1), (BANG + 4, .95), (BANG + 9, 1.35), (BANG + 15, 1.6)):
        keys.setdefault(f, {})[b] = dict(loc=tuple(d * k * 1.5 - A(0, 0, .0035) * (f - BANG) ** 2),
                                         scale={0: HIDDEN, 4: 1.7, 9: 1.3, 15: HIDDEN}[f - BANG])
keys.setdefault(BANG, {})['fx_petals'] = dict(rot=(0, 0, 0), scale=.55)
keys.setdefault(BANG - 1, {})['fx_petals'] = dict(scale=HIDDEN)
keys.setdefault(BANG + 3, {})['fx_petals'] = dict(rot=(0, 0, 25), scale=1.5)
keys.setdefault(BANG + 7, {})['fx_petals'] = dict(rot=(0, 0, 45), scale=1.6)
keys.setdefault(BANG + 12, {})['fx_petals'] = dict(rot=(0, 0, 60), scale=HIDDEN)
m.clip('attack', ATT, drag(ATT, keys), fx=[
    dict(bone='fx_stamp', start=STAMP - 1, peak=STAMP + 3, hold=STAMP + 5, end=STAMP + 11),
    dict(bone='fx_floor', start=STAMP - 1, peak=STAMP + 6, hold=STAMP + 7, end=STAMP + 13, scale=1.35),
    dict(bone='fx_pageseal', start=OPEN - 1, peak=OPEN + 3, hold=JOIN + 2, end=JOIN + 9),
    dict(bone='fx_pageglow', start=OPEN - 1, peak=OPEN + 5, hold=OPEN + 5, end=OPEN + 9, scale=1.9),
    dict(bone='fx_join', start=JOIN - 3, peak=JOIN + 2, hold=JOIN + 2, end=JOIN + 6, scale=1.25),
    dict(bone='fx_heart', start=BANG - 1, peak=BANG + 2, hold=BANG + 3, end=BANG + 9),
    dict(bone='fx_petals2', start=BANG - 1, peak=BANG + 4, hold=BANG + 6, end=BANG + 13, scale=1.55),
    dict(bone='fx_shock', start=BANG - 1, peak=BANG + 6, hold=BANG + 7, end=BANG + 13, scale=1.65),
], hit=BANG)

# ---------------------------------------------------------------- summon: head bowed over the shut book; it rises, she throws it open, the page burns

SUM, WAKE = 60, 22
wait_ = {**book((1.30, -.10, .74), (-14, 2, 24), 0), 'hips': dict(loc=(0, .02, -.10), rot=(7, 0, -6)), 'chest': (13, 0, -8), 'head': (20, 2, -8), **arms((-34, 26, 26, 24), (-44, 26, 40, 26)), **blink(.5)}
keys = {
    0: {**hems(0, 0), **wait_}, 9: {**wait_, **hems(0, 0)},
    16: {**book((1.38, -.02, 1.22), (-20, 2, 14), .04), 'hips': dict(loc=(0, .04, -.12), rot=(3, 0, -10)), 'chest': (2, 0, -12), 'head': (6, 0, -6), **arms((-10, 34, 30, 20), (-6, 30, 50, 24)), **glare},
    WAKE: {**book((1.52, -.12, 1.24), (-44, 3, -9), 1.10, (-50, -60, -50)), 'hips': dict(loc=(-.01, -.06, .035), rot=(-6, 0, 6)), 'chest': (-12, 0, 8), 'head': (-8, 2, -2),
           **arms((44, 0, 30, 0), (46, -6, 26, 0)), **glare},
    30: {**book((1.52, -.10, 1.20), (-46, 3, -9), 1.04, over(-112, -80, -50))},
    38: {**book((1.52, -.10, 1.18), (-45, 3, -9), 1.0, over(-100, -70, -40)), 'hips': dict(loc=(-.01, -.05, .03), rot=(-5, 0, 6)), 'chest': (-11, 0, 9), 'head': (-9, 3, -3), **arms((40, 4, 30, 0), (44, -2, 28, 0)), **glare},
    48: {**book((1.48, -.02, 1.07), (-40, 6, -10), 1.0, (-40, -18, -6)), 'hips': dict(loc=(0, .01, -.03), rot=(2, 0, 0)), 'chest': (3, 0, 0), 'head': (2, 0, 0), **blink(.9)},
    SUM: {**blink(1), 'brow.L': dict(loc=(0, 0, 0)), 'brow.R': dict(loc=(0, 0, 0))},
}
drag(SUM, keys)
for f in range(SUM - 14, SUM + 1, 2):                    # land exactly in the first pose of the idle
    k = float(smoothstep(f, SUM - 14, SUM))
    for b, v in IDLE0.items():
        if isinstance(v, dict) and 'scale' in v:
            continue
        now, end = ({'rot': q} if not isinstance(q, dict) else q for q in (keys[f].get(b, (0, 0, 0)), v))
        if b in keys[f]:
            keys[f][b] = {**{n: x for n, x in now.items() if n != 'add'}, **{n: tuple(np.asarray(now.get(n, (0, 0, 0)), float) * (1 - k) + np.asarray(end.get(n, (0, 0, 0)), float) * k) for n in ('rot', 'loc')}}
m.clip('summon', SUM, keys, fx=[
    dict(bone='fx_stamp', start=WAKE - 3, peak=WAKE + 2, hold=WAKE + 5, end=WAKE + 12),
    dict(bone='fx_floor', start=WAKE - 3, peak=WAKE + 5, hold=WAKE + 7, end=WAKE + 14, scale=1.35),
    dict(bone='fx_pageseal', start=WAKE - 2, peak=WAKE + 5, hold=SUM - 18, end=SUM - 10),
    dict(bone='fx_pageglow', start=WAKE - 2, peak=WAKE + 5, hold=WAKE + 6, end=WAKE + 11, scale=1.9),
])

# ---------------------------------------------------------------- defend: the book slams shut in front of her

G0, G1, DEF = 12, 42, 60
SHUT = (-34, 0, 90)
SP_ = lambda dz=0, dy=0: tuple(A(-.40, -.60, .80) + A(0, dy, dz))
squeeze = {'eye.L': dict(scale=(1.08, .6, 1)), 'eye.R': dict(scale=(1.08, .6, 1))}


def shield(pos, lean, k=0.0):
    """The shut book, cover to the front, leaning back over her."""
    R_ = Matrix.Rotation(math.radians(lean), 3, 'X') @ Matrix.Rotation(math.radians(90), 3, 'Z')
    e = R_.to_euler('XYZ')
    # the bone sits on the spine: shift so that `pos` is the middle of the cover
    mid = np.array(R_) @ A(0, -(BW / 2) * KB, 0)
    return book(np.asarray(pos, float) - mid, [math.degrees(v) for v in e], k)


duck = {'hips': dict(loc=(0, .22, -.20), rot=(5, 0, 0)), 'chest': (9, 0, 4), 'head': (2, 0, 10), **arms((-8, 66, 10, 30), (0, 62, 12, 34))}
keys = {
    4: {**book((1.35, -.42, 1.10), (-30, 3, 22), .45), 'hips': dict(loc=(0, .03, .02), rot=(-4, 0, 6)), 'chest': (-5, 0, 6), 'head': (-4, 0, 6), **blink(1.15),
        **arms((10, 40, 20, 20), (0, 40, 30, 20))},
    9: {**shield((.12, -.98, .92), -12), **duck, **squeeze},
    G0: {**shield((0, -.84, .76), -28), **duck, 'hips': dict(loc=(0, .24, -.23), rot=(7, 0, 0)), **squeeze},
    17: {**shield((0, -.82, .78), -30), **duck, **squeeze},
    22: {**shield((0, -.72, .76), -32), **duck, 'hips': dict(loc=(0, .31, -.24), rot=(5, 0, 0)), 'chest': (11, 0, 4), **squeeze},   # the blow is felt
    30: {**shield((0, -.82, .78), -29), **duck, **squeeze},
    G1 - 4: {**shield((0, -.82, .79), -29), **duck, 'head': (-6, -14, 14), **blink(1.1)},       # a quick look round the edge
    G1: {**shield((0, -.82, .81), -27), **duck, 'head': (-4, -12, 12), **blink(1.1)},
    49: {**book((1.38, -.46, 1.12), (-34, 4, 20), .5), 'hips': dict(loc=(0, .04, .015), rot=(-3, 0, 0)), 'chest': (-3, 0, 0), 'head': (-2, 4, 0), **blink(1)},
    55: {**book((1.47, -.03, 1.06), (-41, 6, -10), 1)},
}
for f, r in ((8, -40), (G0 + 4, 0), (30, 45), (G1, 75), (G1 + 6, 90)):
    keys.setdefault(f, {})['fx_halo'] = dict(rot=(0, r, 0), scale={8: HIDDEN, G1 + 6: HIDDEN}.get(f, 1))
for f, r, s in ((9, 60, HIDDEN), (G0 + 2, 20, 1.08), (G0 + 5, 10, 1), (22, 0, 1.12), (27, -10, 1), (G1 + 1, -40, 1), (G1 + 5, -50, HIDDEN)):
    keys.setdefault(f, {})['fx_seal'] = dict(rot=(0, r, 0), scale=s)
m.clip('defend', DEF, drag(DEF, keys), guard=(G0, G1))

if __name__ == '__main__':
    m.finish(soft=1, card=dict(clip='attack', frame=23, yaw=-24, pitch=14, zoom=1.0, shift=(.03, -.03)), ao_tint='#3a1a5e',
             ao=0 if '--draft' in sys.argv else .55)

"""Vipera, Gorgon Archer: a bronze-clad gorgon who rises out of her own coils, with a bow made of two serpents.

On top of the kit this script adds:
  Path     the serpent body: one curve with radius, back direction and a row of control bones that carry it
  onto()   lays scales, trim and signs on curved surfaces
  drag()   springs for snakes, cloth strips and coils
The mirror shield rides on her back and swings round her on the bone 'orbit' when she defends.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *
import forge as _kit
from forge import _stitch, _ease

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
sin, cos, pi = np.sin, np.cos, np.pi

JADE0, JADE1, JADE2, MINT = '#0b4a3c', '#1f9068', '#5fd09a', '#b9f5cf'
BR0, BR1, BR2 = '#8a5216', '#d8952c', '#ffdf96'
GOLD0, GOLD1, GOLD2, GOLD3 = '#a86a14', '#dd9f26', '#f6c64e', '#ffeaa6'      # the Myth deck is gold
PUR0, PUR1, PUR2 = '#2d1048', '#5b2488', '#9a55cc'
SKIN0, SKIN1 = '#79bd9a', '#c4ecd0'
INK = '#1c0f26'
GLOW = 'glow:#7dffb4'


class Vipera(Monster):
    def add(s, geo, *a, **kw):
        if geo.mat.startswith('glow'):       # the arena gives glowing parts twice their light: keep the colour below white
            geo = geo.copy()
            geo.col[:, :3] *= .72
        if geo.surf is None:
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


_ao0 = _kit._bake_ao


def _ao_soft(ob, *a, **kw):
    """The kit's broad shade at half strength."""
    me = ob.data
    n = len(me.vertices) * 4
    c0, c1 = np.empty(n, np.float32), np.empty(n, np.float32)
    at = me.color_attributes['Color'].data
    at.foreach_get('color', c0)
    _ao0(ob, *a, **kw)
    at.foreach_get('color', c1)
    at.foreach_set('color', c0 * .45 + c1 * .55)


_kit._bake_ao = _ao_soft

m = Vipera('vipera', 'Vipera, Gorgon Archer', attribute='DARK', type='Reptile', level=5, atk=2200, defense=1700,
           accent='#7dffb4', deck='Myth', role='medium', range='ranged',
           lore='She covered her own eyes in bronze, for she had grown tired of the silence that followed every glance. '
                'The snakes still look, and they have never been known to miss.')

# ---------------------------------------------------------------- helpers


def rings(rows, close=False, sharp=60):
    return _stitch([np.asarray(r, float) for r in rows], close, sharp)


def onto(g, fn):
    """Lay a flat part (XZ plane, front -Y) on a surface: fn(x, z) -> points. Its thickness follows the normal."""
    x, y, z = g.v.T
    e = 1e-3
    p = fn(x, z)
    n = np.cross(fn(x + e, z) - fn(x - e, z), fn(x, z + e) - fn(x, z - e))
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    g.p0 = g.v.copy()
    g.v = p + n * -y[:, None]
    return g


def flat(outline, thick=.012, bulge=.006, n=2, res=1):
    o = np.asarray(outline, float)
    if res > 1:
        o = spline(np.vstack([o, o[:1]]), res)[:-1]
    c, k = o.mean(0), len(o)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    lay = lambda t, y: np.stack([(c + (o - c) * t)[:, 0], np.full(k, y), (c + (o - c) * t)[:, 1]], 1)
    rs = [lay(1, 0), lay(1, -thick * .7), lay(.90, -thick - bulge * .15)]
    rs += [lay(t, -thick - bulge * (1 - t * t)) for t in np.linspace(.90, 0, n + 1)[1:-1]]
    return _stitch(rs + [np.array([[c[0], -thick - bulge, c[1]]])], False, 60)


def circle(r, n=24):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([r * cos(a), r * sin(a)], 1)


cloth = lambda g: g.use('cloth')
bronze = lambda g, axis='z', lo=None, hi=None: g.grad(BR1, BR2, axis, lo, hi).use('metal')
oval = lambda rx, ry, z, n=40, y=0.0, front=0.0: np.stack([rx * sin(np.linspace(0, 2 * pi, n, endpoint=False)),
                                                           y - ry * cos(np.linspace(0, 2 * pi, n, endpoint=False)), np.full(n, z)], 1)

# ---------------------------------------------------------------- the serpent body

_pt = [(-238, 1.13, .40, 0), (-222, 1.10, .26, .045), (-200, 1.02, .115, .075), (-168, .94, .105, .105), (-125, .87, .135, .135), (-78, .81, .165, .165),
       (-30, .77, .185, .185), (20, .745, .198, .198), (70, .725, .205, .205), (120, .68, .215, .212), (163, .60, .27, .215), (203, .53, .37, .212),
       (243, .475, .465, .206), (280, .385, .570, .199), (314, .245, .690, .190)]
_P = [(R * sin(math.radians(a)), -R * cos(math.radians(a)), z) for a, R, z, _ in _pt] + [(.0, -.035, .845), (0, .010, .99), (0, .02, 1.11), (0, .0, 1.20)]
_R = [r for *_, r in _pt] + [.180, .168, .150, .135]


class Path:
    def __init__(s, pts, rad, res=10):
        s.p, s.r = spline(pts, res), np.maximum(spline(np.array(rad)[:, None], res)[:, 0], 0)
        s.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.p, axis=0), axis=1))])
        s.L = s.s[-1]
        t = np.gradient(s.p, axis=0)
        s.t = t / np.linalg.norm(t, axis=1, keepdims=True)
        up = smoothstep(s.p[:, 2], .62, 1.0)[:, None]
        rad_ = s.p * [1, 1, 0]
        rad_ = rad_ / (np.linalg.norm(rad_, axis=1, keepdims=True) + 1e-9)
        d = (A(0, 0, 1) + rad_ * .45) * (1 - up) + A(0, 1, .0) * up
        d -= s.t * (d * s.t).sum(1, keepdims=True)
        s.d = d / np.linalg.norm(d, axis=1, keepdims=True)

    def at(s, q, u):
        return np.stack([np.interp(u, s.s, q[:, k]) for k in range(3)], -1)

    def skin(s, u, a, lift=0.0):
        """Point at length u and angle a from the middle of the back."""
        u, a, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(a, float), np.asarray(lift, float))
        t, d = unit_rows(s.at(s.t, u)), s.at(s.d, u)
        d = unit_rows(d - t * (d * t).sum(-1, keepdims=True))
        w = np.cross(t, d)
        r = (np.interp(u, s.s, s.r) + lift)[..., None]
        return s.at(s.p, u) + r * (cos(a)[..., None] * d + sin(a)[..., None] * w)


unit_rows = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
B = Path(_P, _R)
CTRL = [0, .35, .8, 1.5, 2.3, 3.1, 3.9, 4.65, 5.3, 5.85, 6.35, 6.8]
CTRL = [c * B.L / 7.6 for c in CTRL]
HIPZ = 1.17

m.bone('root', (0, 0, 0), (0, 0, .2))
coil = []
for i, c in enumerate(CTRL):
    h = B.at(B.p, c)
    coil.append(m.bone(f'coil{i}', h, h + B.at(B.t, c) * .15, 'root'))
m.bone('hips', (0, .0, HIPZ), (0, 0, HIPZ + .16), 'root')
m.bone('chest', (0, 0, 1.36), (0, 0, 1.66), 'hips')
m.bone('neck', (0, .01, 1.72), (0, 0, 1.84), 'chest')
m.bone('head', (0, 0, 1.84), (0, 0, 2.06), 'neck')
CAR = CTRL + [B.L * .985]
NAMES = coil + ['hips']


def body_w(g, u):
    """Weights along the serpent: each part blends between the two control bones beside it."""
    u = np.broadcast_to(np.asarray(u, float), (len(g.v),))
    w = {}
    for i, n in enumerate(NAMES):
        x = np.zeros(len(u))
        if i:
            x = np.where((u >= CAR[i - 1]) & (u < CAR[i]), smoothstep(u, CAR[i - 1], CAR[i]), x)
        hi = CAR[i + 1] if i + 1 < len(CAR) else 1e9
        x = np.where((u >= CAR[i]) & (u < hi), 1 - (smoothstep(u, CAR[i], hi) if hi < 1e8 else 0), x)
        if i == 0:
            x = np.where(u < CAR[0], 1, x)
        if x.max() > 0:
            w[n] = x
    g.w = ('map', w, 0)
    return g


us = np.linspace(0, B.L, 90)
ns = 20
an = np.linspace(0, 2 * pi, ns, endpoint=False)
g = rings([B.at(B.p, 0.0)[None]] + [B.skin(u, an, -.004) for u in us[1:]])
ua = np.concatenate([[0], np.repeat(us[1:], ns)])
aa = np.concatenate([[0], np.tile(np.abs((an + pi) % (2 * pi) - pi), len(us) - 1)])
g.col[:, :3] = mix(GOLD0, GOLD1, smoothstep(aa, .6, 1.7))
g.tint('#fbeec4', smoothstep(aa, 1.75, 2.1))
m.add(body_w(g.use('skin'), ua))


def scale_shape(w, l, n=6):
    t = np.linspace(0, 1, n) ** .85
    half = w / 2 * np.interp(t, [0, .25, .55, .8, 1], [.80, 1.0, .92, .58, 0])
    r = np.stack([half, -t * l], 1)
    return np.vstack([r, (r * [-1, 1])[-2::-1]])


# Even rows of scales that shrink towards the tail; the middle row is a keel of jade plates.
u, row = B.L - .30, 0
while u > .55:
    r = float(np.interp(u, B.s, B.r))
    n = 6 - row % 2
    step = math.radians(41)
    w, l = step * r * 1.10, step * r * 1.36
    for j in range(n):
        k = j - (n - 1) / 2
        t = abs(k) / 2.5
        mid = k == 0

        def fn(x, z, u=u, k=k, r=r, l=l, mid=mid):
            return B.skin(u + z, k * step + x / r, .004 + (.026 * r / .2 if mid else 0) + .020 * (r / .2) * np.clip(-z / l, 0, 1.1) ** 2)
        g = onto(flat(scale_shape(w * (1.06 if mid else 1), l * (1.08 if mid else 1)), .010, .010 if not mid else .018, 1), fn)
        q = smoothstep(-g.p0[:, 2] / l, 0, 1)
        if mid:
            g.col[:, :3] = mix(JADE0, JADE2, q)
            g.use('skin')
        else:
            g.col[:, :3] = mix(mix(GOLD0, GOLD1, t), mix(GOLD1, GOLD2, .4 + .6 * t), q)
            if abs(k) == 1.5 and row % 6 == 1:
                g.col[:, :3] = mix(GOLD1, GOLD3, q)
            g.use('skin')
        m.add(body_w(g, u + g.p0[:, 2]))
    u -= l * .70
    row += 1
# Belly plates where she stands upright.
u = B.L - .06
while u > B.L * .86:
    r = float(np.interp(u, B.s, B.r))
    l = .085
    x = np.linspace(-1, 1, 11)
    rows = [B.skin(u - l * (q + .10 * (1 - x ** 2) * q), pi + x * .98, off) for q, off in ((0, .000), (.45, .010), (.90, .016), (1.0, .002))]
    g = Geo(np.vstack(rows), [(i * 11 + j, i * 11 + j + 1, i * 11 + j + 12, i * 11 + j + 11) for i in range(3) for j in range(10)], sharp=60)
    if (g.normals()[:, 1]).mean() > 0:
        g.f = [q[::-1] for q in g.f]
    m.add(body_w(g.grad('#e8cf94', '#fff6da', 'z').use('skin'), u))
    u -= l * .86
# Three bronze rings and a pointed tip on the tail.
for c, k in ((.62, 1.0), (.44, 1.0), (.29, 1.0)):
    p = [B.skin(c + dz, an, o) for dz, o in ((-.030, .001), (-.024, .012), (0, .017), (.024, .012), (.030, .001))]
    m.add(body_w(rings(p).paint(BR2).use('metal'), c))
q0, q1 = B.at(B.p, .16), B.at(B.p, 0.0)
m.add(body_w(tube([q0, (q0 + q1) / 2, q1 + unit(q1 - q0) * .05], [.040, .032, 0], 14, 5, cap='flat').paint(BR2).use('metal'), .08))

# ---------------------------------------------------------------- torso: a bronze breastplate over purple cloth

T_ = [(1.13, .146, .134, .0), (1.19, .138, .120, .0), (1.26, .134, .110, -.003), (1.33, .148, .117, -.008), (1.41, .172, .134, -.014), (1.49, .192, .148, -.018),
      (1.56, .198, .146, -.012), (1.63, .184, .126, -.002), (1.69, .140, .098, .006), (1.735, .088, .074, .008)]
_t = spline(np.array(T_), 5)


def torso(a, z, off=0.0):
    a, z, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(off, float))
    rx, ry, y = (np.interp(z, _t[:, 0], _t[:, k]) for k in (1, 2, 3))
    front = np.maximum(cos(a), 0)
    ry = ry * (1 + .14 * front ** 3 * np.exp(-((z - 1.51) / .085) ** 2))
    return np.stack([(rx + off) * sin(a), y - (ry + off) * cos(a), z], -1)


def torso_w(g):
    k = smoothstep(g.v[:, 2], 1.26, 1.42)
    g.w = ('map', {'chest': k, 'hips': 1 - k}, 0)
    return g


ang = np.linspace(0, 2 * pi, 60, endpoint=False)
g = rings([torso(ang, z) for z in np.linspace(1.13, 1.735, 24)])
m.add(torso_w(cloth(g.grad(PUR0, PUR1, 'z'))))
# Breastplate: one smooth shell with a low neckline and a pointed waist.
top = lambda a: 1.665 - .060 * np.maximum(cos(a), 0) ** 3 - .020 * np.maximum(-cos(a), 0)
bot = lambda a: 1.285 - .070 * np.maximum(cos(a), 0) ** 6
s_ = np.linspace(0, 1, 15)
rows = [torso(ang, bot(ang), .002)] + [torso(ang, bot(ang) * (1 - t) + top(ang) * t, .018) for t in s_] + [torso(ang, top(ang), .002)]
g = rings(rows)
g.grad(BR0, BR1, 'z', 1.15, 1.45).tint(BR2, lambda v, n: smoothstep(v[:, 2], 1.45, 1.66) * .75)
m.add(torso_w(g.use('metal')))


def trim(fz, r, off, col=BR2, a0=0.0, a1=2 * pi, n=64):
    a = np.linspace(a0, a1, n + 1)
    p = torso(a, fz(a), off)
    if a1 - a0 > 6.28:
        q = [np.array(p[:-1]) + r * (cos(s) * unit_rows(p[:-1] * [1, 1, 0]) + sin(s) * A(0, 0, 1)) for s in np.linspace(0, 2 * pi, 8, endpoint=False)]
        g = rings(q + [q[0]])
    else:
        g = tube(p, r, 8, 1)
    return torso_w(g.paint(col).use('metal'))


m.add(trim(top, .0135, .020))
m.add(trim(bot, .0135, .020))
m.add(trim(lambda a: bot(a) + .055, .0075, .021, JADE2))
# Inlaid lines that follow the form: two serpent curves meet at a gem under the throat.
for q in (1, -1):
    t = np.linspace(0, 1, 16)
    a, z = q * (.10 + .95 * t ** .8), 1.555 - .17 * sin(pi * t * .9) + .03 * t
    m.add(torso_w(tube(torso(a, z, .021), [.011 * (1 - .6 * k) for k in t], 8, 1).paint(BR2).use('metal')))
c = torso(0, 1.545, .024)
m.add(ball((.043, .020, .052), 24, 12).move(*c).paint(BR2).use('metal'), 'chest')
m.add(ball((.029, .020, .037), 20, 12).move(c[0], c[1] - .012, c[2]).grad(JADE1, MINT, 'z').use(GLOW), 'chest')
# Gorget: three rising rings.
for i, (z, r) in enumerate(((1.705, .118), (1.738, .098), (1.770, .084))):
    m.add(ring(r, .0165 - .0015 * i, 36, 6).scale(1.06, .92, .8).move(0, .006, z).paint((BR1, BR2, BR1)[i]).use('metal'), 'neck' if i else 'chest')
m.add(tube([(0, .010, 1.69), (0, .004, 1.79), (0, -.004, 1.88)], [(.066, .060), (.056, .054), (.060, .060)], 20, 5).grad(SKIN0, SKIN1, 'z').use('skin'), bones=['chest', 'neck', 'head'], power=5)

# Belt, and two rows of cloth strips with bronze points.
bz = 1.185
p = [torso(ang, bz + dz, o) for dz, o in ((-.034, .006), (-.028, .026), (0, .032), (.028, .026), (.034, .006))]
m.add(rings(p).grad(BR1, BR2, 'z').use('metal'), 'hips')
m.add(ball((.050, .022, .050), 28, 12).move(*torso(0, bz, .032)).paint(BR2).use('metal'), 'hips')
m.add(ball((.032, .020, .032), 20, 10).move(*(torso(0, bz, .032) - A(0, .014, 0))).grad(JADE1, MINT, 'z').use(GLOW), 'hips')
NS = 8
hr = lambda z: np.interp(z, [.78, .92, 1.05, 1.16], [.330, .278, .215, .158])
hip = lambda a, z, off=0.0: np.stack([(hr(z) + off) * sin(a), .02 * (1 - smoothstep(z, .9, 1.15)) - (hr(z) + off) * cos(a) * .94, z * np.ones_like(a)], -1)
for i in range(NS):
    a = 2 * pi * i / NS
    m.bone(f'strip{i}', hip(np.array(a), 1.12), hip(np.array(a), .86), 'hips')


def strip_w(g):
    a = np.arctan2(g.v[:, 0], -g.v[:, 1]) % (2 * pi)
    k = smoothstep(g.v[:, 2], 1.13, .98)
    q = a / (2 * pi) * NS
    j, t = np.floor(q).astype(int) % NS, smoothstep(q - np.floor(q))
    w = {'hips': 1 - k}
    for i in range(NS):
        w[f'strip{i}'] = k * ((j == i) * (1 - t) + ((j + 1) % NS == i) * t)
    g.w = ('map', {n: v for n, v in w.items() if v.max() > 0}, 0)
    return g


for lay, (n, z1, off, c0, c1) in enumerate(((14, .80, .000, PUR0, PUR1), (14, .905, .022, PUR1, PUR2))):
    for i in range(n):
        a = 2 * pi * (i + .5 * lay) / n
        w0, w1 = .070, .115
        o = [(-w0 / 2, 0), (w0 / 2, 0), (w1 / 2, -(1.165 - z1) * .86), (0, -(1.165 - z1)), (-w1 / 2, -(1.165 - z1) * .86)]
        o = np.vstack([np.linspace(o[1], o[2], 6), [o[3]], np.linspace(o[4], o[0], 6)])
        fn = lambda x, z, a=a, off=off: hip(a + x / hr(1.165 + z), 1.165 + z, off)
        g = onto(flat(o, .010, .010, 1), fn)
        g.col[:, :3] = mix(c0, c1, smoothstep(-g.p0[:, 2], 0, 1.165 - z1))
        m.add(strip_w(cloth(g)))
        h = 1.165 - z1
        o = [(-w1 * .47, -h * .72), (w1 * .47, -h * .72), (w1 * .50, -h * .87), (0, -h * 1.03), (-w1 * .50, -h * .87)]
        m.add(strip_w(onto(flat(o, .018, .008, 1), fn).paint(BR2 if lay else BR1).use('metal')))
        if lay:
            m.add(strip_w(onto(flat(circle(.014, 10), .024, .008, 1).move(0, 0, -h * .36), fn).paint(BR2).use('metal')))

# ---------------------------------------------------------------- arms and shoulder guards

SH, EL, WR = A(.225, .0, 1.635), A(.475, .015, 1.635), A(.715, 0, 1.635)
for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    m.bone('pad' + n, A(.13, 0, 1.68) * q, A(.33, 0, 1.70) * q, 'chest')
    m.bone('arm1' + n, SH * q, EL * q, 'chest')
    m.bone('arm2' + n, EL * q, WR * q, 'arm1' + n)
    m.bone('hand' + n, WR * q, (WR + A(.12, 0, 0)) * q, 'arm2' + n)
    p = [A(.130, 0, 1.622), A(.225, 0, 1.635), A(.32, .004, 1.637), A(.475, .015, 1.635), A(.57, .010, 1.636), A(.715, 0, 1.635)]
    g = tube([k * q for k in p], [.072, .073, .062, .049, .052, .036], 20, 6).grad(SKIN0, SKIN1, 'z', 1.57, 1.69).use('skin')
    m.add(g, bones=['chest', 'arm1' + n, 'arm2' + n], power=6)

    def cuff(x0, x1, r0, r1, bone, col=(BR1, BR2), k=1):
        """A bronze sleeve along the arm with rolled ends."""
        t = [(x0, r0 - .010), (x0, r0 + .010), (x0 + .016, r0 + .012), (x0 + .026, r0 + .002), ((x0 + x1) / 2, (r0 + r1) / 2 + .004), (x1 - .026, r1 + .002),
             (x1 - .016, r1 + .012), (x1, r1 + .010), (x1, r1 - .010)]
        b = np.linspace(0, 2 * pi, 28, endpoint=False)
        g = rings([np.stack([np.full(28, x), .008 + r * cos(b), 1.635 + r * sin(b)], 1) * q for x, r in t])
        return m.add(g.grad(*col, 'z', 1.56, 1.70).use('metal'), bone + n)
    cuff(.335, .405, .066, .062, 'arm1')
    cuff(.525, .690, .062, .046, 'arm2')
    # a serpent line and a gem on the bracer
    t = np.linspace(0, 1, 14)
    sp = [A(.545 + .125 * k, .008 + (.064 - .014 * k) * sin(2.4 * sin(pi * 2 * k) * .35), 1.635 + (.064 - .014 * k) * cos(2.4 * sin(pi * 2 * k) * .35)) * q for k in t]
    m.add(tube(sp, .0075, 7, 1).paint(JADE2).use('metal'), 'arm2' + n)
    # Wide shoulder guard: three overlapping shells, each edge rolled, a serpent's eye on the largest.
    for i, (x, r, tilt, z) in enumerate(((.250, .118, 34, 1.600), (.225, .138, 18, 1.632), (.195, .158, 2, 1.662))):
        prof = [(0, .092), (.30, .088), (.62, .066), (.88, .026), (1.0, -.012), (1.03, -.022), (.98, -.026), (.90, -.004)]
        g = lathe([(r * a, r * b * 5.0) for a, b in prof], 32, 2)
        g.v[:, 1] *= .92
        g.v[:, 0] *= 1.10
        d = np.hypot(g.v[:, 0] / 1.10, g.v[:, 1] / .92) / r
        g.col[:, :3] = mix(BR1, BR0, smoothstep(d, .2, .85))
        g.tint(BR2, smoothstep(d, .90, .98))
        if i == 2:
            g.tint(JADE1, smoothstep(d, .70, .64) * smoothstep(d, .36, .42))
        g = g.rot(0, tilt, 0).move(x, 0, z)
        m.add(g.use('metal') if q[0] > 0 else g.use('metal').mirrored(), 'pad' + n)
    for g, c in ((ball((.046, .046, .020), 24, 10), BR2), (ball((.030, .030, .024), 20, 10), None)):
        g = g.rot(0, 2, 0).move(.198, 0, 1.738)
        g = g.paint(BR2).use('metal') if c else g.grad(JADE1, MINT, 'z').use(GLOW)
        m.add(g if q[0] > 0 else g.mirrored(), 'pad' + n)
    # Hand: the left one closes round the grip, the right one has two fingers hooked for the string.
    W0 = WR
    parts = [tube([W0 + A(-.05, 0, 0), W0 + A(.01, 0, 0)], [.036, .033], 14, 3), ball((.052, .044, .030), 18, 12).move(*(W0 + A(.050, 0, 0)))]
    for j, y in enumerate((-.034, -.012, .011, .033)):
        hook = .55 if (n == '.R' and j == 3) else 1.0
        parts.append(tube([W0 + A(.075, y, .004), W0 + A(.122, y, .006), W0 + A(.130, y, -.028), W0 + A(.092, y, -.044 * hook)], [.0150, .0145, .0135, .0115], 10, 4))
    parts.append(tube([W0 + A(.030, -.030, -.010), W0 + A(.062, -.058, -.026), W0 + A(.098, -.050, -.044)], [.0165, .0150, .0125], 10, 4))
    hnd = fuse([p if q[0] > 0 else p.mirrored() for p in parts], voxel=.0062, smooth=6, tris=1400).grad(SKIN1, SKIN0, 'x', q[0] * .72, q[0] * .86).use('skin')
    m.add(hnd, bones=['arm2' + n, 'hand' + n], power=8)

# ---------------------------------------------------------------- head: bronze half-mask over a calm face

HC, HR = A(0, -.012, 1.965), A(.104, .118, .134)


def skull(az, el, lift=0.0):
    """The face: an egg that narrows to the chin."""
    az, el, lift = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float), np.asarray(lift, float))
    low = np.clip(-sin(el), 0, 1)
    rx, ry = (HR[0] * (1 - .30 * low ** 1.5) + lift), (HR[1] * (1 - .06 * low) + lift)
    return HC + np.stack([rx * sin(az) * cos(el), -ry * cos(az) * cos(el), (HR[2] + lift) * sin(el)], -1)


el = np.radians(np.linspace(-90, 90, 26))
az = np.linspace(0, 2 * pi, 44, endpoint=False)
g = rings([skull(az, e) if abs(e) < 1.57 else skull(0.0, e)[None] for e in el], False, 180)
m.add(g.grad(SKIN0, SKIN1, 'z', 1.84, 1.95).use('skin'), 'head')
fc = lambda lift, dz=0.0, dx=0.0: (lambda x, z: skull((x + dx) / .105, (z + dz) / .134, lift))
# lips, chin line, cheeks
m.add(onto(flat([(-.030, .003), (-.012, .013), (0, .009), (.012, .013), (.030, .003), (.013, -.004), (0, -.002), (-.013, -.004)], .004, .006, 2, 3), fc(.001, -.088)).paint(PUR2).use('skin'), 'head')
m.add(onto(flat([(-.026, 0), (0, .001), (.026, 0), (.012, -.014), (-.012, -.014)], .004, .007, 2, 3), fc(.001, -.093)).paint('#b777dd').use('skin'), 'head')
# Mask: from the crown to the cheeks, with a nose guard that ends in a point.
a = np.linspace(-1.95, 1.95, 57)
low = lambda a: -.06 - .34 * np.exp(-(a / .20) ** 2) - .20 * np.exp(-((np.abs(a) - 1.02) / .30) ** 2) + .30 * smoothstep(np.abs(a), 1.35, 1.95)
rows = []
for t, off in [(0, .002), (0, .016)] + [(k, .017 + .006 * math.sin(math.pi * k)) for k in np.linspace(.06, 1, 14)]:
    rows.append(skull(a, low(a) * (1 - t) + 1.15 * t, off))
g = Geo(np.vstack(rows), [(i * 57 + j, i * 57 + j + 1, i * 57 + j + 58, i * 57 + j + 57) for i in range(len(rows) - 1) for j in range(56)], sharp=60)
g.grad(BR0, BR2, 'z', 1.90, 2.09)
m.add(g.use('metal'), 'head')
m.add(tube(skull(a, low(a), .013), .0085, 8, 1).paint(BR2).use('metal'), 'head')
# Visor: a dark slit with two burning eyes in it.
b = np.linspace(-1.12, 1.12, 33)
hi, lo = .245 + .12 * (np.abs(b) / 1.12) ** 1.6, .085 + .16 * (np.abs(b) / 1.12) ** 1.6
rows = [skull(b, lo * (1 - t) + hi * t, .0225 + .003 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 5)]
g = Geo(np.vstack(rows), [(i * 33 + j, i * 33 + j + 1, i * 33 + j + 34, i * 33 + j + 33) for i in range(4) for j in range(32)], sharp=60)
m.add(g.paint(INK).use('skin'), 'head')
for e_ in (lo, hi):
    m.add(tube(skull(b, e_, .021), .0060, 8, 1).paint(BR2).use('metal'), 'head')
for q in (1, -1):
    o = np.array([(-.036, -.006), (-.010, .009), (.026, .013), (.040, .022), (.030, .000), (.004, -.010)]) * [q, 1]
    m.add(onto(flat(o, .004, .006, 2, 3), fc(.0255, .026, q * .050)).paint('#8dffbe').use(GLOW), 'head')
# Brow crest: a slim serpent ridge from the nose to the crown, and a diadem with five points.
t = np.linspace(-.30, 1.25, 16)
m.add(tube(skull(0 * t, t, .022), [.006 + .012 * sin(pi * k) ** .7 for k in np.linspace(0, 1, 16)], 10, 1).paint(BR2).use('metal'), 'head')
b = np.linspace(-1.85, 1.85, 30)
m.add(tube(skull(b, .50 + .05 * cos(b), .024), .0115, 8, 1).paint(BR2).use('metal'), 'head')
for i in range(5):
    k = (i - 2) * .42
    h = (.115, .080, .058)[abs(i - 2)]
    fn = lambda x, z, k=k: skull(k + x / .10, .52 + z / .135, .022 + z * .35)
    m.add(onto(flat([(-.022, 0), (.022, 0), (.014, h * .5), (0, h), (-.014, h * .5)], .014, .008, 2), fn).grad(BR1, BR2, 'z').use('metal'), 'head')
    m.add(onto(flat(circle(.0095, 12), .024, .006, 1).move(0, 0, h * .32), fn).paint(JADE2).use(GLOW), 'head')
g = ball((.106, .112, .100), 28, 16).move(0, .012, 1.995).grad(JADE0, JADE1, 'z')
m.add(g.use('skin'), 'head')

# Hair of eight snakes, each with a gold ring and a head that looks forward.
SN = [(74, 58, .4), (-74, 58, .4), (102, 34, .4), (-102, 34, .4), (134, 24, .4), (-134, 24, .4), (164, 38, .4), (-164, 38, .4)]
hair = []
for i, (az_, el_, L) in enumerate(SN):
    a, e = math.radians(az_), math.radians(el_)
    d = A(sin(a) * cos(e), -cos(a) * cos(e), sin(e))
    out = unit(A(sin(a), -cos(a), 0))
    f = A(0, -1, 0)
    base = A(0, .012, 1.995) + d * A(.088, .094, .084)
    side = unit(np.cross(out, A(0, 0, 1))) * (1 if az_ > 0 else -1)
    long = abs(az_) > 90
    # out of the crown, over in a round bow, down to the shoulder, and up again into a raised head
    p = [base, base + d * .10 + A(0, 0, .03), base + out * .19 + d * .05 + A(0, 0, .055), base + out * .265 + side * .015 - A(0, 0, .055 if not long else .085),
         base + out * .325 - side * .010 - A(0, 0, .115 if not long else .19)]
    f = unit(f * (.75 if not long else -.2) + out * .8)
    p.append(p[-1] + f * .075 + A(0, 0, .015))
    hd = unit(f + A(0, 0, .42))
    p.append(p[-1] + hd * .055)
    b = m.chain(f'snake{i}_', [p[0], p[2], p[4], p[6] + hd * .05], 'head')
    hair.append(b)
    g = tube(p, [.044, .047, .046, .041, .034, .028, .026], 12, 6)
    g.col[:, :3] = mix(JADE0, JADE2, smoothstep(np.linalg.norm(g.v - base, axis=1), .02, .36))
    m.add(g.use('skin'), bones=['head'] + b, power=5)
    # head
    hc = p[-1] + hd * .030
    face = unit(np.cross(np.cross(hd, A(0, 0, 1)), hd))
    sh = [(-.052, .024, .022), (-.012, .046, .032), (.026, .045, .029), (.064, .028, .020), (.084, .012, .011)]
    b_ = np.linspace(0, 2 * pi, 16, endpoint=False)
    g = rings([np.stack([rx * cos(b_), rz * sin(b_), np.full(16, y)], 1) for y, rx, rz in sh], True)
    tr = lambda g: g.aim(hc, hd, -face)
    g.col[:, :3] = mix(JADE2, MINT, smoothstep(g.v[:, 2], -.03, .06))
    m.add(tr(g).use('skin'), b[-1])
    for q in (1, -1):
        m.add(tr(ball((.0135, .011, .0155), 10, 6).move(q * .031, .021, .026)).paint('#ffd257').use('glow:#ffc94a'), b[-1])
    # ring
    k = 3
    m.add(ring(.0500, .0120, 22, 6).aim(p[k], unit(p[k + 1] - p[k - 1])).paint(BR2).use('metal'), b[1])

# A bronze boss closes the crown, where all the snakes begin.
c = lathe([(.074, -.012), (.078, .004), (.066, .016), (.050, .020), (.046, .030), (.030, .040), (0, .044)], 32, 3).rot(-8, 0, 0).move(0, .016, 2.098)
m.add(c.grad(BR1, BR2, 'z').use('metal'), 'head')
m.add(ball((.026, .026, .018), 18, 10).move(0, .021, 2.142).grad(JADE1, MINT, 'z').use(GLOW), 'head')

# ---------------------------------------------------------------- the mirror shield on her back

OC = A(0, 0, 1.46)
SC = A(0, .275, 1.46)
m.bone('orbit', OC, OC + A(0, 0, .15), 'chest')
m.bone('shield', SC, SC + A(0, 0, .2), 'orbit')
face_ = lambda g: g.rot(-90, 0, 0).move(*SC)       # local +Z becomes +Y, away from her back
R = .43
g = lathe([(0, .085), (.10, .082), (.22, .066), (.315, .036), (.330, .030)], 52, 3)
d = np.hypot(g.v[:, 0], g.v[:, 1]) / .33
g.col[:, :3] = mix('#f4fffb', '#7fb9c4', smoothstep(d + .35 * g.v[:, 1] / .33, .0, 1.15))
m.add(face_(g).use('metal'), 'shield')
g = lathe([(.322, .026), (.334, .050), (.352, .052), (.362, .036), (.395, .026), (.408, .040), (.424, .042), (.436, .024), (.430, .000), (.40, -.012), (.20, .010), (0, .018)], 52, 2)
d = np.hypot(g.v[:, 0], g.v[:, 1])
g.col[:, :3] = mix(BR0, BR2, smoothstep(g.v[:, 2], -.01, .045))
m.add(face_(g).use('metal'), 'shield')
for i in range(12):
    a = 2 * pi * i / 12
    m.add(face_(ball((.018, .018, .012), 10, 5).move(.379 * sin(a), .379 * cos(a), .036)).paint(JADE2).use(GLOW if i % 3 == 0 else 'gem'), 'shield')
# Inside: a purple lining between two bronze hoops, a boss and the grip.
back = lambda g: g.rot(90, 0, 0).move(*SC)
g = lathe([(.392, .013), (.386, .018), (.20, -.006), (0, -.012)], 40, 1)
g.v[:, 2] += .006
m.add(back(g.grad(PUR2, PUR1, 'z')).use('cloth'), 'shield')
for R_, z_ in ((.392, .016), (.215, .002)):
    m.add(back(ring(R_, .012, 40, 6).move(0, 0, z_)).paint(BR2).use('metal'), 'shield')
for i in range(8):
    m.add(back(flat([(-.016, .235), (.016, .235), (.030, .33), (0, .372), (-.030, .33)], .012, .006, 1).rot(90, 0, 0).rot(0, 0, 45 * i).move(0, 0, .010)).paint(BR1).use('metal'), 'shield')
m.add(back(tube([(-.10, 0, .0), (-.06, 0, .045), (.06, 0, .045), (.10, 0, .0)], .016, 10, 5)).paint(BR2).use('metal'), 'shield')
# Her sign on the mirror: one coiled serpent in bronze.
t = np.linspace(0, 1, 64)
a = 2 * pi * 2.1 * t + .5
r = .045 + .185 * t ** .9
z = .012 + np.interp(r, [0, .10, .22, .315], [.085, .082, .066, .036])
m.add(face_(tube(np.stack([r * cos(a), r * sin(a), z], 1), [.010 + .013 * sin(pi * min(k * 1.15, 1)) ** .6 * (1 - .15 * k) for k in t], 10, 1, up=(0, 0, 1))).grad(BR1, BR2, 'z').use('metal'), 'shield')
q = A(r[-1] * cos(a[-1]), r[-1] * sin(a[-1]), z[-1] + .008)
dv = unit(A(-sin(a[-1]), cos(a[-1]), 0))
g = rings([np.stack([rx * cos(b_), rz * sin(b_), np.full(16, y)], 1) for y, rx, rz in [(-.03, .020, .016), (.004, .034, .022), (.040, .030, .020), (.072, .016, .012), (.086, .006, .006)]], True)
m.add(face_(g.aim(q, dv, (0, 0, -1))).paint(BR2).use('metal'), 'shield')
for s in (1, -1):
    w = np.cross(dv, A(0, 0, 1))
    m.add(face_(ball(.0095, 10, 6).move(*(q + dv * .022 + w * s * .020 + A(0, 0, .018)))).paint('#8dffbe').use(GLOW), 'shield')
# ---------------------------------------------------------------- bow: two serpents, tail to tail at the grip

G = WR + A(.112, .0, -.020)      # the grip in the left hand; she aims along +X in the rest pose
m.bone('bow', G, G + A(.12, 0, 0), 'hand.L')
m.bone('limbU', G + A(0, 0, .12), G + A(-.05, 0, .42), 'bow')
m.bone('limbD', G + A(0, 0, -.12), G + A(-.05, 0, -.42), 'bow')
NK = G + A(-.150, 0, 0)
m.bone('nock', NK, NK + A(.1, 0, 0), 'bow')
m.add(tube([G + A(0, 0, -.115), G + A(.006, 0, 0), G + A(0, 0, .115)], [.024, .021, .024], 16, 5).paint(PUR1).use('cloth'), 'bow')
for z in (-.115, .115):
    m.add(ring(.026, .010, 22, 8).move(*(G + A(0, 0, z))).paint(BR2).use('metal'), 'bow')
TIPX, TIPZ = -.150, .690
for s, bn in ((1, 'limbU'), (-1, 'limbD')):
    p = [G + A(0, 0, .10 * s), G + A(.035, 0, .20 * s), G + A(.030, 0, .33 * s), G + A(-.045, 0, .47 * s), G + A(-.125, 0, .575 * s), G + A(-.125, 0, .655 * s), G + A(-.060, 0, .705 * s)]
    g = tube(p, [.021, .031, .034, .031, .026, .022, .020], 16, 7, up=(0, 1, 0))
    g.col[:, :3] = mix(BR0, BR2, smoothstep(np.abs(g.v[:, 2] - G[2]), .08, .62))
    g.tint(JADE1, lambda v, n: smoothstep(n[:, 0], .35, .8) * .85)
    m.add(g.use('metal'), bones=['bow', bn], power=6)
    dv = unit(p[-1] - p[-2])
    hc = p[-1] + dv * .02
    g = rings([np.stack([rx * cos(b_), rz * sin(b_), np.full(16, y)], 1) for y, rx, rz in [(-.045, .021, .021), (-.010, .036, .030), (.030, .036, .026), (.070, .022, .016), (.092, .008, .008)]], True)
    m.add(g.aim(hc, dv, (0, -1, 0) if s > 0 else (0, -1, 0)).paint(BR2).use('metal'), bn)
    for q in (1, -1):
        m.add(ball((.012, .009, .012), 10, 6).move(*(hc + dv * .018 + A(-.012, q * .026, .018 * s))).paint('#8dffbe').use(GLOW), bn)
    m.add(ring(.030, .0095, 22, 8).aim(p[3], unit(p[4] - p[2])).paint(BR2).use('metal'), bn)
    # a leaf-shaped fin on the back of each limb
# The string runs straight from tip to tip; its middle belongs to the bone 'nock'.
zz = np.linspace(-TIPZ + .03, TIPZ - .03, 25)
g = tube(np.stack([np.full(25, NK[0]), np.zeros(25), G[2] + zz], 1), .0062, 6, 1)
k = np.abs(g.v[:, 2] - G[2]) / (TIPZ - .03)
k = np.clip(k, 0, 1)
g.w = ('map', {'nock': 1 - k, 'limbU': k * (g.v[:, 2] > G[2]), 'limbD': k * (g.v[:, 2] <= G[2])}, 0)
m.add(g.paint('#d8ffe8').use('glow:#b9f5cf'))

# The upper body, drawn larger than it was modelled.
KU, UC = 1.17, A(0, 0, 1.13)
grow = lambda p: UC + (np.asarray(p, float) - UC) * KU
for n, (h, t, q) in list(m.bones.items()):
    if n != 'root' and not n.startswith('coil'):
        m.bones[n] = (grow(h), grow(t), q)
for g in m.parts:
    if not any(n.startswith('coil') for n in g.w[1]):
        g.v = grow(g.v)
NK, SC = grow(NK), grow(SC)

# ---------------------------------------------------------------- stance

STANCE = {
    'hips': (-4, 0, -10), 'chest': (4, 0, -8), 'neck': (0, 0, 0), 'head': (-10, 0, 14),
    'arm1.L': (0, 38, -30), 'arm2.L': (0, -22, -26), 'hand.L': (0, 0, 0), 'bow': (0, -14, 0),
    'arm1.R': (0, -52, 8), 'arm2.R': (0, 40, 46), 'hand.R': (0, 0, 0), 'shield': (0, 0, 0),
}
rot_of = lambda b: STANCE[b]['rot'] if isinstance(STANCE.get(b), dict) else STANCE.get(b, (0, 0, 0))
quat = lambda r: Euler([math.radians(v) for v in r], 'XYZ').to_quaternion()
m.stance(STANCE)
m.ik('hand.R', ('arm1.R', 'arm2.R', 'hand.R'), follow='nock', at=tuple(NK + A(-.130, 0, .021)))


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


def look(k, up=0.0):
    """All eight snakes straighten and point at the target; k from 0 (at ease) to 1."""
    d = {}
    for i, (az_, el_, L) in enumerate(SN):
        s = 1 if az_ > 0 else -1
        back = abs(az_) > 90
        turn = max(abs(az_) - 30, 0)
        d[hair[i][0]] = (up - k * 8, -s * k * 22, -s * k * turn * .50)
        d[hair[i][1]] = (-k * 34, -s * k * 10, -s * k * turn * .28)
        d[hair[i][2]] = (k * 10, 0, -s * k * (8 if not back else 14))
    return d


# ---------------------------------------------------------------- springs

def track(keys, L, b, what):
    t = {0: (0, 0, 0), L: (0, 0, 0)}
    for f, p in keys.items():
        if b in p:
            k = p[b] if isinstance(p[b], dict) else {'rot': p[b]}
            t[f] = k.get(what, (0, 0, 0))
    fr = sorted(t)
    return np.array([[_ease(f, fr, [t[q][i] for q in fr]) for i in range(3)] for f in range(L + 1)], float)


def spring(x, w=.55, z=.32, loop=False):
    y, v, out = np.zeros(3), np.zeros(3), np.zeros_like(x)
    for r in range(3 if loop else 1):
        for f in range(len(x)):
            for _ in range(4):
                v += (w * w * (x[f] - y) - 2 * z * w * v) / 4
                y = y + v / 4
            out[f] = y
    return out


def drag(L, keys, loop=False, breeze=1.0, tail=1.0):
    """What follows the body: the serpent coils between ground and hips, snakes, cloth strips, the tail."""
    rad_ = math.pi / 180
    hl, hr_, cr, dr = (track(keys, L, *q) for q in (('hips', 'loc'), ('hips', 'rot'), ('chest', 'rot'), ('head', 'rot')))
    pose_ = {b: track(keys, L, b, 'rot') for h in hair for b in h}
    lean = hr_ + cr
    head = hl + np.stack([lean[:, 1] * rad_ * .6, -lean[:, 0] * rad_ * .6, 0 * lean[:, 0]], 1)
    vel = lambda p: np.vstack([[0, 0, 0], np.diff(p, axis=0)])
    vt, vh, vr = spring(vel(head), loop=loop), spring(vel(hl), .5, .35, loop), spring(vel((lean + dr) * rad_), .5, .3, loop)
    env = np.ones(L + 1) if loop else smoothstep(np.arange(L + 1), L, L - 10)
    cl = lambda v, c: float(np.clip(v, -c, c))
    for f in range(0, L + 1, 2):
        d = keys.setdefault(f, {})
        e, ph = float(env[f]), 2 * pi * f / L
        fl = breeze * (1 if loop else math.sin(pi * f / L))
        tx, ty, tz = vt[f] * e
        for i, h in enumerate(hair):
            for j, b in enumerate(h):
                q = max(f - 2 * j, 0)
                wx, wy, wz = vt[q] * e
                k = (.4, 1, .7)[j]
                r = pose_[b][f]
                d[b] = (r[0] + cl(-wy * 200 + wz * 120, 16) * k + fl * 4 * k * math.sin(ph + 1.3 * i - .9 * j),
                        r[1] + cl(wx * 200, 16) * k + fl * 3 * k * math.sin(ph + 2.1 * i + 1 - .9 * j),
                        r[2] + cl(-vr[q][2] * e * 260, 20) * k + fl * 5 * k * math.sin(ph * (2 if i % 3 == 0 else 1) + 1.7 * i - .9 * j))
        sx, sy, sz = vh[f] * e
        for i in range(NS):
            a = 2 * pi * i / NS
            out = cl(-sz * 200, 24) + fl * 1.8 * math.sin(ph - 2 * a)
            d[f'strip{i}'] = tuple(A(-cos(a), -sin(a), 0) * out + A(cl(-sy * 200 - hr_[f][0] * .5, 18), cl(sx * 200 - hr_[f][1] * .5, 18), 0))
        for i, b in enumerate(coil):
            if isinstance(d.get(b), dict) and 'own' in d[b]:
                x = A(*d[b]['own'])
            else:
                x = A(0, 0, 0)
            k = smoothstep(i, 7.2, 12.4)          # how much of the hips' travel this part of the body shares
            x = x + hl[f] * k * [1, 1, 1]
            c = B.at(B.p, CTRL[i])
            rr = unit(c * [1, 1, 0])
            x = x + rr * fl * .012 * math.sin(ph - .9 * i) * (i > 1)
            if i < 3:                              # the tail tip sways
                g_ = (1, .55, .15)[i] * tail
                x = x + A(.05 * math.sin(ph + .3), .03 * math.sin(ph + 1.4), .055 * (1 + math.sin(2 * ph)) * .5) * fl * g_
            x[2] = max(x[2], -.008 if i < 8 else -9)
            d[b] = dict(loc=tuple(x))
    return keys


# ---------------------------------------------------------------- effects

L0, L1, L2, L3 = '#17b56e', '#5cf59b', '#c4ffd6', '#fbfff0'
G0_, G1_ = '#ffb84a', '#ffe2a0'
fxg = lambda g, c, al=1.0: g.paint(c, alpha=al).use('fx')


def light_arrow(at, bone, k=1.0):
    """An arrow of light that flies along -Y; `at` is its tip."""
    q = lambda *p: at + A(*p) * k
    m.add(fxg(tube([q(0, .14, 0), q(0, .95, 0)], [.015 * k, .013 * k], 8, 1), L3), bone)
    head_ = [(0, .0), (.055, .15), (.022, .125), (.018, .17), (-.018, .17), (-.022, .125), (-.055, .15)]
    for r in (0, 90):
        g = extrude(head_, .018, 0).rot(90, 0, 0)
        g.v[:, 1] = np.abs(g.v[:, 1]) if False else g.v[:, 1]
        g.v = np.stack([g.v[:, 0], -g.v[:, 1], g.v[:, 2]], 1)
        g.f = [x[::-1] for x in g.f]
        m.add(fxg(g.scale(k).rot(0, r, 0).move(*at), L1), bone)
    for i in range(3):
        a = 2 * pi * i / 3
        d = A(cos(a), 0, sin(a))
        for j in range(3):
            c = q(0, .74 + .07 * j, 0)
            m.add(fxg(tube([c, c + (d * .045 + A(0, .035, 0)) * k, c + (d * .075 + A(0, .09, 0)) * k], [.010 * k, .012 * k, 0], 6, 3), L1 if j % 2 else L2), bone)


# The arrow on the string lies along +X in the rest pose of the bow.
m.bone('fx_nocked', NK, NK + A(.2, 0, 0), 'nock')
first = len(m.parts)
light_arrow(A(0, 0, 0), 'fx_nocked', 1.15)
for g in m.parts[first:]:
    v = g.v
    g.v = NK + np.stack([1.11 - v[:, 1], v[:, 0], v[:, 2]], 1)
m.bone('fx_draw', NK, NK + A(0, 0, .2), 'nock')
m.add(fxg(ring(.12, .010, 36, 6).rot(0, 90, 0).move(*NK), L2), 'fx_draw')
m.add(fxg(ring(.17, .006, 36, 6).rot(0, 90, 0).move(*NK), L1), 'fx_draw')

MUZ, SPLIT, HITP = A(0, -1.05, 2.10), A(0, -3.1, 1.85), A(0, -7.4, 1.15)
m.bone('fx_shot', MUZ, MUZ + A(0, .2, 0), 'root')
light_arrow(MUZ, 'fx_shot', 1.5)
for i in range(3):
    m.add(fxg(tube([MUZ + A(.03 * cos(2.1 * i), .9, .03 * sin(2.1 * i)), MUZ + A(.045 * cos(2.1 * i), 1.6, .045 * sin(2.1 * i)), MUZ + A(0, 2.5, 0)], [.02, .032, 0], 8, 4), L1, .9), 'fx_shot')
m.bone('fx_split', SPLIT, SPLIT + A(0, 0, .2), 'root')
for r_, w_, c_ in ((.52, .030, L3), (.70, .018, L1)):
    m.add(fxg(ring(r_, w_, 52, 6).rot(90, 0, 0).move(*SPLIT), c_), 'fx_split')
for i in range(10):
    a = 2 * pi * i / 10
    d = A(cos(a), 0, sin(a))
    m.add(fxg(tube([SPLIT + d * .60, SPLIT + d * .78, SPLIT + d * 1.0], [.018, .034, 0], 6, 3), L2), 'fx_split')

# Five serpents of light: bodies carried by a row of bones that follow one another along the flight.
NSER, NSEG = 5, 6
SEG = .26
serp = []
for i in range(NSER):
    o = A(0, -3.1, 1.85)
    pts = [o + A(0, SEG * k, 0) for k in range(NSEG)]
    names = [m.bone(f'fx_ser{i}{k}', pts[k], pts[k] + A(0, .1, 0), 'root') for k in range(NSEG)]
    serp.append((names, pts))
    p = [o + A(0, y, 0) for y in np.linspace(-.05, SEG * (NSEG - 1), 12)]
    rr = [.060, .058, .066, .070, .070, .066, .060, .052, .042, .030, .017, 0]
    g = tube(p, rr, 10, 2)
    u = np.clip((g.v[:, 1] - o[1]) / SEG, 0, NSEG - 1 - 1e-6)
    g.col[:, :3] = mix(L2, L0, smoothstep(u, 0, NSEG - 1))
    j = np.floor(u).astype(int)
    f_ = u - j
    g.w = ('map', {n: (j == k) * (1 - f_) + (j == k - 1) * f_ for k, n in enumerate(names)}, 0)
    m.add(g.use('fx'))
    hs = [(-.10, .010, .010), (-.075, .040, .028), (-.02, .078, .050), (.05, .088, .055), (.11, .062, .046)]
    g = rings([np.stack([rx * cos(b_), np.full(16, y - .06), rz * sin(b_)], 1) for y, rx, rz in hs], True).move(*o)
    m.add(fxg(g, L1), names[0])
    for q in (1, -1):
        m.add(fxg(ball((.020, .024, .018), 10, 6).move(*(o + A(q * .052, -.075, .040))), G0_), names[0])
        m.add(fxg(tube([o + A(q * .006, -.15, 0), o + A(q * .014, -.21, .0), o + A(q * .040, -.27, .01)], [.009, .008, 0], 6, 3), G1_), names[0])

# The stone bloom: marble petals in three ordered rings with a heart of light.
BL = A(0, -7.4, 0)
APART = A(0, 9.4, 0)          # modelled behind her, brought in front by the stance
m.bone('garden', BL + APART, BL + APART + A(0, 0, .3), 'root')
STANCE['garden'] = dict(loc=tuple(-APART - BL))      # hidden under her feet until the attack plants it
m.stance(STANCE)
MAR0, MAR1 = '#8d92a8', '#f3efe4'


def petal(L, w, tilt, curl, n=9):
    """One smooth marble petal standing on the origin, opening to -Y."""
    t = np.linspace(0, 1, n)
    half = w / 2 * np.interp(t, [0, .2, .55, .82, 1], [.42, .78, 1.0, .74, .10])
    x = np.linspace(-1, 1, 7)
    front, back = [], []
    for ti, h in zip(t, half):
        a = math.radians(tilt + curl * ti)
        y, z = -L * ti * sin(a), L * ti * cos(a)
        up_, th = A(0, cos(a), sin(a)), .030 * (1 - x ** 2) * (1 - .6 * ti)      # towards the heart; thickness thins to the rim
        c = np.stack([x * h, np.full(7, y), np.full(7, z)], 1) + np.outer(.30 * h * x ** 2, up_)
        front.append(c - np.outer(th, up_))
        back.append((c + np.outer(th, up_) + up_ * .004)[::-1])
    return rings([np.vstack([f, b]) for f, b in zip(front, back)], True, 60)


for r_, (n, L, w, tilt, curl, bn) in enumerate(((9, 1.35, .62, 52, 22, 'fx_petA'), (7, 1.30, .56, 26, 22, 'fx_petB'), (5, 1.05, .46, 8, 16, 'fx_petC'))):
    AT = BL + APART + A(0, 4.0 * r_, 0)          # each ring stands alone while the shade is baked
    m.bone(bn, AT, AT + A(0, 0, .5), 'garden')
    STANCE[bn] = dict(loc=(0, -4.0 * r_, 0))
    for i in range(n):
        g = petal(L, w, tilt, curl).move(0, -.12 - .10 * (2 - r_), .02)
        g.col[:, :3] = mix(MAR0, MAR1, smoothstep(np.linalg.norm(g.v, axis=1), .15, L))
        g.tint('#9fe8c0', smoothstep(np.linalg.norm(g.v, axis=1), .55, .10) * .8)
        m.add(g.rot(0, 0, 360 * (i + .5 * (r_ % 2)) / n).move(*AT).use('stone').surface('smooth'), bn)
m.stance(STANCE)
m.bone('fx_heart', BL + A(0, 0, .55), BL + A(0, 0, .8), 'root')
m.add(fxg(ball(.24, 24, 14).move(*(BL + A(0, 0, .62))), L3), 'fx_heart')
m.add(fxg(ball(.34, 24, 14).move(*(BL + A(0, 0, .62))), L1, .5), 'fx_heart')
m.bone('fx_wave', BL + A(0, 0, .05), BL + A(0, 0, .3), 'root')
m.add(fxg(ring(1.55, .045, 72, 6).move(*(BL + A(0, 0, .06))), L2, .95), 'fx_wave')
m.add(fxg(ring(1.80, .022, 72, 6).move(*(BL + A(0, 0, .06))), L0, .95), 'fx_wave')
chips = []
for i in range(9):
    b = m.bone(f'fx_chip{i}', BL + A(0, 0, .5), BL + A(0, 0, .6), 'root')
    m.add(fxg(ball(.055, 10, 6).move(*(BL + A(0, 0, .5))), L1 if i % 2 else G1_), b)
    chips.append(b)

# The shield's shine: rays, rings and a ground circle.
FS = SC + A(0, .13, 0)
m.bone('fx_shine', FS, FS + A(0, 0, .2), 'shield')
for r_, w_, c_ in ((.56, .020, L3), (.70, .012, L1)):
    m.add(fxg(ring(r_, 0, 72, section=[(-w_, -.006), (w_, -.006), (w_, .006), (-w_, .006)]).rot(90, 0, 0).move(*FS), c_), 'fx_shine')
for i in range(16):
    a = 2 * pi * i / 16
    d, L = A(cos(a), 0, sin(a)), (.98 if i % 2 == 0 else .84)
    m.add(fxg(tube([FS + d * .60, FS + d * .70, FS + d * L], [.012, .026, 0], 6, 3), L2 if i % 2 else G1_), 'fx_shine')
m.bone('fx_flash', FS, FS + A(0, 0, .2), 'shield')
for r in (0, 90):
    m.add(fxg(flat([(-.52, 0), (0, .045), (.52, 0), (0, -.045)], .010, .010, 1).rot(0, r + 45, 0).rot(0, 0, 180).move(*(FS + A(0, .02, 0))), L3), 'fx_flash')
m.add(fxg(ball((.09, .03, .09), 18, 10).move(*(FS + A(0, .03, 0))), L3), 'fx_flash')
m.bone('fx_ground', (0, 0, .02), (0, 0, .2), 'root')
for r_, w_, c_ in ((1.42, .026, L1), (1.26, .012, G1_)):
    m.add(fxg(ring(r_, 0, 88, section=[(-w_, -.004), (w_, -.004), (w_, .004), (-w_, .004)]).move(0, 0, .02), c_), 'fx_ground')

# ---------------------------------------------------------------- idle

IDLE = 90
free = lambda L: {'hand.R': {0: 0, L: 0}}
keys = {
    22: {'hips': dict(loc=(.030, 0, .012), rot=(0, 2, 2)), 'chest': (1, 1, 1), 'head': (0, -2, 4)},
    45: {'hips': dict(loc=(0, .010, -.028), rot=(2, 0, 0)), 'chest': (2, 0, -2), 'head': (2, 0, -6), **arms((-34, 32, 26, 28), (-48, 10, 44, 48)), **look(.18)},
    68: {'hips': dict(loc=(-.030, 0, .010), rot=(0, -2, -2)), 'chest': (0, -1, 1), 'head': (0, 2, -2)},
}
m.clip('idle', IDLE, drag(IDLE, keys, loop=True), loop=True, ik=free(IDLE))
FIRST = keys[0]


def land(L, keys, first, n=18):
    """Bring everything that trails behind the body into the first pose of idle, so that the entrance joins without a jump."""
    for f, d in keys.items():
        a = float(smoothstep(f, L - n, L))
        for b, v in first.items():
            if b not in d or b.startswith('fx') or a <= 0:
                continue
            p, q = [dict(w) if isinstance(w, dict) else {'rot': w} for w in (d[b], v)]
            for k in ('rot', 'loc'):
                if k in p or k in q:
                    p[k] = tuple(A(*p.get(k, (0, 0, 0))) * (1 - a) + A(*q.get(k, (0, 0, 0))) * a)
            d[b] = p
    return keys


# ---------------------------------------------------------------- attack: rise, draw, all eyes on the target, one arrow that becomes five serpents

ATT, NOCK, FULL, SHOT, SPL, HIT = 75, 13, 24, 30, 34, 46
aim_ = {'hips': dict(loc=(.02, .10, .30), rot=(-4, 0, -34)), 'chest': (-2, 0, -34), 'neck': (0, 0, 20), 'head': (2, 0, 34)}
bowrot = to('bow', (24, 0, 0))
hold = {**arms((4, 16, 0, 2), (6, 10, 0, 40)), 'bow': bowrot}
pull = lambda x: {'nock': dict(loc=(-x, 0, 0)), 'limbU': (0, -x * 24, 0), 'limbD': (0, x * 24, 0)}
keys = {
    0: {'nock': dict(loc=(0, 0, 0)), 'limbU': (0, 0, 0), 'limbD': (0, 0, 0)},
    5: {'hips': dict(loc=(0, .02, -.13), rot=(6, 0, 6)), 'chest': (8, 0, 8), 'head': (4, 0, -8), **arms((-46, 34, 24, 26), (-60, 10, 40, 50)), **look(-.3)},
    NOCK: {'hips': dict(loc=(.01, .04, .22), rot=(-3, 0, -22)), 'chest': (2, 0, -24), 'neck': (0, 0, 12), 'head': (0, 0, 24), **hold, **pull(0), **look(.3, -6)},
    FULL: {**aim_, **hold, **pull(.52), **look(1)},
    SHOT - 1: {**aim_, 'hips': dict(loc=(.02, .12, .31), rot=(-5, 0, -35)), **hold, **pull(.55), **look(1.08)},
    SHOT + 1: {**aim_, 'hips': dict(loc=(.02, .04, .29), rot=(-1, 0, -32)), **hold, **pull(-.05), **look(1.2), **arms((4, 16, 0, 2), (2, -26, 8, -6))},
    SHOT + 3: {**pull(.03)},
    SHOT + 5: {**pull(0), **arms((4, 16, 0, 2), (0, -34, 14, -10))},
    HIT: {**aim_, 'hips': dict(loc=(.01, .06, .27), rot=(-2, 0, -30)), **arms((2, 16, 0, 4), (-10, -24, 22, 0)), 'bow': bowrot, **look(.9)},
    HIT + 8: {**aim_, 'hips': dict(loc=(.01, .07, .24), rot=(-3, 0, -26)), 'head': (-2, 0, 30), **arms((-4, 18, 4, 8), (-26, -8, 30, 16)), 'bow': bowrot, **look(.7)},
    HIT + 19: {'hips': dict(loc=(0, .01, -.02), rot=(1, 0, -4)), 'chest': (1, 0, -4), 'neck': (0, 0, 2), 'head': (0, 0, 4), **look(.15)},
}
put_ = lambda f, b, **kw: keys.setdefault(int(f), {}).__setitem__(b, kw)
for f, y, s in ((SHOT - 1, 0, HIDDEN), (SHOT, 0, .35), (SHOT + 2, .9, 1), (SPL - 1, 1.75, 1), (SPL, 2.05, 1), (SPL + 1, 2.2, HIDDEN)):
    put_(f, 'fx_shot', loc=(0, -y, -.03 * y), scale=s)


def glide(i, t):
    """Flight of serpent i at time t (0 = split, 1 = strike): a weaving path that opens like a hand and closes on the target."""
    t = np.clip(t, -.6, 1.0)
    k = max(t, 0.0)
    a = 2 * pi * i / NSER + .35
    c = SPLIT * (1 - t) + HITP * t
    open_ = sin(pi * k ** .8) * 1.15
    w = a + 1.1 * k
    return c + A(cos(w) * open_, 0, sin(w) * open_ * .62 + .25 * sin(pi * k)) + A(cos(w + pi / 2), 0, sin(w + pi / 2) * .6) * .20 * sin(2 * pi * 2.1 * t + i) * sin(pi * k) ** .5


for i, (names, pts) in enumerate(serp):
    for f in range(SPL - 1, HIT + 3):
        t = (f - SPL) / (HIT - SPL)
        for k, b in enumerate(names):
            lag = .062 * k
            p = glide(i, min(t, 1.0) - lag)
            s = float(np.interp(f, [SPL - 1, SPL, SPL + 3, HIT, HIT + 2], [HIDDEN, .4, 1, 1, HIDDEN]))
            r = (0, 0, 0)
            if k == 0:
                v = glide(i, t + .02) - glide(i, t - .06)
                e = Vector((0, -1, 0)).rotation_difference(Vector(v)).to_euler('XYZ') if np.linalg.norm(v) > 1e-6 else Euler()
                r = tuple(math.degrees(q) for q in e)
            put_(f, b, loc=tuple(p - pts[k]), rot=r, scale=s)
for i, b in enumerate(chips):
    a = 2 * pi * i / 9
    d = A(cos(a), sin(a), 0)
    for f, k, z, s in ((HIT, .1, 0, HIDDEN), (HIT + 3, .8, .7, 1), (HIT + 8, 1.5, 1.0, 1), (HIT + 14, 1.9, .55, HIDDEN)):
        put_(f, b, loc=tuple(d * k + A(0, 0, z + .2 * (i % 3))), scale=s)
for f in (HIT - 3, HIT + 22):
    put_(f, 'garden', loc=(0, 0, 0))
for f in (HIT - 2, HIT + 21):
    put_(f, 'garden', loc=tuple(BL))
m.clip('attack', ATT, drag(ATT, keys), hit=HIT, ik={'hand.R': {0: 0, 6: 0, NOCK: 1, SHOT - 1: 1, SHOT + 1: 0, ATT: 0}}, fx=[
    dict(bone='fx_nocked', start=NOCK, peak=NOCK + 6, hold=SHOT - 1, end=SHOT),
    dict(bone='fx_draw', start=NOCK + 2, peak=FULL, hold=SHOT - 1, end=SHOT + 2, scale=1.5),
    dict(bone='fx_split', start=SPL - 1, peak=SPL + 3, hold=SPL + 4, end=SPL + 8, scale=1.3),
    dict(bone='fx_petA', start=HIT - 1, peak=HIT + 4, hold=HIT + 15, end=HIT + 20),
    dict(bone='fx_petB', start=HIT, peak=HIT + 6, hold=HIT + 14, end=HIT + 19),
    dict(bone='fx_petC', start=HIT + 1, peak=HIT + 8, hold=HIT + 13, end=HIT + 18),
    dict(bone='fx_heart', start=HIT - 2, peak=HIT + 2, hold=HIT + 12, end=HIT + 17, scale=1.15),
    dict(bone='fx_wave', start=HIT - 1, peak=HIT + 7, hold=HIT + 8, end=HIT + 13, scale=1.15),
])

# ---------------------------------------------------------------- defend: down into the coils, the mirror swings to the front

D0, D1, DEF = 13, 42, 62


def swing(a, out=0.0, up=0.0, tilt=0.0, spin=0.0):
    """The shield on its way round her: a = degrees from her back towards her front, passing her left side."""
    return {'orbit': dict(rot=(0, 0, -a)), 'shield': dict(loc=(0, out, up), rot=(tilt, spin, 0))}


sink = {'hips': dict(loc=(0, .10, -.42), rot=(8, 0, 10)), 'chest': (12, 0, 8), 'head': (4, 0, -12), **arms((-26, 62, 20, 40), (-30, 58, 20, 50)), 'bow': to('bow', (0, 40, 0)), **look(.55, -10)}
tight = {f'coil{i}': dict(own=v) for i, v in ((0, (-.10, .30, .10)), (1, (-.06, .16, .06)), (6, (0, .04, .02)), (7, (-.03, .02, .03)), (8, (0, -.02, .10)), (9, (0, 0, .13)), (10, (0, 0, .16)), (11, (0, 0, .12)))}
keys = {
    0: {**swing(0)},
    4: {'hips': dict(loc=(0, .02, .06), rot=(-4, 0, 6)), 'chest': (-4, 0, 8), **swing(20, .14)},
    8: {'hips': dict(loc=(0, .06, -.14), rot=(4, 0, 8)), 'chest': (6, 0, 8), 'head': (2, 0, -10), **swing(110, .34, -.02), **arms((-20, 50, 20, 30), (-30, 44, 20, 40))},
    D0: {**sink, **swing(188, .42, -.02, 24)},
    20: {**sink, **swing(188, .40, .0, 24)},
    24: {**sink, 'hips': dict(loc=(0, .16, -.46), rot=(5, 0, 10)), 'chest': (15, 0, 8), **swing(188, .32, .0, 28)},      # the blow is thrown back
    30: {**sink, **swing(188, .44, .0, 24)},
    D1: {**sink, 'head': (0, 0, -6), **swing(188, .42, .0, 22)},
    D1 + 5: {'hips': dict(loc=(0, .03, -.10), rot=(0, 0, 4)), 'chest': (2, 0, 4), **swing(100, .36, .02)},
    D1 + 11: {'hips': dict(loc=(0, 0, .02), rot=(-1, 0, 0)), 'chest': (-1, 0, 0), **swing(18, .12)},
    D1 + 15: {**swing(0)},
}
for f in range(0, DEF + 1, 2):           # the coils tighten and loosen again
    k = float(np.interp(f, [2, D0, D1, D1 + 14], [0, 1, 1, 0]))
    k = k * k * (3 - 2 * k)
    keys.setdefault(f, {}).update({b: dict(own=tuple(A(*v['own']) * k)) for b, v in tight.items()})
for f, r, s in ((9, -40, HIDDEN), (15, 0, 1.0), (24, 25, 1.15), (30, 45, 1.0), (D1, 80, 1.0), (D1 + 4, 90, HIDDEN)):
    keys.setdefault(f, {})['fx_shine'] = dict(rot=(0, r, 0), scale=s)
for f, r, s in ((19, 0, HIDDEN), (24, 20, 1.5), (27, 30, 1.0), (32, 45, HIDDEN)):
    keys.setdefault(f, {})['fx_flash'] = dict(rot=(0, r, 0), scale=s)
m.clip('defend', DEF, drag(DEF, keys), guard=(D0, D1), ik=free(DEF), fx=[dict(bone='fx_ground', start=8, peak=15, hold=D1, end=D1 + 6)])

# ---------------------------------------------------------------- summon: coiled behind the mirror; it swings away, she rises and every snake wakes

SUM = 62
hid = {'hips': dict(loc=(0, .10, -.44), rot=(9, 0, 8)), 'chest': (18, 0, 6), 'neck': (6, 0, 0), 'head': (16, 0, -6), **arms((-30, 62, 20, 44), (-34, 58, 20, 50)),
       'bow': to('bow', (0, 40, 0)), **look(-.25, 10)}
tall = {'hips': dict(loc=(.02, .05, .26), rot=(-7, 0, -8)), 'chest': (-10, 0, -8), 'neck': (-2, 0, 0), 'head': (-4, 0, 8)}
keys = {
    0: {**hid, **swing(188, .42, .02, 24)},
    14: {**hid, 'hips': dict(loc=(0, .11, -.47), rot=(10, 0, 9)), **swing(188, .42, .02, 24)},
    22: {'hips': dict(loc=(0, .06, -.18), rot=(2, 0, 4)), 'chest': (6, 0, 4), 'neck': (2, 0, 0), 'head': (8, 0, -4), **swing(104, .38, .02), **arms((-20, 44, 22, 30), (-34, 40, 24, 40)), **look(0)},
    31: {**tall, **swing(20, .14), **arms((40, 6, 34, 0), (-14, -26, 18, -4)), 'bow': to('bow', (0, 0, 0)), **look(-.7, -10)},
    36: {**tall, 'hips': dict(loc=(.02, .03, .29), rot=(-8, 0, -9)), **swing(0), **arms((46, 2, 38, 0), (-10, -32, 16, -8)), 'bow': to('bow', (0, 0, 0)), **look(-.9, -14)},
    45: {**tall, 'hips': dict(loc=(.02, .0, .25), rot=(-3, 0, -8)), 'chest': (-2, 0, -8), 'head': (-6, 0, 10), **swing(0), **arms((34, 10, 30, 6), (-22, -24, 24, 4)),
         'bow': to('bow', (0, -6, 0)), **look(.35, -6)},
    SUM: {**swing(0)},
}
for f in range(0, SUM + 1, 2):           # the coils loosen as she rises
    k = 1 - float(smoothstep(f, 14, 36))
    keys.setdefault(f, {}).update({b: dict(own=tuple(A(*v['own']) * k)) for b, v in tight.items()})
for f, r, s in ((2, -30, HIDDEN), (9, 0, 1.0), (16, 40, 1.1), (21, 60, HIDDEN)):
    keys.setdefault(f, {})['fx_shine'] = dict(rot=(0, r, 0), scale=s)
for f, r, s in ((10, 0, HIDDEN), (14, 20, 1.5), (18, 40, HIDDEN)):
    keys.setdefault(f, {})['fx_flash'] = dict(rot=(0, r, 0), scale=s)
m.clip('summon', SUM, land(SUM, drag(SUM, keys), FIRST), ik=free(SUM), fx=[dict(bone='fx_ground', start=28, peak=36, hold=44, end=52)])

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=27, yaw=-38, pitch=10, zoom=1.06, shift=(0, .0)), ao_tint='#2a1c40', ao=0 if '--draft' in sys.argv else .55)

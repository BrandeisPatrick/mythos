"""Vipera, Gorgon Archer: a woman in gold and plum who rises out of her own coils, her face closed by a calm golden mask, her hair sixteen
jade vipers, her bow two serpents. The figure is tailored with human.py and set on the serpent with wear().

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
import human as HU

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
        out = s._add(geo, *a, **kw)
        out.keep = getattr(geo, 'keep', False)
        return out

    def _add(s, geo, *a, **kw):
        if geo.mat.startswith('glow'):       # the arena gives glowing parts twice their light: keep the colour below white
            geo, k = geo.copy(), geo
            geo.w = k.w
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
_P = [(R * .86 * sin(math.radians(a)), -R * .86 * cos(math.radians(a)), z) for a, R, z, _ in _pt] + [(.0, -.035, .845), (0, .010, .99), (0, .02, 1.11), (0, .0, 1.20)]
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
m.bone('hips', (0, 0, HIPZ), (0, 0, HIPZ + .16), 'root')                 # its place follows from the figure below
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
            sad = float(np.clip(1.6 - abs(row % 10 - 5) * .55 - abs(k) * .30, 0, 1))       # bronze diamonds down the flanks
            g.col[:, :3] = mix(mix('#5f340a', '#8a5514', t), mix(mix(GOLD1, GOLD2, .35 + .65 * t), '#8a4f10', sad), q ** .8)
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

# ---------------------------------------------------------------- the woman: a sculpted figure from the shared kit, dressed there and then set on the serpent

h = HU.Human('vipera_body', 'body', H=2.12, build=dict(HU.BUILD['f'], wide=.96, heads=7.5, arm=.97))
U, HP, HC = h.U, h.P, h.HC
from human import lo, ramp, cord, sweep, petal, bud, tone, rod, unit, frame_along
UP, FRONT = A(0, 0, 1), A(0, -1, 0)
SIDES = ((1, '.L'), (-1, '.R'))
gs = lambda q, s: np.exp(-(q / s) ** 2)
turn = lambda prof, seg=28, res=1, k=U: lathe([(r * k, z * k) for r, z in prof], seg, res, 180)
kp = lambda g: (setattr(g, 'keep', True), g)[1]
_hadd = h.add


def _hkeep(g, *a, **kw):
    out = _hadd(g, *a, **kw)
    out.keep = getattr(g, 'keep', False)
    return out


h.add = _hkeep
PL0, PL1, PL2 = '#2b1145', '#54207f', '#8d4fc4'                         # plum cloth
IVY = '#fff1cf'
h.hands(left=165, right=120)

m.bone('hips', (0, HP['hips'][1], HIPZ), (0, HP['hips'][1], HIPZ + .16), 'root')
m.bone('chest', HP['waist'] + UP * .02, HP['neck'], 'hips')
m.bone('neck', HP['neck'], h.bones['neck'][1], 'chest')
m.bone('head', h.bones['neck'][1], h.bones['head'][1], 'neck')
R0 = {}                                                                 # how each arm bone turns from the hanging arm to an arm held out sideways
for q, n in SIDES:
    s_, e_, w_, p_ = (HP[k] * [q, 1, 1] for k in ('shoulder', 'elbow', 'wrist', 'palm'))
    m.bone('pad' + n, s_ * [.5, 1, 1], s_, 'chest')
    m.bone('arm1' + n, s_, e_, 'chest'); m.bone('arm2' + n, e_, w_, 'arm1' + n); m.bone('hand' + n, w_, p_, 'arm2' + n)
    X = A(q, 0, 0)
    hin, hin1 = unit(np.cross(e_ - s_, w_ - e_)), np.cross(X, FRONT)
    fr = lambda y, z: np.stack([y, z, np.cross(y, z)], 1)
    for b, y, z, y1, z1 in (('arm1', unit(e_ - s_), hin, X, hin1), ('arm2', unit(w_ - e_), hin, X, hin1)):
        z = unit(z - y * (y @ z)); R0[b + n] = fr(y1, z1) @ fr(y, z).T
    g_, ax, pn = h.grip[q]
    pn = unit(pn - ax * (pn @ ax)); R0['hand' + n] = fr(UP, FRONT) @ fr(ax, pn).T
WRL = HP['wrist']
GRIP = R0['hand.L'] @ (h.grip[1][0] - WRL)                              # from the wrist to the middle of the fist, arm held out
to_hand = lambda v: WRL + (np.asarray(v, float) - WRL) @ R0['hand.L']      # from there to the hanging hand


def wear():
    """Bring everything the kit has tailored so far over to the serpent woman."""
    h._dress()
    for f_ in h._forms:
        f_._dress()
    h._forms.clear()
    nm = {'upper': 'arm1', 'fore': 'arm2', 'thigh': 'hips', 'shin': 'hips', 'foot': 'hips'}
    for g in h.parts:
        kind, names, p = g.w
        w = dict(names) if kind == 'map' else {b: 1.0 for b in names}
        out = {}
        for b, x in w.items():
            k, _, e = b.partition('.')
            for t, y in ((('hips', .5), ('chest', .5)) if k == 'spine' else ((nm.get(k, k) + ('.' + e if e and nm.get(k) != 'hips' else ''), 1),)):
                out[t] = out.get(t, 0) + np.asarray(x, float) * y
        keep = getattr(g, 'keep', False)
        g.w = ('map', {b: np.broadcast_to(x, len(g.v)).astype(float) for b, x in out.items()}, 0) if kind == 'map' or len(out) == 1 else ('skin', list(out), p)
        Monster.add(m, g if g.surf else g.surface('smooth')).keep = keep
    h.parts.clear()


gold = lambda t: ramp([(0, GOLD0), (.35, GOLD1), (.75, GOLD2), (1, GOLD3)], np.clip(t, 0, 1))
EDGE = '#ffe08c'
# the plum robe from neck to finger tips, long sleeves with a gold line, dark bronze gloves
h.shell(lambda c: lo(c.headless, 140.4 - c.z, c.z - 82, (.99 - c.fo) * 24 + 60 * (c.arm < 0)), .010, lambda c: ramp([(0, PL0), (1, PL1)], (c.z - 85) / 50), None, mat='cloth', relax=6)
h.shell(lambda c: lo(c.arm + 1, (c.fo - .93) * 24), .012, lambda c: ramp([(0, PL1), (1, PL0)], (c.fo - .9) * 1.5), None, mat='skin', relax=1)
# the cuirass: one breast shell that follows the body, a fitted waist below it, engraved serpents' curves
bust = lambda c: np.where(c.y < 1, .030 * gs(c.ax - 6.6, 5.5) * gs(c.z - 120.5, 5.5), 0)
low_ = lambda c: c.z - 111.5 + .075 * np.maximum(9 - c.ax, 0) ** 1.35 * (c.y < 0) - .02 * c.ax
h.shell(lambda c: lo(133.0 - c.z - .16 * np.maximum(9.5 - c.ax, 0) ** 1.35 * (c.y < 0) - .10 * np.maximum(c.ax - 10, 0) ** 1.3, low_(c), c.trunk + 1.0), .052, lambda c: gold(.24 + .55 * (c.z - 108) / 25 + 3.0 * bust(c)), EDGE, mat='metal', lift=bust, relax=30, trim_r=.017)
h.shell(lambda c: lo(115.0 - c.z, c.z - 97 + .10 * np.maximum(8 - c.ax, 0) ** 1.3, c.trunk + 1.2), .030, lambda c: gold(.02 + .42 * (c.z - 95) / 20), EDGE, mat='metal', relax=14, trim_r=.014)
for z in (109.2, 105.6, 102.0):
    h.seam(lambda c, z=z: c.z - z + .075 * np.maximum(9 - c.ax, 0) ** 1.35 * np.where(c.y < 0, 1, .6), lambda c: c.trunk + 1, .040, GOLD2, .012)
h.gorget((GOLD0, GOLD2), 2, EDGE, high=140.2, point=3.0, wide=.98, mat='metal')
p, nn, w_ = h.spot(0, 120.8)
h.jewel((p + nn * .055 * U, unit(nn + FRONT * .4), w_), .078, '#2fe08c', EDGE, rays=10, tall=1.25)
# bracers with a jade serpent wound round each, upper arms with a clasp
h.shell(lambda c: lo((c.fo - .28) * 24, (1.00 - c.fo) * 24, c.arm), .040, lambda c: gold(.80 - .55 * (c.fo - .28)), EDGE, mat='metal', double=False, lift=lambda c: .045 * smoothstep(c.fo, .62, .28), relax=8, trim_r=.017)
h.shell(lambda c: lo((c.up - .62) * 29, (.78 - c.up) * 29, c.arm + 1), .040, lambda c: gold(.55 + 0 * c.up), EDGE, mat='metal', relax=6, trim_r=.014)


def viper(C, d, up, k, cols=None, w=None, eye='#ffd257', mouth=True, crown=False):
    """A viper's head at C, looking along d: broad jaws, a heavy brow, slit eyes, nostrils, the line of the mouth. k = half width in metres."""
    cols = cols or (JADE0, JADE1, JADE2)
    d = unit(d); up = unit(np.asarray(up, float) - d * np.dot(up, d)); x = np.cross(up, d)
    prof = np.array([(-1.75, .50, .46, .0), (-1.25, .62, .52, .03), (-.70, .95, .60, .06), (-.20, 1.0, .62, .07), (.35, .86, .56, .03), (.90, .64, .44, -.05), (1.35, .47, .34, -.10), (1.62, .30, .22, -.13)])
    a = np.linspace(0, 2 * pi, 18, endpoint=False)
    rows, P2 = [], spline(prof, 2)
    for y, rx, rz, oz in P2:
        ca, sa = cos(a), sin(a)
        zz = np.where(sa > 0, np.abs(sa) ** .85, -np.abs(sa) ** .75 * .80)
        rows.append(np.stack([rx * np.sign(ca) * np.abs(ca) ** .85, np.full(18, y), rz * zz + oz], 1))
    g = rings(rows, True, 180)
    lx, ly, lz = g.v.T
    # brow ridges over sunken eyes, a crease along the jaw
    gr = gs(np.abs(lx) - .56, .20) * gs(ly - .30, .55) * (lz > 0)
    g.v[:, 2] += .13 * gr
    sk = gs(np.abs(lx) - .80, .16) * gs(ly - .42, .22) * gs(lz - .16, .16)
    g.v[:, 0] -= np.sign(lx) * .10 * sk
    g.col[:, :3] = ramp([(0, '#f3e7b8'), (.30, cols[2]), (.62, cols[1]), (1, cols[0])], np.clip(.42 + .75 * lz, 0, 1))
    g.tint(cols[2], .75 * gr + .5 * gs(lx, .16) * (lz > .2) * smoothstep(ly, .2, 1.2))
    g.tint('#0a2a22', .9 * gs(lz + .15 + .06 * (ly - .5), .035) * smoothstep(np.abs(lx), .10, .3) * smoothstep(ly, -.75, -.4))
    M_ = np.array([x, d, up]) * k
    put = lambda g_: (setattr(g_, 'v', g_.v @ M_ + C), g_)[1]
    out = [kp(put(g.use('skin').surface('smooth')))]
    for q in (1, -1):
        e = A(q * .735, .46, .17)
        out.append(put(ball((.13, .215, .145), 12, 8).rot(0, 0, q * 12).move(*e).paint(eye).use('glow:#ffc94a')))
        out.append(put(ball((.05, .060, .135), 8, 6).move(*(e + A(q * .095, .02, 0))).paint('#1a0f04').use('bone')))
        out.append(put(ball((.05, .07, .05), 8, 5).move(q * .24, 1.50, .03).paint('#0a2a22').use('bone')))
    return out


for q, n in SIDES:                                                       # the jade serpents on the bracers
    t = np.linspace(0, 1, 40)
    P = h.limb('fore' + n, .92 - .56 * t, q * (0.4 + 2 * pi * 1.55 * t), (.075 + .038 * smoothstep(.92 - .56 * t, .62, .30)) * U)
    ce = HP['elbow'] * [q, 1, 1] + np.outer(.92 - .56 * t, (HP['wrist'] - HP['elbow']) * [q, 1, 1])
    r_ = .040 * U * np.interp(t, (0, .25, .85, 1), (.18, .9, 1, .8))
    g = sweep(P, P - ce, r_, r_ * .85, 0, 10)
    g.col[:, :3] = ramp([(0, JADE0), (1, JADE2)], .5 + .5 * cos(g.t * 60))
    h.add(g.use('skin'), 'fore' + n)
    for g in viper(P[-1] + unit(P[-1] - P[-2]) * .03, unit(P[-1] - P[-3]), P[-1] - ce[-1], .050 * U):
        h.add(g, 'fore' + n)

# shoulders: three smooth overlapping shells, on the largest a serpent coiled round a stone
for q, n in SIDES:
    c0 = HP['shoulder'] * [q, 1, 1]
    for i in range(3):
        R = (.47 - .040 * i) * U
        e = unit(A(q * (.55 + .34 * i), 0, .84 - .40 * i)); o = c0 + A(q * (-.01 + .085 * i), 0, -.07 - .13 * i) * U
        ph = np.linspace(0, 1.26, 11)
        g = lathe([(R * sin(x), R * .74 * cos(x)) for x in ph] + [(R * .93, R * .16), (R * .6, R * .55), (0, R * .70)], 40, 1, 180).scale(1.04, .94, 1)
        an = np.hypot(g.v[:, 0], g.v[:, 1]) / R
        g.col[:, :3] = gold(1.0 - .62 * an)
        if i == 0:
            g.tint(JADE1, smoothstep(an, .86, .82) * smoothstep(an, .60, .64))
        W_ = lambda g_: HU.weigh(g_.aim(o, e, FRONT), chest=1 - .14 * i, **{'upper_' + n[1]: .14 * i})
        h.add(W_(g.use('metal')))
        a = np.linspace(0, 2 * pi, 44, endpoint=False)
        for v, rr in ((1.26, .019), (1.02, .008)):
            P = np.stack([1.04 * R * sin(v) * cos(a), .94 * R * sin(v) * sin(a), 0 * a + R * .74 * cos(v)], 1)
            h.add(W_(cord(P, np.stack([cos(a), sin(a), 0 * a + .5], 1), rr * U, 1, True, None, EDGE)))
        if i == 0:
            t = np.linspace(0, 1, 34)
            a = 2 * pi * 1.55 * t + 1.2; rr = (.10 + .13 * (1 - t)) * U
            P = np.stack([rr * cos(a), rr * sin(a), R * .74 * np.sqrt(1 - (rr / R) ** 2) + .018 * U], 1)
            r_ = .030 * U * np.interp(t, (0, .25, .9, 1), (.2, .9, 1, .8))
            h.add(W_(sweep(P, UP, r_, r_ * .9, 0, 10).paint(GOLD2).use('metal')))
            h.add(W_(turn([(0, .085), (.035, .075), (.062, .045), (.07, 0)], 18, 2).move(0, 0, R * .74).paint('#2fe08c').use(GLOW)))
wear()

# ---------------------------------------------------------------- the robe below the waist: pleated plum cloth, gold tongues over it, a sash
ZW = float(h.M(A(0, 0, 1.00))[2])
NS = 8
ZB = .80


def robe(a, k, off=0.0):
    """The robe: a = angle (0 front), k = 0 at the waist .. 1 at the hem, off metres outwards."""
    a, k, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(k, float), np.asarray(off, float))
    top = TOP_(a)
    r = .235 * (1 - (1 - np.clip(k, 0, 1.2) / 1.2) ** 1.9)
    pl = .5 + .5 * cos(a * 26)
    r = r + .020 * (pl ** .8 - .5) * smoothstep(k, .05, .6) + off
    d = np.stack([sin(a), -cos(a), 0 * a], -1)
    return top + d * r[..., None] - UP * (k * (ZW - ZB + .045 * cos(a * 4) * 0))[..., None]


_ta = np.linspace(-pi, pi, 97)
_tp = h.torso(_ta, 100.0, .030 * U)
TOP_ = lambda a: np.stack([np.interp((a + pi) % (2 * pi) - pi, _ta, _tp[:, i]) for i in range(3)], -1)
for i in range(NS):
    a = 2 * pi * i / NS
    m.bone(f'strip{i}', robe(a, .10), robe(a, .75), 'hips')


def strip_w(g, a, k):
    a, k = np.broadcast_arrays(np.asarray(a, float) % (2 * pi), np.asarray(k, float))
    s = smoothstep(k, .03, .38)
    q = a / (2 * pi) * NS
    j, t = np.floor(q).astype(int) % NS, smoothstep(q - np.floor(q))
    w = {'hips': 1 - s}
    for i in range(NS):
        w[f'strip{i}'] = s * ((j == i) * (1 - t) + ((j + 1) % NS == i) * t)
    g.w = ('map', {n: v for n, v in w.items() if v.max() > 0}, 0)
    return g


na = 130
aa = np.linspace(0, 2 * pi, na, endpoint=False)
kk = np.linspace(0, 1, 9) ** .85
rows = [robe(aa, k, .004) for k in kk] + [robe(aa, 1.004, 0)] + [robe(aa, k, -.010) for k in kk[::-1]]
g = rings(rows, False, 180)
K_ = np.repeat(np.concatenate([kk, [1], kk[::-1]]), na); A_ = np.tile(aa, len(rows)); out = np.arange(len(K_)) < na * 10
g.col[:, :3] = ramp([(0, PL0), (.55, PL1), (1, PL2)], np.clip(.18 + .42 * (.5 + .5 * cos(A_ * 26)) + .32 * K_, 0, 1))
g.tint(PL0, (~out) * 1.0)
if (g.normals()[na * 4: na * 5] * np.stack([sin(aa), -cos(aa), 0 * aa], 1)).sum() < 0:
    g.f = [x[::-1] for x in g.f]
m.add(strip_w(g.use('cloth'), A_, K_)).keep = True


def rline(a, k, off, r, col=EDGE, closed=False, sides=6, mat='metal'):
    a, k = np.broadcast_arrays(np.asarray(a, float), np.asarray(k, float))
    g = cord(robe(a, k, off), np.stack([sin(a), -cos(a), 0 * a + .2], 1), r, 1, closed, None, col, sides, mat)
    e = [] if closed else [0, -1]
    return m.add(strip_w(g, np.concatenate([np.repeat(a, sides), a[e]]) if len(e) else np.repeat(a, sides), np.concatenate([np.repeat(k, sides), k[e]]) if len(e) else np.repeat(k, sides)))


kb = [.868, .872, .915, .958, .962]                                    # a band of gold lace above the hem
g = rings([robe(aa, k, o) for k, o in zip(kb, (.002, .009, .011, .009, .002))], False, 180)
if (g.normals()[na * 2: na * 3] * np.stack([sin(aa), -cos(aa), 0 * aa], 1)).sum() < 0:
    g.f = [x[::-1] for x in g.f]
m.add(kp(strip_w(g.paint(GOLD1).tint(GOLD3, .6 * (.5 + .5 * cos(np.tile(aa, 5) * 26))).use('metal'), np.tile(aa, 5), np.repeat(kb, na))))
rline(aa, 1.0, .001, .0065, EDGE, True); rline(aa, .835, .006, .0032, EDGE, True)


def tongue(a0, k0, k1, w, off, cols, pointed=.55, swell=.016, mat='metal', rim=EDGE, n=16, sides=15):
    """A long rounded plate that lies on the robe, from k0 to k1; w = half width in metres at its widest."""
    t, wd = bud(n, pointed, .72, .62)
    k = k0 + (k1 - k0) * t
    u = np.linspace(-1, 1, sides)
    rad = np.linalg.norm(robe(np.full(n, a0), k)[:, :2], axis=1)
    front, back, ac, kc = [], [], [], []
    for i in range(n):
        a = a0 + u * wd[i] * w / rad[i]
        kv = np.full(sides, k[i])
        front.append((a, kv, off + swell * (1 - u ** 2) + .003)); back.append((a[::-1], kv, np.full(sides, off - .006)))
    R_ = []
    for f, b in zip(front, back):                                         # the plates ignore the pleats below them
        fold = lambda a, k: .020 * ((.5 + .5 * cos(a * 26)) ** .8 - .5) * smoothstep(k, .05, .6)
        R_.append(np.vstack([robe(f[0], f[1], f[2] - fold(f[0], f[1]) + .012), robe(b[0], b[1], b[2] - fold(b[0], b[1]) + .012)]))
        ac.append(np.concatenate([f[0], b[0]])); kc.append(np.concatenate([f[1], b[1]]))
    g = rings(R_, True, 180)
    ac, kc = np.concatenate(ac + [[a0, a0]]), np.concatenate(kc + [[k0, k1]])
    tt = np.concatenate([np.repeat(t, 2 * sides), [0, 1]]); uu = np.concatenate([np.tile(np.concatenate([u, u[::-1]]), n), [0, 0]])
    g.col[:, :3] = ramp([(0, cols[0]), (.55, cols[1]), (1, cols[2])], np.clip(tt * .85 + .25 * (1 - uu ** 2), 0, 1))
    m.add(strip_w(g.use(mat), ac, kc))
    if rim:
        e = np.concatenate([np.arange(n) * 2 * sides, (np.arange(n) * 2 * sides + sides - 1)[::-1]])
        P = g.v[e]; N = np.stack([sin(ac[e]), -cos(ac[e]), 0 * ac[e] + .1], 1)
        c = cord(P, N, .0058, 1, False, None, rim)
        m.add(strip_w(c, np.concatenate([np.repeat(ac[e], 6), ac[e][[0, -1]]]), np.concatenate([np.repeat(kc[e], 6), kc[e][[0, -1]]])))


for i in range(8):                                                       # eight long tongues of gold, eight short ones of jade between them
    a = 2 * pi * (i + .5) / 8
    tongue(a, .02, .66, .040, .004, (PL0, PL1, PL2), .8, .010, 'cloth')
for i in range(8):
    a = 2 * pi * i / 8
    tongue(a, .0, .78 if i else .70, .058, .016, (GOLD0, GOLD1, GOLD2), .6, .016)
    rline(np.full(9, a), np.linspace(.10, .58, 9), .040, .0042, JADE1)
    kq = .64 if i else .57
    p = robe(a, kq, .038)
    g = ball((.0165, .0165, .010), 12, 7).aim(p, A(sin(a), -cos(a), .15), UP).paint('#2fe08c').use('gem')
    m.add(strip_w(g, np.full(len(g.v), a), np.full(len(g.v), kq)))
# belt and buckle: a serpent that bites its own tail
h.belt(101.0, .19, .070, GOLD1, EDGE, thick=.040, mat='metal')
b_ = h.torso(np.zeros(1), 101.0, np.array([.13 * U]))[0]
h.add(kp(turn([(0, .03), (.15, .03), (.175, .02), (.185, -.02), (.17, -.05)], 32, 1).aim(b_, FRONT, UP).paint(PL1).use('metal')), 'hips')
a = np.linspace(.35, 2 * pi - .10, 34)
P = b_ + np.stack([.175 * sin(a), 0 * a - .035, .175 * cos(a)], 1) * U
r_ = .036 * U * np.interp(np.linspace(0, 1, 34), (0, .3, .9, 1), (.25, 1, 1, .8))
h.add(sweep(P, FRONT, r_, r_, 0, 10).paint(GOLD2).use('metal'), 'hips')
for g in viper(P[-1] + A(.02, -.004, .004), A(1, -.05, -.25), FRONT, .052 * U, (GOLD1, GOLD2, GOLD3), eye='#8dffbe'):
    h.add(g, 'hips')
h.jewel((b_ + FRONT * .03 * U, FRONT, None), .080, '#2fe08c', EDGE, bone='hips')
wear()

# ---------------------------------------------------------------- the mask: a calm woman's face of gold, closed for ever


def relief(x, z):
    """How far the face stands out, in heads; x along the cheek, z up from the middle of the head."""
    ax = np.abs(x)
    u = np.clip((ax - .03) / .28, 0, 1)
    zb = .085 + .070 * np.sin(u * 2.0) + .03 * u
    brow = .026 * gs(z - zb, .030) * smoothstep(ax, .02, .08) * smoothstep(ax, .40, .28)
    sock = -.048 * gs(ax - .175, .100) * gs(z - .010 - .14 * (ax - .18), .058)
    lid = .016 * gs(ax - .175, .090) * gs(z - .062 - .10 * (ax - .18), .020)
    nl = np.clip((.10 - z) / .24, 0, 1)
    nose = (.026 + .062 * nl ** 1.2) * np.exp(-(ax / (.026 + .016 * nl)) ** 2.4) * smoothstep(z, .15, .05) * smoothstep(z, -.170, -.135)
    wing = .020 * gs(ax - .040, .020) * gs(z + .122, .022)
    cheek = .026 * gs(ax - .250, .085) * gs(z + .080 - .20 * (ax - .25), .055)
    hollow = -.010 * gs(ax - .27, .08) * gs(z + .24, .08)
    muzz = .024 * np.exp(-(ax / .13) ** 2.6) * gs(z + .245, .09)
    cup = 1 - .35 * gs(ax, .016)
    lips = .024 * np.exp(-(ax / .070) ** 3) * (gs(z + .222 - .010 * gs(ax - .02, .016), .015) * cup + 1.15 * gs(z + .262, .019))
    chin = .036 * np.exp(-(ax / .085) ** 2.4) * gs(z + .405, .055)
    return brow + sock + lid + nose + wing + cheek + hollow + muzz + lips + chin


FW = 1.24


def base(az, z):
    az, z = np.broadcast_arrays(np.asarray(az, float), np.asarray(z, float))
    lo_ = np.clip(-z / .55, 0, 1.1); hi_ = np.clip(z / .66, 0, .98)
    rx = .385 * (1 - .46 * lo_ ** 1.7) * np.sqrt(1 - hi_ ** 2.2)
    ry = .425 * (1 - .13 * lo_ ** 2.2) * np.sqrt(1 - hi_ ** 2.4)
    P = np.stack([sin(az) * rx, -cos(az) * ry, z], -1)
    n = unit_rows(np.stack([sin(az) / rx, -cos(az) / ry, -.55 * lo_ + .35 * hi_], -1))
    return HC + P * U, n


def on_mask(x, z, hh=0.0):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    f = lambda a, b: (lambda q: q[0] + q[1] * relief(a, b)[..., None] * U)(base(a / .40, b))
    e = 4e-3
    n = unit_rows(np.cross(f(x + e, z) - f(x - e, z), f(x, z + e) - f(x, z - e)))
    return f(x, z) + n * (np.asarray(hh, float) * np.ones(x.shape))[..., None] * U, n


zlow = lambda s: -.500 + .27 * np.abs(s) ** 2.0
ns_, nt_ = 53, 58
s = np.linspace(-1, 1, ns_); s = np.sign(s) * (.55 * np.abs(s) + .45 * np.abs(s) ** 1.7)
S2, T2_ = np.meshgrid(s, np.linspace(0, 1, nt_))
Z_ = zlow(S2) + (.42 - zlow(S2)) * T2_; X_ = S2 * FW * .40
P, N = on_mask(X_, Z_)
sm = relief(X_, Z_)
i = np.arange(ns_ * nt_).reshape(nt_, ns_)
g = Geo(P.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), mat='metal', sharp=180)
if (g.normals() * N.reshape(-1, 3)).sum() < 0:
    g.f = [q[::-1] for q in g.f]
g.col[:, :3] = gold(np.clip(.46 + .22 * (Z_ + .1) / .4 + 5.5 * sm, .08, 1).ravel())
ax_ = np.abs(X_)
u_ = np.clip((ax_ - .03) / .28, 0, 1)
g.tint('#241038', np.clip(.95 * gs(ax_ - .178, .088) * gs(Z_ - .008 - .16 * (ax_ - .18), .036) + .75 * gs(Z_ - .098 - .070 * np.sin(u_ * 2.0) - .03 * u_, .009) * smoothstep(ax_, .05, .09) * smoothstep(ax_, .34, .27)
                          + .75 * np.exp(-(ax_ / .066) ** 4) * gs(Z_ + .240, .0055), 0, 1).ravel())
g.tint(PL2, (.75 * np.exp(-(ax_ / .058) ** 4) * (gs(Z_ + .222, .012) + gs(Z_ + .259, .013))).ravel().clip(0, .8))
m.add(g, 'head').keep = True
loop = np.array([(-1, z) for z in np.linspace(.36, zlow(1), 12)[:-1]] + [(x, zlow(x)) for x in np.linspace(-1, 1, 36)] + [(1, z) for z in np.linspace(zlow(1), .36, 12)[1:]])
P, N = on_mask(loop[:, 0] * FW * .40, loop[:, 1])
c_ = unit_rows(P - HC) * .6 + N
m.add(cord(P - N * .010 * U + unit_rows(P - HC) * .012 * U, c_, .034 * U, 1, False, None, PL0, 9, 'bone'), 'head')
m.add(cord(P + N * .010 * U, c_, .018 * U, 1, False, None, GOLD3, 8), 'head')
for q in (1, -1):
    for pts, r, cc in (([(.30, -.015), (.335, -.10), (.30, -.20), (.21, -.30), (.13, -.345)], .008, JADE0), ([(.375, .02), (.375, -.08), (.35, -.19), (.27, -.30)], .006, JADE0),
                       ([(.155, -.050), (.150, -.105), (.165, -.165)], .009, JADE1), ([(.03, .19), (.10, .245), (.22, .27), (.33, .235)], .007, JADE0)):
        c = spline(np.array([(a, b, 0) for a, b in pts], float), 6)
        P, N = on_mask(q * c[:, 0], c[:, 1], .003)
        k = np.linspace(0, 1, len(P))
        m.add(cord(P, N, r * U * np.minimum(1, .3 + 5 * np.minimum(k, 1 - k)), .6, False, None, cc, 6, 'bone'), 'head')
    # the eyes: long, narrow, lit
    c, n = on_mask(np.array(q * .180), np.array(.008)); n = unit(n * [1, 1, .3])
    sx = unit(np.cross(UP, n)); su = np.cross(n, sx)
    t = np.linspace(0, 2 * pi, 28, endpoint=False)
    ex = cos(t) * .098; ez = np.where(sin(t) > 0, .72, .9) * sin(t) * .031 * (1 - .40 * cos(t)) + .10 * np.maximum(cos(t), 0) ** 4 * .12
    for k, col, l in ((1.0, '#0c2f22', .020), (.80, '#7dffb4', .029), (.38, '#ffffff', .036)):
        P = c + (np.outer(q * ex * k, sx) + np.outer(ez * k + .20 * ex * k, su)) * U + n * l * U
        g = Geo(np.vstack([P, P.mean(0) + n * .005 * U]), [(i, (i + 1) % 28, 28) for i in range(28)], sharp=180)
        if (g.normals() @ n).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        m.add(g.paint(col).use('bone' if k == 1 else 'glow:' + ('#7dffb4' if k > .5 else '#ffffff')), 'head')
# the head behind it: a cap of dark jade scales; the neck is covered by the gorget
g = rings([h.skull(np.linspace(-pi, pi, 40, endpoint=False), e, -.004 * U) for e in np.linspace(-1.25, 1.45, 20)], True, 180)
g.v[:, 1] += .045 * U * smoothstep(-(g.v[:, 1] - HC[1]), 0, .2 * U)      # it stays behind the mask
m.add(g.grad(JADE0, JADE1, 'z').use('skin').surface('scales', .35, .6), 'head')
m.add(tube([HP['neck'] - UP * .20 * U, HP['neck'] + UP * .05 * U, HC + A(0, .03, -.30) * U], [.23 * U, .185 * U, .20 * U], 24, 4, sharp=180).grad(PL0, PL1, 'z').use('cloth'), bones=['chest', 'neck', 'head'], power=5)
# a tall crescent diadem in one curved piece, fine rays engraved in it, a stone in its middle
a = np.linspace(-1.42, 1.42, 49)
hh = lambda a: .10 + .34 * np.clip(cos(a * 1.05), 0, 1) ** 1.25
rows = []
for k, o in [(k, .018) for k in np.linspace(0, 1, 8)] + [(1.02, 0)] + [(k, -.018) for k in np.linspace(1, 0, 8)]:
    z = .235 + .02 * cos(a) + hh(a) * k
    r = 1 + .05 * k + .06 * k ** 2
    rows.append(HC + np.stack([sin(a) * (.415 * r + o), -cos(a) * (.455 * r + o) + .10 * k * k, z], 1) * U)
g = rings([np.array(r) for r in rows], False, 180) if False else HU.many([Geo(np.vstack(rows), [(i * 49 + j, i * 49 + j + 1, ((i + 1) % len(rows)) * 49 + j + 1, ((i + 1) % len(rows)) * 49 + j) for i in range(len(rows)) for j in range(48)], sharp=180)])
if (g.normals()[49 * 3: 49 * 4] * (g.v[49 * 3: 49 * 4] - HC)).sum() < 0:
    g.f = [x[::-1] for x in g.f]
kv = np.repeat(np.concatenate([np.linspace(0, 1, 8), [1], np.linspace(1, 0, 8)]), 49)
g.col[:, :3] = gold(.35 + .55 * kv)
m.add(kp(g.use('metal')), 'head')
R_ = np.array(rows)
Nd = unit_rows(np.stack([sin(a), -cos(a), 0 * a + .15], 1))
m.add(cord(R_[8], Nd, .022 * U, 1, False, None, EDGE, 8), 'head')
m.add(cord(R_[0] + Nd * .010 * U, Nd, .026 * U, 1, False, None, EDGE, 8), 'head')
m.add(cord(R_[5] + Nd * .004 * U, Nd, .009 * U, 1, False, None, JADE1), 'head')
for j in range(4, 45, 4):
    if j != 24:
        P = R_[1:5, j] + Nd[j] * .004 * U
        m.add(cord(spline(P, 3), Nd[j], .010 * U * np.linspace(1.2, .5, 10), .8, False, None, JADE1 if j % 8 else GOLD3), 'head')
h.jewel((R_[3, 24] + Nd[24] * .012 * U, Nd[24], None), .070, '#2fe08c', EDGE, tall=1.45, bone='head')
for q, n in SIDES:                                                       # long drops at the ears
    p = HC + A(q * .425, -.03, -.05) * U
    h.add(turn([(0, .05), (.055, .045), (.085, .015), (.08, -.03)], 22, 2).aim(p, A(q, -.15, 0), UP).paint(GOLD2).use('metal'), 'head')
    h.add(turn([(0, .0), (.030, -.03), (.052, -.14), (.050, -.20), (.025, -.25), (0, -.26)], 14, 2).move(*(p + A(q * .045, -.02, -.06) * U)).paint('#2fe08c').use('gem'), 'head')

# ---------------------------------------------------------------- hair of ten vipers, in clear pairs of curves
SN, hair = [], []
SNAKES = [   # azimuth, elevation; thickness; path in heads from the middle of the head (his mirror image follows); where the head looks
    (40, 58, .118, [(.17, .02, .40), (.27, -.02, .72), (.52, .04, .98), (.80, .02, .92), (.92, -.14, .70), (.86, -.34, .58)], (.12, -1, -.10)),
    (82, 40, .122, [(.32, .10, .30), (.58, .16, .52), (.92, .18, .46), (1.10, .10, .14), (1.06, -.08, -.14), (1.12, -.32, -.20)], (.25, -1, .22)),
    (112, 22, .125, [(.36, .16, .10), (.58, .22, -.06), (.66, .10, -.42), (.56, -.24, -.70), (.50, -.58, -.90), (.60, -.84, -.98), (.74, -1.02, -.88)], (.45, -1, .35)),
    (142, 34, .125, [(.28, .34, .28), (.52, .64, .46), (.86, .82, .24), (1.02, .84, -.22), (1.18, .76, -.50), (1.42, .62, -.48)], (1, -.45, .30)),
    (166, 40, .125, [(.12, .40, .32), (.20, .78, .48), (.34, 1.10, .20), (.36, 1.20, -.20), (.52, 1.32, -.46), (.78, 1.40, -.42)], (.9, .55, .40))]
for az_, el_, th, pts, look_ in SNAKES:
    for q in (1, -1):
        i = len(SN); SN.append((q * az_, el_, .4))
        k = 1 if q > 0 else 1.045                                          # the two sides are sisters, not copies
        P = HC + np.array(pts) * [q * k, 1, 1 / k] * U
        P = spline(P, 7)
        T = unit_rows(np.gradient(P, axis=0))
        outw = P - (HC + A(0, .10, -.25) * U)
        d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = d_[-1]
        t = np.linspace(0, 1, max(24, int(L / .0210)))
        P = np.stack([np.interp(t * L, d_, P[:, j]) for j in range(3)], 1); outw = np.stack([np.interp(t * L, d_, outw[:, j]) for j in range(3)], 1)
        look_d = unit(np.array(look_) * [q, 1, 1])
        outw = outw * (1 - smoothstep(t, .55, .95))[:, None] + UP * smoothstep(t, .55, .95)[:, None] * U
        r_ = th * U * np.interp(t, (0, .15, .55, .86, 1), (.86, 1, .92, .60, .50))
        g = sweep(P, outw, r_, r_ * .94, 0, 12)
        # a dark back with light diamonds, a pale belly
        up_ = np.concatenate([np.tile(sin(np.linspace(0, 2 * pi, 12, endpoint=False)), len(P)), [0, 0]])
        dia = np.abs((g.t * L / .105) % 1 - .5) * 2
        g.col[:, :3] = ramp([(0, '#efe0a6'), (.22, '#cfe0a0'), (.42, JADE2), (.70, JADE1), (1, JADE0)], np.clip(.5 + .5 * up_, 0, 1))
        g.tint(GOLD2, .9 * smoothstep(dia, .62, .30) * smoothstep(np.abs(g.u), .80, .60) * (up_ > .2))
        g.tint(JADE0, .55 * smoothstep(g.t, .16, .0))
        b = m.chain(f'snake{i}_', [P[0], P[len(P) * 2 // 5], P[len(P) * 7 // 10], P[-1] + look_d * .05], 'head')
        hair.append(b)
        j1, j2 = .40, .70
        w1, w2, w3 = smoothstep(g.t, .02, .16), smoothstep(g.t, j1 - .10, j1 + .10), smoothstep(g.t, j2 - .10, j2 + .10)
        g.w = ('map', {'head': 1 - w1, b[0]: w1 * (1 - w2), b[1]: w2 * (1 - w3), b[2]: w3}, 0)
        m.add(kp(g.use('skin').surface('scales', .42, .25)))
        for g in viper(P[-1] + look_d * .058 * U * 1.3, look_d, UP + look_d * .1, .092 * U):
            m.add(g, b[2]).keep = getattr(g, 'keep', False)
        c = int(len(P) * .80)
        m.add(ring(r_[c] * 1.08, .016 * U, 20, 7, sharp=180).aim(P[c], P[c + 1] - P[c - 1], UP + A(.1, .2, 0)).paint(GOLD2).use('metal'), b[2])
TWIGS = []                                                               # a few young ones between them, each on a single bone
for th, pts, look_ in ((.078, [(.22, .06, .38), (.38, .04, .64), (.62, -.04, .68), (.72, -.22, .50)], (.3, -1, 0)),
                       (.078, [(.36, .14, .18), (.62, .26, .20), (.84, .16, -.06), (.80, -.06, -.28), (.90, -.26, -.32)], (.4, -1, .1)),
                       (.080, [(.20, .38, .34), (.40, .64, .64), (.72, .78, .64), (.92, .72, .38)], (.8, .2, -.2))):
    for q in (1, -1):
        P = spline(HC + np.array(pts) * [q, 1, 1] * U, 5)
        t = np.linspace(0, 1, len(P)); look_d = unit(np.array(look_) * [q, 1, 1])
        r_ = th * U * np.interp(t, (0, .2, .8, 1), (.9, 1, .66, .5))
        g = sweep(P, P - (HC + A(0, .1, -.2) * U), r_, r_ * .94, 0, 10)
        up_ = np.concatenate([np.tile(sin(np.linspace(0, 2 * pi, 10, endpoint=False)), len(P)), [0, 0]])
        g.col[:, :3] = ramp([(0, '#efe0a6'), (.3, JADE2), (.65, JADE1), (1, JADE0)], np.clip(.5 + .5 * up_, 0, 1))
        b = m.bone(f'twig{len(TWIGS)}', P[0], P[-1], 'head'); TWIGS.append(b)
        w1 = smoothstep(g.t, .02, .45); g.w = ('map', {'head': 1 - w1, b: w1}, 0)
        m.add(kp(g.use('skin').surface('scales', .36, .25)))
        for g in viper(P[-1] + look_d * .05 * U, look_d, UP, .064 * U):
            m.add(g, b)
for j in range(9):                                                       # a row of golden leaves closes the crown behind the diadem
    a = pi + (j - 4) * .42
    p = HC + A(sin(a) * .36, -cos(a) * .42 + .02, .38) * U
    n = unit(A(sin(a), -cos(a), .55))
    m.add(tone(petal(p, unit(A(sin(a) * .35, -cos(a) * .35, 1)), n, .22 * U, .17 * U, 26, bud(9, .7, .8, .4), .024 * U, -.15, 10, 0, .01 * U), [(0, GOLD0), (.5, GOLD1), (1, GOLD3)], None, EDGE, .18).use('metal'), 'head')
wear()

# what follows is drawn round an outstretched arm at the old scale, then grown and brought to the hanging hand
KU, UC = 1.17, A(0, 0, 1.13)
grow = lambda p: UC + (np.asarray(p, float) - UC) * KU
WR = UC + (WRL + GRIP - UC) / KU - A(.112, 0, -.020)
b_ = np.linspace(0, 2 * pi, 16, endpoint=False)
FIRST_PART, OLD_BONES = len(m.parts), set(m.bones)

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
g = lathe([(.388, .010), (.37, .024), (.25, .032), (.12, .037), (0, .039)], 40, 1, 180)
m.add(kp(back(g.grad(PUR2, PUR1, 'z')).use('cloth')), 'shield')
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
g = tube(np.stack([np.full(25, NK[0]), np.full(25, G[1]), G[2] + zz], 1), .0062, 6, 1)
k = np.abs(g.v[:, 2] - G[2]) / (TIPZ - .03)
k = np.clip(k, 0, 1)
g.w = ('map', {'nock': 1 - k, 'limbU': k * (g.v[:, 2] > G[2]), 'limbD': k * (g.v[:, 2] <= G[2])}, 0)
g.keep = True
m.add(g.paint('#d8ffe8').use('glow:#b9f5cf'))

# Grow what was drawn small; the bow goes from the outstretched arm to the hanging hand.
BOWB = ('bow', 'limbU', 'limbD', 'nock')
for n, (a, t, q) in list(m.bones.items()):
    if n not in OLD_BONES:
        a, t = grow(a), grow(t)
        m.bones[n] = (to_hand(a), to_hand(t), q) if n in BOWB else (a, t, q)
for g in m.parts[FIRST_PART:]:
    if 'shield' in g.w[1]:
        g.v = SC + (g.v - SC) * .78
        g.keep = g.mat in ('metal', 'cloth') and len(g.v) > 900
    g.v = grow(g.v)
    if any(n in BOWB for n in g.w[1]):
        g.v = to_hand(g.v)
NKT, SC = grow(NK), grow(SC)
NK = NKT
for b in BOWB:
    R0[b] = R0['hand.L']


# ---------------------------------------------------------------- stance

# All poses speak of arms held out sideways; the figure rests with hanging arms. Both meet here.
_stance0, _clip0 = m.stance, m.clip
mat3 = lambda r: np.array(Euler([math.radians(v) for v in r], 'XYZ').to_matrix())
ang3 = lambda M: tuple(math.degrees(v) for v in Matrix(M.tolist()).to_euler('XYZ'))


def _turned(pose, stance):
    out = {}
    for b in list(pose) + ([b for b in R0 if b not in pose] if stance else []):
        k = pose.get(b, (0, 0, 0)); k = dict(k) if isinstance(k, dict) else dict(rot=k)
        Rp = R0.get(m.bones[b][2], np.eye(3)); Rb = R0.get(b, np.eye(3)) if stance else Rp
        if b in R0:
            k['rot'] = ang3(Rp.T @ mat3(k.get('rot', (0, 0, 0))) @ Rb)
            if 'loc' in k:
                k['loc'] = tuple(Rp.T @ np.asarray(k['loc'], float))
        out[b] = k
    return out


m.stance = lambda pose: _stance0(_turned(pose, True))
m.clip = lambda name, L, keys, **kw: _clip0(name, L, {f: _turned(p, False) for f, p in keys.items()}, **kw)

STANCE = {
    'hips': (-4, 0, -10), 'chest': (4, 0, -8), 'neck': (0, 0, 0), 'head': (-10, 0, 14),
    'arm1.L': (0, 38, -30), 'arm2.L': (0, -22, -26), 'hand.L': (0, 0, 0), 'bow': (0, -14, 0),
    'arm1.R': (0, -66, -8), 'arm2.R': (0, 4, 52), 'hand.R': (0, 0, 0), 'shield': (0, 0, 0),
}
rot_of = lambda b: STANCE[b]['rot'] if isinstance(STANCE.get(b), dict) else STANCE.get(b, (0, 0, 0))
quat = lambda r: Euler([math.radians(v) for v in r], 'XYZ').to_quaternion()
m.stance(STANCE)
m.ik('hand.R', ('arm1.R', 'arm2.R', 'hand.R'), follow='nock', at=tuple(to_hand(NK + (R0['hand.R'] @ (h.grip[-1][0] - HP['wrist'] * [-1, 1, 1])) * [1, 1, -1])))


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
        d[hair[i][0]] = (up - k * 10, -s * k * 8, -s * k * turn * .16)       # they lean towards the target and leave her face free
        d[hair[i][1]] = (-k * 20, -s * k * 4, -s * k * turn * .10)
        d[hair[i][2]] = (k * 8, 0, -s * k * (6 if not back else 16))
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
        for i, b in enumerate(TWIGS):
            wx, wy, wz = vt[max(f - 2, 0)] * e
            d[b] = (cl(-wy * 200 + wz * 120, 16) + fl * 5 * math.sin(ph + 1.9 * i), cl(wx * 200, 16) + fl * 4 * math.sin(ph + 2.7 * i + 1), cl(-vr[f][2] * e * 260, 20) + fl * 4 * math.sin(2 * ph + i))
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
for n in ('fx_nocked', 'fx_draw'):
    a, t, q = m.bones[n]
    m.bones[n] = (to_hand(a), to_hand(t), q); R0[n] = R0['hand.L']
for g in m.parts[first:]:
    g.v = to_hand(g.v)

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
    45: {'hips': dict(loc=(0, .010, -.028), rot=(2, 0, 0)), 'chest': (2, 0, -2), 'head': (2, 0, -6), **arms((-35, 31, 25, 27), (-63, -5, 7, 56)), **look(.18)},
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
    return {'orbit': dict(rot=(0, 0, -a)), 'shield': dict(loc=(0, out * (1 + .55 * min(1, max(0, (a - 20) / 100))), up), rot=(tilt, spin, 0), scale=1 + .36 * min(1, max(0, (a - 20) / 100)))}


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

m.budget = 120000


def thin(g, ratio):
    """Fewer triangles for a dense part, the form kept (Blender's edge collapse); colour and weights come from the nearest old point."""
    import bpy
    from mathutils.kdtree import KDTree
    me = bpy.data.meshes.new('thin')
    me.from_pydata([tuple(map(float, v)) for v in g.v], [], [list(map(int, f)) for f in g.f])
    ob = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio
    out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V, F_ = np.array([v.co[:] for v in out.vertices]), [tuple(p.vertices) for p in out.polygons]
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    kd = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        kd.insert(v, i)
    kd.balance()
    N, M = g.normals(), Geo(V, F_).normals()
    near = []
    for v, n in zip(V, M):                                                # the nearest point of the same side: thin cloth has two colours
        c = kd.find_n(v, 10)
        near.append(min(c, key=lambda x: x[2] + .06 * (1 - float(N[x[1]] @ n)))[1])
    near = np.array(near)
    g.p0 = g._p0()[near] + (V - g.v[near])
    g.v, g.f, g.col = V, F_, g.col[near]
    if g.w[0] == 'map':
        g.w = ('map', {b: np.asarray(w)[near] for b, w in g.w[1].items()}, 0)


def dress():
    """One measure of triangles for all dense parts, so that nothing looks coarser than its neighbour."""
    count = lambda g: sum(len(f) - 2 for f in g.f)
    for g in m.parts:                                                     # light needs few points
        g.sharp = 180                                                     # every form here is already round: one smooth skin each
        if any(x.startswith('fx') for x in g.w[1]) and count(g) > 150:
            thin(g, .5)
    free = [g for g in m.parts if not (g.fx or getattr(g, 'keep', False) or any(x.startswith('fx') for x in g.w[1]) or count(g) < 170)]
    rest, most = sum(count(g) for g in m.parts) - sum(count(g) for g in free), sum(count(g) for g in free)
    share = lambda g: 1.1 if count(g) > 2600 and 'hand.L' in g.w[1] else .45 if count(g) > 2600 else .75 if count(g) > 1300 else 1.0 if count(g) > 420 else 1.6
    a, b = 0, 1
    for _ in range(30):
        r = (a + b) / 2
        a, b = (a, r) if rest + sum(count(g) * min(1, r * share(g)) for g in free) > m.budget - 1200 else (r, b)
    print('thin', round(r, 2), 'fixed', rest, 'free', most)
    for g in free:
        if r * share(g) < 1:
            thin(g, r * share(g))


CARD = dict(clip='idle', frame=0, yaw=4, pitch=-3, zoom=1.16)

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    dress()
    if 'sizes' in args:
        D = {}
        for g in m.parts:
            b = max(g.w[1], key=lambda x: np.max(g.w[1][x])) if g.w[0] == 'map' else list(g.w[1])[0]
            D[b[:5]] = D.get(b[:5], 0) + sum(len(f) - 2 for f in g.f)
        print(sorted(D.items(), key=lambda x: -x[1]))
    elif args and args[0].endswith('.png'):
        m.U, m.H, m._dress, m._forms = U, 2.4, lambda: None, []
        clip, *fr = args[1:] or ['']
        V = dict(body=(('body', 20, 3), ('body', -135, 58), ('body', 45, 58), ('body', 160, 8)), close=(('head', 20, 2), ('head', 80, 6), (tuple(HP['chest'] + UP * .10), .75), ('head', 170, 15)))
        V['close'] = (V['close'][0], V['close'][1], ((HP['chest'] + UP * .05, .85), 20, 4), V['close'][3])
        v = V.get(clip, V['body'])
        HU.Human.preview(m, args[0], [('body', 35, 12)] * len(fr) if fr else v, None if clip in V else clip, [int(x) for x in fr] or 0, size=520 if fr else 760)
    else:
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao_tint='#2a1c40', ao=0 if '--draft' in sys.argv else .45, soft=1)

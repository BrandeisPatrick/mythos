"""Ozymar, Sandglass Djinn: a calm golden mask over a turquoise torso that runs out as sand through an hourglass.

His collar is a sundial with 24 enamel tiles, and his tall headdress stands in it like the pointer. All motion is written as
functions of time (see `pose`) and keyed on every frame: arms are solved to hand targets, tablets fly between slots.
Solid sand effects are modelled small, far from the body, and scaled up by their bone, to save texture space.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

ACCENT = '#2fe6d6'
GLOW = 'glow:' + ACCENT
GOLD0, GOLD1, GOLD2 = '#b8741a', '#f2b632', '#ffe48a'
TEAL0, TEAL1, TEAL2 = '#33197a', '#6f3fc0', '#b48cf0'      # his skin and enamel: the violet of the Magician deck
ENAM0, ENAM1 = '#4c2496', '#8d55de'
IVORY0, IVORY1 = '#f0cd92', '#fff6e0'
SAND0, SAND1, SAND2 = '#c8701e', '#ffcb62', '#fff6c8'
DEEP, LIT, WHITE = '#1d0e48', '#8ffff0', '#ffffff'

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
TAU = 2 * math.pi


class Ozymar(Monster):
    def add(s, geo, *a, **kw):
        if geo.surf is None:  # polished everywhere: no default scrollwork, facets or cloth folds
            geo.surface('metal' if geo.mat == 'metal' else 'smooth', 1.5 if geo.mat == 'metal' else 1, .5)
        return super().add(geo, *a, **kw)

    def _textures(s, *a, **kw):
        """The glass and the other effects must not darken the sand while its shading is baked."""
        fx = [o for o in bpy.data.objects if o.name.endswith('_fx')]
        for o in fx:
            o.hide_render = True
        super()._textures(*a, **kw)
        for o in fx:
            o.hide_render = False

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Ozymar('ozymar', 'Ozymar, Sandglass Djinn', deck='Magician', attribute='EARTH', type='Spellcaster', level=5,
           atk=2200, defense=1900, accent=ACCENT, range='ranged',
           lore='He was granted one hour to live and has not yet permitted it to end. '
                'Those who ask him the time are given exactly as much as remains to them.')


def put(g, wmap):
    """Add a part with its own weights: {bone: array}."""
    g = g.copy()
    g.w, g.fx = ('map', wmap, 0), g.mat == 'fx'
    m.parts.append(g)


# ---------------------------------------------------------------- shapes

def grid(P, us, vs, wrap=False, out=None):
    """Surface P(u, v) -> points, on a grid. out: a point inside; faces are turned away from it."""
    us, vs = np.asarray(us, float), np.asarray(vs, float)
    U, V = np.meshgrid(us, vs, indexing='ij')
    p = np.asarray(P(U, V), float)
    n, k = len(us), len(vs)
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1)
         for i in range(n if wrap else n - 1) for j in range(k - 1)]
    g = Geo(p.reshape(-1, 3), f, sharp=50)
    g.uv = np.stack([U.ravel(), V.ravel()], 1)
    if out is not None:
        face(g, out)
    return g


def face(g, out):
    c = np.asarray(out, float)
    q = g.v[[list(x[:3]) for x in g.f]]
    if np.sum(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) - c)) < 0:
        g.f = [x[::-1] for x in g.f]
    return g


def nrm(P, u, v, out, e=1e-3):
    a, b = P(u + e, v) - P(u - e, v), P(u, v + e) - P(u, v - e)
    n = np.cross(a, b)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return n * np.where(np.sum(n * (P(u, v) - np.asarray(out, float)), -1, keepdims=True) < 0, -1, 1)


def tile(P, u0, u1, v0, v1, h, out, nu=6, nv=4, eu=.02, ev=.02, sink=.004):
    """An enamel tile that lies on P, raised by h, with a crisp shoulder."""
    us = np.concatenate([[u0, u0], np.linspace(u0 + eu, u1 - eu, nu), [u1, u1]])
    vs = np.concatenate([[v0, v0], np.linspace(v0 + ev, v1 - ev, nv), [v1, v1]])
    hu, hv = np.r_[-sink, h * .7, np.full(nu, h), h * .7, -sink], np.r_[-sink, h * .7, np.full(nv, h), h * .7, -sink]
    H = np.minimum(hu[:, None], hv[None, :])
    return grid(lambda U, V: P(U, V) + nrm(P, U, V, out) * H[..., None], us, vs, out=out)


def inlay(P, uv, r, out, sides=6, res=1, lift=0.0, **kw):
    """A round cord half sunk into P along the (u, v) path."""
    uv = spline(uv, res) if res > 1 else np.asarray(uv, float)
    p = P(uv[:, 0], uv[:, 1])
    if lift:
        p = p + nrm(P, uv[:, 0], uv[:, 1], out) * lift
    return tube(p, r, sides=sides, res=1, sharp=180, **kw)


def gold(g, lo=None, hi=None, a=GOLD0, b=GOLD2):
    """Three step gold from below to above."""
    z = g.v[:, 2]
    lo, hi = z.min() if lo is None else lo, z.max() if hi is None else hi
    t = np.clip((z - lo) / max(hi - lo, 1e-6), 0, 1)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(a, GOLD1, smoothstep(t * 2)), mix(GOLD1, b, smoothstep(t * 2 - 1)))
    return g.use('metal')


def join(gs):
    """Join many parts of one material in one go."""
    gs, v, f, c, p, n = [g for g in gs], [], [], [], [], 0
    for g in gs:
        v.append(g.v); c.append(g.col); p.append(g._p0())
        f += [tuple(i + n for i in q) for q in g.f]
        n += len(g.v)
    o = Geo(np.vstack(v), f, np.vstack(c), gs[0].mat, gs[0].sharp)
    o.p0, o.surf = np.vstack(p), gs[0].surf
    return o


def lerp1(xs, ys):
    """Smooth profile through the points."""
    q = spline(np.stack([xs, ys], 1), 12)
    return lambda x: np.interp(x, q[:, 0], q[:, 1])


# ---------------------------------------------------------------- skeleton

ZC, HH, RR = .62, .52, .58              # hourglass: centre height, half height, ring radius
WAIST = 1.22
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, WAIST), (0, 0, 1.38), 'root')
m.bone('spine', (0, 0, 1.38), (0, 0, 1.52), 'hips')
m.bone('chest', (0, 0, 1.52), (0, 0, 1.86), 'spine')
m.bone('neck', (0, .01, 1.88), (0, 0, 1.97), 'chest')
m.bone('head', (0, 0, 1.97), (0, 0, 2.3), 'neck')
SH = A(.355, 0, 1.71)
EL = SH + .32 * unit((.93, .10, -.34))
WR = EL + .31 * unit((.93, -.22, -.30))
m.bone('arm1.L', SH, EL, 'chest')
m.bone('arm2.L', EL, WR, 'arm1.L')
HD = unit(WR - EL)                       # hand: fingers along HD, palm towards HN, thumb towards HT
HN = unit(A(0, 0, -1) - HD * (-HD[2]))
HT = np.cross(HD, HN) * -1
if HT[1] > 0:
    HT = -HT
hp = lambda a, t, n=0: WR + HD * a + HT * t + HN * n
m.bone('hand.L', WR, hp(.09, 0), 'arm2.L')
FING = [(.094, .042, .040, .034, .0132), (.100, .0142, .046, .038, .0136), (.096, -.0142, .042, .036, .0132), (.086, -.042, .033, .029, .0122)]
for i, (a, t, l1, l2, r) in enumerate(FING):
    p0, p1, p2 = hp(a, t), hp(a + l1, t * 1.2, .004), hp(a + l1 + l2, t * 1.32, .012)
    m.bone(f'f{i}a.L', p0, p1, 'hand.L')
    m.bone(f'f{i}b.L', p1, p2, f'f{i}a.L')
m.bone('tha.L', hp(.028, .036, .006), hp(.062, .068, .016), 'hand.L')
m.bone('thb.L', hp(.062, .068, .016), hp(.098, .080, .024), 'tha.L')
STREAM = [A(.17, .19, 1.70), A(.27, .36, 1.60), A(.38, .50, 1.42), A(.49, .58, 1.20), A(.58, .60, .97), A(.68, .66, .78)]
stream = m.chain('str', STREAM, 'chest', '.L')
m.mirror_bones()
m.bone('frame', (0, 0, ZC), (0, 0, ZC + .3), 'root')
m.bone('fx_glass', (0, 0, ZC), (0, 0, ZC + .2), 'frame')
m.bone('sandw', (0, 0, WAIST), (0, 0, WAIST + .1), 'root')
m.bone('sandn', (0, 0, ZC), (0, 0, ZC + .1), 'root')
m.bone('sandb', (0, 0, ZC), (0, 0, ZC + .1), 'root')
RAD, TZ = 1.24, 1.34
tabq = lambda az, tilt=-18, roll=0: (Quaternion((0, 0, 1), math.radians(az)) @ Quaternion((1, 0, 0), math.radians(tilt))
                                     @ Quaternion((0, 1, 0), math.radians(roll)))
TAB0 = []
for i in range(3):
    q = tabq(60 + 120 * i)
    c = Quaternion((0, 0, 1), math.radians(60 + 120 * i)) @ Vector((0, -RAD, TZ))
    TAB0.append((A(*c), q))
    m.bone(f'tab{i}', c, A(*c) + A(0, 0, .2), 'root')

def tones(g, dark, mid, light, x):
    """Three flowing tones by a value 0..1: deep in the folds, light on their backs."""
    x = np.asarray(x, float)
    g.col[:, :3] = np.where((x < .5)[:, None], mix(dark, mid, smoothstep(x, 0, .5)), mix(mid, light, smoothstep(x, .5, 1)))
    return g


def rim(P, u, v, r, out, sides=10, closed=True):
    """A rolled gold edge along v on the surface P, all the way round or from end to end."""
    p = P(u, np.full(len(u), v))
    if closed:
        p = np.vstack([p, p[:2]])
    g = tube(p, r, sides=sides, res=1, sharp=180, cap='none' if closed else 'round')
    n = g.normals()
    return tones(g, GOLD0, GOLD1, GOLD2, .5 + .5 * n[:, 2]).use('metal')


def pebble(w, d, h, seg=16, rings=8, e=.6):
    """A block worn round: no edge anywhere."""
    g = ball(1, seg, rings)
    g.v = np.sign(g.v) * np.abs(g.v) ** e * A(w, d, h) / 2
    return g


# ---------------------------------------------------------------- torso and arms

parts = [tube([(0, 0, 1.18), (0, 0, 1.32), (0, -.005, 1.45), (0, -.005, 1.58), (0, .0, 1.70), (0, .01, 1.80), (0, .01, 1.89), (0, 0, 2.02)],
              [(.158, .118), (.160, .122), (.212, .146), (.278, .172), (.300, .172), (.20, .13), (.092, .09), (.078, .08)], sides=40, res=6)]
for q in (1, -1):
    parts.append(ball((.145, .070, .098), 28, 16).rot(0, q * -8, q * 10).move(q * .128, -.118, 1.635))        # chest
    parts.append(ball((.125, .06, .13), 24, 14).rot(0, q * 12, 0).move(q * .150, .118, 1.66))                  # shoulder blade
    for z, w in ((1.49, .052), (1.405, .050), (1.325, .046)):
        parts.append(ball((w, .030, .040), 20, 12).move(q * .052, -.120 - (z - 1.32) * .10, z))
    f = A(q, 1, 1)
    parts.append(ball((.112, .112, .108), 28, 16).move(*(SH + A(.005, 0, -.005)) * f))
    parts.append(tube([SH * f, (SH * .55 + EL * .45) * f, EL * f, (EL * .7 + WR * .3) * f, (EL * .25 + WR * .75) * f, (WR + HD * .02) * f],
                      [.100, .094, .064, .074, .052, .040], sides=24, res=6))
body = fuse(parts, voxel=.0265, smooth=4, tris=4800)
z, x = body.v[:, 2], np.abs(body.v[:, 0])
body.col[:, :3] = mix(TEAL0, TEAL1, smoothstep(z, 1.22, 1.62))
n = body.normals()
body.tint(TEAL2, smoothstep(n[:, 2] - n[:, 1] * .55, .15, 1.1) * .55)
body.tint(TEAL0, smoothstep(-n[:, 2], .1, .9) * .4).tint(ENAM1, .30 + .25 * smoothstep(z, 1.62, 1.38))
body.use('skin').surface('smooth')
ad = unit(EL - SH)


def arm_w(v):
    """Weights of torso and arms by region, so that the ribs never follow the arms."""
    w, z = {}, v[:, 2]
    sp, ch = smoothstep(z, 1.33, 1.43), smoothstep(z, 1.47, 1.58)
    nk = smoothstep(z, 1.87, 1.95) * (np.abs(v[:, 0]) < .14)
    left = np.ones(len(v))
    for q, s in ((1, '.L'), (-1, '.R')):
        p = v * A(q, 1, 1)
        a = smoothstep((p - SH) @ ad, -.005, .115)
        e = smoothstep((p - EL) @ unit(unit(EL - SH) + unit(WR - EL)), -.055, .055)
        h = smoothstep((p - WR) @ HD, -.03, .02)
        w['arm1' + s], w['arm2' + s], w['hand' + s] = a * (1 - e), a * e * (1 - h), a * e * h
        left = left - a
    w['hips'], w['spine'] = left * (1 - sp), left * sp * (1 - ch)
    w['chest'], w['neck'] = left * ch * (1 - nk), left * ch * nk
    return w


put(body, arm_w(body.v))

# Back panel: a tabard of gold and enamel that hangs from the collar, so that the battle camera sees it.
BKY = lerp1([0, .25, .6, 1], [.262, .285, .276, .262])
BKW = lerp1([0, .25, .55, .8, .93, 1], [.120, .140, .150, .120, .070, .012])


def back_at(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    x, z = u * BKW(v), 1.72 - .49 * v
    return np.stack([x, BKY(v) - 1.6 * x ** 2, z], -1)


BKO = (0, -.4, 1.53)
g = tile(back_at, -1, 1, 0, 1, .010, BKO, 7, 14, .06, .015, sink=.018)
put(gold(g).use('metal', 60), arm_w(g.v))
inb = lambda U, V: back_at(U * .84, .055 + V * .86)
g = grid(lambda U, V: inb(U, V) + A(0, 1, 0) * (.012 + .016 * (np.sin((U + 1) * np.pi / 2) * np.sin(np.clip(V, 0, 1) * np.pi)) ** .5)[..., None], np.linspace(-1, 1, 13), np.linspace(0, 1, 17), out=BKO)
g.sharp = 180
u, v = g.uv[:, 0], g.uv[:, 1]
tones(g, ENAM0, ENAM1, '#c9a6ff', .30 + .40 * (1 - v) + .30 * np.sin(v * 13 - np.abs(u) * 3.2))         # chevrons of light run down the spine
put(g.use('gem'), arm_w(g.v))
c = back_at(0., .60) + A(0, .020, 0)
g = gold(ball((.036, .018, .036), 18, 10).move(*c))
put(g, arm_w(g.v))
g = ball((.022, .016, .022), 14, 8).move(*(c + A(0, .012, 0))).paint(ACCENT).use(GLOW)
put(g, arm_w(g.v))

# Hands: one smooth skin, bent by finger bones.
hand = [ball((.050, .044, .021), 20, 12).aim(hp(.05, 0), HN, HT),
        tube([hp(-.03, 0), hp(.01, 0), hp(.05, .002), hp(.092, 0)], [(.030, .026), (.034, .023), (.046, .020), (.046, .015)], sides=18, up=HN)]
for i, (a, t, l1, l2, r) in enumerate(FING):
    hand.append(tube([hp(a - .02, t * .95), hp(a, t), hp(a + l1, t * 1.2, .004), hp(a + l1 + l2, t * 1.32, .012)], [r, r * 1.04, r * .96, r * .72], sides=12))
hand.append(tube([hp(.012, .018, .004), hp(.028, .036, .006), hp(.062, .068, .016), hp(.098, .080, .024)], [.018, .019, .0155, .011], sides=12))
hand = fuse(hand, voxel=.007, smooth=2, tris=2500).use('skin').surface('smooth')
hand.paint(TEAL1).tint(TEAL2, smoothstep((hand.v - WR) @ HD, .05, .19) * .8)
m.add(hand, bones=['hand.L', 'tha.L', 'thb.L'] + [f'f{i}{k}.L' for i in range(4) for k in 'ab'], power=7, mirror=True)

# Cuffs: a wide polished bell with an enamel band; a plain ring on the upper arm.
def cuff(prof, at, d, c=GOLD1, mat='metal', seg=36, res=1):
    return lathe(prof, seg, res=res, sharp=45).aim(at, d)


fore = unit(WR - EL)
CP = lerp1([0, .25, .6, 1], [.082, .080, .092, .118])
prof = [(CP(t), .20 * t) for t in np.linspace(0, 1, 12)]
bell = [(.060, .0), (.088, -.006), (.092, .006), (.088, .018)] + [(r, z + .02) for r, z in prof[1:9]] + \
       [(.112, .182), (.124, .190), (.130, .204), (.126, .218), (.112, .220), (.092, .19), (.062, .14)]
g = lathe(bell, 32, sharp=180)
gold(g)
m.add(g.aim(EL + fore * .115, fore), 'arm2.L', mirror=True)
cp = lambda U, V: np.stack([CP(V) * np.sin(U), -CP(V) * np.cos(U), .02 + .20 * V], -1)
g = grid(lambda U, V: cp(U, V) + nrm(cp, U, V, (0, 0, .1)) * (.012 * np.sin(np.clip((V - .16) / .60, 0, 1) * np.pi) ** .5)[..., None], np.linspace(0, TAU, 32, endpoint=False), np.linspace(.16, .76, 9), True, (0, 0, .1))
g.sharp = 180
tones(g, ENAM0, ENAM1, '#c9a6ff', .5 + .5 * np.sin(g.uv[:, 0] * 3 + g.uv[:, 1] * 9))        # a lighter tone winds round it
g.use('gem')
m.add(g.aim(EL + fore * .115, fore), 'arm2.L', mirror=True)
g = gold(lathe([(.080, -.036), (.098, -.036), (.110, -.024), (.114, 0), (.110, .024), (.098, .036), (.080, .036)], 32, res=2, sharp=180))
m.add(g.aim(SH + ad * .205, ad), 'arm1.L', mirror=True)

# ---------------------------------------------------------------- collar: a sundial

RX, RYF, RYB = lerp1([0, .5, 1], [.105, .30, .475]), lerp1([0, .5, 1], [.105, .225, .345]), lerp1([0, .5, 1], [.105, .21, .315])


def col_at(ph, t):
    """ph: 0 in front, grows towards his left. t: 0 at the neck, 1 at the edge."""
    ph, t = np.broadcast_arrays(np.asarray(ph, float), np.asarray(t, float))
    c, s = np.cos(ph), np.sin(ph)
    f, b = np.maximum(c, 0) ** 2, np.maximum(-c, 0) ** 2
    ry = RYF(t) * (c > 0) + RYB(t) * (c <= 0)
    drop = .125 + .125 * f + .07 * b
    return np.stack([RX(t) * s, -ry * c + .008, 1.945 - drop * t ** 1.45 - .012 * np.sin(np.pi * t)], -1)


CO = (0, 0, 1.55)
def col2(ph, t):
    """The collar as one shell: two swelling enamel bands, and an edge that waves softly twelve times."""
    ph, t = np.broadcast_arrays(np.asarray(ph, float), np.asarray(t, float))
    p = col_at(ph, np.clip(t, 0, 1))
    k = smoothstep(t, .55, 1) * np.cos(12 * ph)
    e = np.stack([np.sin(ph), -np.cos(ph), 0 * ph], -1)
    swell = .016 * np.sin(np.clip((t - .10) / .38, 0, 1) * np.pi) ** .7 + .018 * np.sin(np.clip((t - .54) / .44, 0, 1) * np.pi) ** .7
    return p + e * (.022 * k)[..., None] + A(0, 0, 1) * (swell - .012 * k)[..., None]


ph = np.linspace(0, TAU, 96, endpoint=False)
g = grid(col2, ph, np.linspace(0, .51, 10), True, CO)
g.sharp = 180
ray = .5 + .5 * np.cos(24 * g.uv[:, 0])                                   # rays of the dial: a tone, not a groove
tones(g, ENAM0, ENAM1, '#b88af2', .22 + .45 * g.uv[:, 1] / .5 + .25 * ray)
m.add(g.use('gem'), 'chest')
g = grid(col2, ph, np.linspace(.53, 1, 11), True, CO)
g.sharp = 180
t = g.uv[:, 1]
tones(g, ENAM0, ENAM1, IVORY1, .30 + .70 * smoothstep(np.cos(12 * g.uv[:, 0]) * .5 + .5, .35, .95) * np.sin(np.clip((t - .53) / .47, 0, 1) * np.pi) ** .6)
m.add(g.use('gem'), 'chest')
g = grid(lambda U, V: col2(U, V) - A(0, 0, 1) * (.020 + 0 * V)[..., None], ph, [1.0, .5, 0], True, (0, 0, 3))
g.sharp = 180
m.add(g.paint(ENAM0).use('gem'), 'chest')
m.add(rim(col2, ph, .52, .015, CO, 8), 'chest')
m.add(rim(col2, ph, 1.0, .021, CO, 10), 'chest')
ds = []
for i in range(12):                                                       # hour stones: domes in a low gold setting
    a = TAU * i / 12
    p, n = col2(np.float64(a), np.float64(.76)), nrm(col2, np.float64(a), np.float64(.76), CO)
    k = 1.35 if i % 3 == 0 else 1
    ds.append(lathe([(0, .020), (.008, .019), (.0145, .013), (.0165, .004), (.021, .006), (.024, .001), (.022, -.006)], 14, sharp=180).scale(k).aim(p, n))
m.add(gold(join(ds)).paint(GOLD1).use('metal', 180), 'chest')
m.add(gold(ring(.102, .019, 36, 10, sharp=180).scale(1, 1, 1.2).move(0, .006, 1.955)), 'chest')
m.add(gold(ring(.093, .014, 32, 8, sharp=180).move(0, .006, 1.988)), 'neck')

# Pendant: a small sandglass on the breast bone.
pc = A(0, -.262, 1.60)
g = lathe([(0, -.075), (.040, -.075), (.046, -.066), (.040, -.058), (.032, -.054)], 24, sharp=180)
h = lathe([(.032, .054), (.040, .058), (.046, .066), (.040, .075), (0, .075)], 24, sharp=180)
m.add(gold(join([g, h, gold(ring(.018, .008, 20, 8))])).move(*pc), 'chest')
m.add(lathe([(0, -.056), (.032, -.054), (.030, -.03), (.010, 0), (.030, .03), (.032, .054), (0, .056)], 24, res=3, sharp=180).paint(ACCENT).tint(LIT, lambda v, n: smoothstep(v[:, 2], -.05, .05)).move(*pc).use(GLOW), 'chest')
m.add(gold(tube([pc + A(q * .028, .004, .07) for q in (1,)] + [A(.06, -.275, 1.72)], .009, sides=8)), 'chest', mirror=True)

# ---------------------------------------------------------------- belt

BX, BY = lerp1([0, .5, 1], [.205, .186, .176]), lerp1([0, .5, 1], [.170, .152, .140])
belt_at = lambda U, V: np.stack([BX(V) * np.sin(U), -BY(V) * np.cos(U), 1.205 + .125 * V + .030 * np.cos(U) ** 2 * (V - .5)], -1)
BO = (0, 0, 1.26)
bph = np.linspace(0, TAU, 60, endpoint=False)
bh = lambda t: .016 * np.sqrt(np.clip(1 - (np.minimum(np.abs(t - .09), np.abs(t - .91)) / .115) ** 2, 0, 1))
g = grid(lambda U, V: belt_at(U, V) + nrm(belt_at, U, V, BO) * bh(V)[..., None], bph, [0, .04, .09, .14, .18, .205, .795, .82, .86, .91, .96, 1.0], True, BO)
e0 = grid(lambda U, V: belt_at(U, 0 * U) * (1 - A(1, 1, 0) * V[..., None]) + nrm(belt_at, U, 0 * U, BO) * (.012 * (1 - V))[..., None], bph, [0, .25], True, (0, 0, 2))
e1 = grid(lambda U, V: belt_at(U, 0 * U + 1) * (1 - A(1, 1, 0) * V[..., None]) + nrm(belt_at, U, 0 * U + 1, BO) * (.012 * (1 - V))[..., None], bph, [0, .25], True, (0, 0, 0))
m.add(gold(join([g, e0, e1])).use('metal', 180), 'hips')
g = grid(lambda U, V: belt_at(U, V) + nrm(belt_at, U, V, BO) * (.016 * np.sin(np.clip((V - .16) / .68, 0, 1) * np.pi) ** .5)[..., None], bph, np.linspace(.16, .84, 8), True, BO)
g.sharp = 180
m.add(tones(g, ENAM0, ENAM1, '#b88af2', .35 + .45 * np.sin(np.clip((g.uv[:, 1] - .16) / .68, 0, 1) * np.pi)).use('gem'), 'hips')


def hem_at(u, v, k=12, ln=.175):
    """A short skirt of heavy silk over the sand: round folds that open towards the hem."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    f = np.cos(k * u)
    b = belt_at(u, .06 + 0 * v)
    e = np.stack([np.sin(u), -np.cos(u) * 1.05, 0 * u], -1)
    out_ = .010 + .125 * v ** 1.15 + .020 * f * v ** .8
    return b + e * out_[..., None] - A(0, 0, 1) * (ln * v * (1 + .10 * f * v) - .012 * np.sin(v * np.pi))[..., None]


hph = np.linspace(0, TAU, 96, endpoint=False)
g = grid(hem_at, hph, np.linspace(0, 1, 8), True, BO)
g.sharp = 180
tones(g, ENAM0, TEAL1, '#c3a0f7', (.5 + .5 * np.cos(12 * g.uv[:, 0])) * (.35 + .6 * g.uv[:, 1]) + .08)
m.add(g.use('cloth'), 'hips')
g = grid(lambda U, V: hem_at(U, V) * A(.975, .975, 1) - A(0, 0, .004), hph, np.linspace(0, 1, 5), True, (0, 0, 5))
g.f = [q[::-1] for q in grid(hem_at, hph, np.linspace(0, 1, 5), True, BO).f]
g.sharp = 180
m.add(g.paint(ENAM0).use('cloth'), 'hips')
m.add(rim(hem_at, hph, 1.0, .0115, BO, 6), 'hips')
g = plate([(-.060, .045), (0, .068), (.060, .045), (.066, 0), (.045, -.06), (0, -.095), (-.045, -.06), (-.066, 0)], .03, .022, rings=4, res=4)
m.add(gold(g).move(0, -.172, 1.262), 'hips')
m.add(ball((.026, .018, .034), 20, 12).grad(ACCENT, LIT).use(GLOW).move(0, -.212, 1.262), 'hips')
m.add(gold(ring(.036, .009, 28, 8).rot(90, 0, 0).scale(1, 1, 1.18)).move(0, -.206, 1.262), 'hips')

# ---------------------------------------------------------------- head: mask, headdress, hood

HZ = 2.09
MW = lerp1([0, .06, .2, .45, .72, 1.0], [.030, .052, .080, .106, .118, .116])
MD = lerp1([0, .06, .2, .45, .72, 1.0], [.105, .118, .124, .128, .130, .128])


def relief(X, Z):
    """The calm face, in metres towards the viewer."""
    G = lambda x0, z0, sx, sz: np.exp(-((X - x0) / sx) ** 2 - ((Z - z0) / sz) ** 2)
    ax = np.abs(X)
    nz = np.interp(Z, [-.060, -.050, -.040, .035, .065], [0, .016, .034, .010, 0])
    nose = nz * np.exp(-(X / np.interp(Z, [-.05, -.03, .05], [.019, .015, .010])) ** 2)
    nose += .009 * np.exp(-((ax - .016) / .008) ** 2 - ((Z + .044) / .009) ** 2)
    bz = .058 + .012 * np.sin(np.clip(ax / .10, 0, 1) * np.pi) - .16 * np.maximum(ax - .07, 0)
    brow = .0105 * np.exp(-((Z - bz) / .0095) ** 2) * smoothstep(ax, .105, .08) * smoothstep(ax, .000, .014)
    E = np.exp(-((ax - .047) / .029) ** 2 - ((Z - .024) / .019) ** 2)
    lid = .010 * np.exp(-((ax - .047) / .022) ** 4 - ((Z - .022) / .012) ** 2)
    cheek = .009 * np.exp(-((ax - .062) / .026) ** 2 - ((Z + .030) / .030) ** 2)
    lw = np.exp(-(X / .026) ** 4)
    lips = lw * (.0105 * np.exp(-((Z + .0815 - .004 * np.cos(ax * 120)) / .0068) ** 2) + .0125 * np.exp(-((Z + .099) / .0085) ** 2)
                 - .004 * np.exp(-((Z + .0895) / .0026) ** 2))
    chin = .010 * G(0, -.138, .024, .018)
    return nose + brow - .015 * E + lid + cheek + lips + chin


def mask_at(ph, v, k=1.0):
    ph, v = np.broadcast_arrays(np.asarray(ph, float), np.asarray(v, float))
    c, s = np.cos(ph), np.sin(ph)
    X, Z = MW(v) * np.sign(s) * np.abs(s) ** .92, -.165 + .285 * v
    y = MD(v) * np.sign(c) * np.abs(c) ** .82
    return np.stack([X, -y - k * relief(X, Z) * np.maximum(c, 0) ** .5 + .012 * (1 - v) * 0, Z + HZ], -1)


ang = np.radians(100) * np.sign(np.linspace(-1, 1, 45)) * np.abs(np.linspace(-1, 1, 45)) ** 1.15
g = grid(mask_at, ang, np.linspace(0, 1, 47), out=(0, 0, HZ))
X, Z = g.v[:, 0], g.v[:, 2] - HZ
g.paint(GOLD1).tint(GOLD2, smoothstep(Z, -.12, .10) * .55)
g.tint(GOLD0, smoothstep(np.abs(X), .085, .118) * .6)
el = lambda x, z, w, h: ((np.abs(x) - .047) / w) ** 2 + ((z - .022 - .10 * (np.abs(x) - .047)) / (h * np.clip(1.12 - ((np.abs(x) - .047) / w) ** 2 * .55, .3, 2))) ** 2
g.tint(DEEP, smoothstep(el(X, Z, .034, .0145), 1.12, .92))
g.tint('#c87a1c', np.exp(-((Z + .0895) / .0035) ** 2) * smoothstep(np.abs(X), .032, .024) * .8)
m.add(g.use('metal', 180).surface('smooth', 1, .2), 'head')
v_of = lambda z: (z + .165) / .285
ph_of = lambda x, v: np.arcsin(np.clip(np.sign(x) * (np.abs(x) / MW(v)) ** (1 / .92), -1, 1))


def on_face(x, z, lift):
    v = v_of(np.asarray(z, float))
    return mask_at(ph_of(np.asarray(x, float), v), v) - A(0, lift, 0)


# Eyes: half closed almonds of light.
t = np.linspace(0, TAU, 28, endpoint=False)
rr = np.array([0, .5, .85, 1.0])
ex = .047 + .0275 * np.outer(rr, np.cos(t))
ez = .0195 + .10 * (ex - .047) + .0086 * np.outer(rr, np.sin(t)) * np.where(np.sin(t) > 0, .50, 1.1)
ev = on_face(ex.ravel(), ez.ravel(), 0) - np.outer(np.repeat([.0055, .005, .0035, -.002], 28), (0, 1, 0))
g = Geo(ev, [(i * 28 + j, i * 28 + (j + 1) % 28, i * 28 + 28 + (j + 1) % 28, i * 28 + 28 + j) for i in range(3) for j in range(28)], sharp=180)
face(g, (0, .1, HZ)).paint(ACCENT).tint('#d8fff8', np.repeat([1, .8, .15, 0], 28)).use(GLOW)
m.add(g, 'head', mirror=True)
# Inlaid lines: brow, and one curve from the eye down the cheek.
x = np.linspace(.014, .098, 12)
bz = .064 + .012 * np.sin(np.clip(x / .10, 0, 1) * np.pi) - .16 * np.maximum(x - .07, 0)
m.add(tube(on_face(x, bz, .000), np.interp(x, [.014, .04, .098], [.0074, .0082, .0055]), sides=8, res=1, sharp=180).paint(ENAM0).use('gem'), 'head', mirror=True)
c = spline([(.103, .034), (.101, -.012), (.088, -.056), (.064, -.092), (.030, -.112)], 6)
m.add(tube(on_face(c[:, 0], c[:, 1], .000), np.interp(np.linspace(0, 1, len(c)), [0, .35, 1], [.0055, .0074, .005]), sides=8, res=1, sharp=180).paint(ENAM1).use('gem'), 'head', mirror=True)
m.add(ball((.104, .108, .15), 24, 14).move(0, .012, HZ).paint(DEEP), 'head')

HR = lerp1([0, .15, .45, .7, .9, 1.0], [.124, .140, .164, .142, .108, .090])


def dress_at(ph, s):
    """Headdress: a tall smooth drop that leans back. ph 0 in front."""
    ph, s = np.broadcast_arrays(np.asarray(ph, float), np.asarray(s, float))
    r = HR(s) * np.sqrt(np.clip(1 - np.clip((s - .78) / .22, 0, 1) ** 2, 0, 1))
    rise = .60 * np.where(s < .78, s, .78 + .22 * np.sin(np.clip((s - .78) / .22, 0, 1) * np.pi / 2) * .8)
    return np.stack([r * np.sin(ph), -r * 1.10 * np.cos(ph) + .012 + np.sign(s) * .24 * np.abs(s) ** 1.7, HZ + .085 + rise + .10 * r * np.cos(ph) * s], -1)


DO = (0, .05, HZ + .3)
ss = np.concatenate([np.linspace(0, .8, 14), .8 + .2 * np.sin(np.linspace(.15, 1, 7) * np.pi / 2)])
FL = 9
flute = lambda U, V: np.cos(FL * (U - 1.15 * V))


def wrap_at(ph, s):
    """Silk wound round the headdress: nine round folds that turn once to the right as they rise."""
    ph, s = np.broadcast_arrays(np.asarray(ph, float), np.asarray(s, float))
    h = .0135 * smoothstep(s, .10, .24) * smoothstep(s, .70, .52) * flute(ph, s)
    return dress_at(ph, s) + nrm(dress_at, ph, np.clip(s, .001, .99), DO) * h[..., None]


uw = np.linspace(0, TAU, 81, endpoint=False)
g = grid(lambda U, V: wrap_at(U + 1.15 * V, V), uw, np.concatenate([np.linspace(.0, .72, 18), [.76, .80, .84]]), True, DO)      # mesh lines run along the folds
g.sharp = 180
x = .5 + .5 * np.cos(FL * g.uv[:, 0])
tones(g, '#8a5fd0', IVORY0, IVORY1, .10 + .90 * smoothstep(x, .0, .62))
g.tint(IVORY1, smoothstep(g.uv[:, 1], .16, .10))
m.add(g.use('bone').surface('smooth'), 'head')
band = grid(lambda U, V: dress_at(U, V) + nrm(dress_at, U, V, DO) * (.024 * np.sin(np.clip((V + .03) / .17, 0, 1) * np.pi) ** .55)[..., None],
            np.linspace(0, TAU, 48, endpoint=False), np.linspace(-.03, .14, 9), True, DO)
band.sharp = 180
m.add(tones(band, GOLD0, GOLD1, GOLD2, .5 + .5 * band.normals()[:, 2] + .15).use('metal'), 'head')
cap = grid(lambda U, V: dress_at(U, V) + nrm(dress_at, U, np.minimum(V, .995), DO) * (.006 + .016 * smoothstep(V, .73, .80))[..., None], np.linspace(0, TAU, 48, endpoint=False),
           np.concatenate([np.linspace(.73, .8, 4), .8 + .2 * np.sin(np.linspace(.1, 1, 9) * np.pi / 2)]), True, DO)
cap.sharp = 180
tones(cap, ENAM0, ENAM1, '#c9a6ff', .40 + .45 * np.cos(6 * cap.uv[:, 0]) * smoothstep(cap.uv[:, 1], .99, .80))
m.add(cap.use('gem'), 'head')
m.add(rim(dress_at, np.linspace(0, TAU, 48, endpoint=False), .735, .0165, DO, 8), 'head')
tp = dress_at(0.0, 1.0)
ax_ = unit((0, .45, 1))
m.add(gold(lathe([(0, .100), (.022, .094), (.036, .070), (.030, .046), (.018, .032), (.030, .020), (.056, .010), (.060, -.006), (.050, -.016)], 20, res=2, sharp=180)).aim(tp, ax_), 'head')
# Front jewel and side discs.
j = dress_at(0.0, .045) - A(0, .022, 0)
m.add(gold(plate([(-.034, 0), (-.020, .040), (0, .098), (.020, .040), (.034, 0), (.020, -.026), (0, -.038), (-.020, -.026)], .022, .016, rings=3, res=3)).aim(j, (0, .10, 1), (0, -1, .1)), 'head')
m.add(ball((.0155, .013, .026), 16, 10).grad(ACCENT, LIT).use(GLOW).move(*(j + A(0, -.022, .010))), 'head')
disc = gold(lathe([(0, .034), (.020, .032), (.026, .024), (.030, .014), (.052, .014), (.058, .022), (.066, .018), (.068, .004), (.060, -.012)], 24, res=1, sharp=180))
m.add(disc.aim((.116, .004, HZ + .035), (1, 0, .06), (0, -1, 0)), 'head', mirror=True)
m.add(ring(.041, .0105, 32, 8).scale(1, 1, .8).move(0, 0, .015).paint(ENAM1).use('gem').aim((.116, .004, HZ + .035), (1, 0, .06), (0, -1, 0)), 'head', mirror=True)


def hood_at(ph, t):
    r = .128 + .070 * np.maximum(t, 0) ** 1.3
    return np.stack([r * np.sin(ph), -r * 1.05 * np.cos(ph) + .012 + .012 * t, HZ + .125 - .215 * t + .03 * np.cos(ph) * t], -1)


OO = (0, 0, HZ)


def veil_at(u, v, k=7):
    """Silk that falls from the headdress round the back of the neck, in seven round folds."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    a = np.radians(76) + np.radians(208) * u
    f = np.cos(2 * np.pi * k * u)
    return hood_at(a, v) + nrm(hood_at, a, np.clip(v, .01, .99), OO) * (.010 + .016 * f * smoothstep(v, .02, .5))[..., None] - A(0, 0, 1) * (.010 * f * v ** 2)[..., None]


def vend(u):
    """How far down the veil hangs: round at both front corners."""
    k = np.clip((.11 - np.minimum(u, 1 - u)) / .11, 0, 1)
    return 1 - .34 * (1 - np.sqrt(1 - k ** 2))


vu = np.unique(np.r_[.11 * (1 - np.cos(np.linspace(0, 1, 7) * np.pi / 2)), np.linspace(.11, .89, 53), 1 - .11 * (1 - np.cos(np.linspace(0, 1, 7) * np.pi / 2))])
veil = lambda u, v: veil_at(u, v * vend(u))
g = grid(veil, vu, np.linspace(-.05, 1, 12), out=OO)
g.sharp = 180
tones(g, ENAM0, TEAL1, '#c3a0f7', (.5 + .5 * np.cos(2 * np.pi * 7 * g.uv[:, 0])) * (.35 + .55 * g.uv[:, 1]) + .10)
m.add(g.use('cloth').surface('smooth'), 'head')
g = grid(lambda U, V: veil(U, V) - nrm(hood_at, np.radians(76) + np.radians(208) * U, np.clip(V, .01, .99), OO) * .012, vu, np.linspace(0, 1, 5), out=OO)
g.f = [q[::-1] for q in g.f]
g.sharp = 180
m.add(g.paint(ENAM1).use('cloth').surface('smooth'), 'head')
e = np.vstack([veil(np.zeros(6), np.linspace(.05, .97, 6)), veil(vu, np.ones(len(vu))), veil(np.ones(6), np.linspace(.97, .05, 6))])
g = tube(e, .0115, sides=8, res=1, sharp=180)
m.add(tones(g, GOLD0, GOLD1, GOLD2, .5 + .5 * g.normals()[:, 2]).use('metal'), 'head')

# ---------------------------------------------------------------- hourglass

zs = .5
a = np.linspace(0, TAU, 12, endpoint=False)                              # a fat round hoop, only a little flat on top
sec = np.stack([-.011 + .054 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75, .038 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75], 1)
for q in (1, -1):
    g = ring(RR, 0, 60, section=[(a * 1.25, b * q * 1.25) for a, b in sec])
    if q < 0:
        g.f = [p[::-1] for p in g.f]
    m.add(gold(g).use('metal', 180).move(0, 0, ZC + q * (HH - .02)), 'frame')
    top_at = lambda U, V: np.stack([(RR - .046 + .050 * V) * np.sin(U), -(RR - .046 + .050 * V) * np.cos(U), 0 * U], -1)
    g = grid(lambda U, V: top_at(U, .10 + .80 * V) + A(0, 0, 1) * (.013 * np.sin(np.clip(V, 0, 1) * np.pi) ** .5)[..., None], np.linspace(0, TAU, 60, endpoint=False), np.linspace(0, 1, 6), True, (0, 0, -1))
    g.sharp = 180
    tones(g, ENAM0, ENAM1, '#c9a6ff', .30 + .45 * np.sin(g.uv[:, 1] * np.pi) + .25 * np.cos(12 * g.uv[:, 0]))
    g.use('gem')
    if q < 0:
        g.scale(1, 1, -1)
    m.add(g.move(0, 0, ZC + q * (HH + .0275)), 'frame')
RIB = lerp1([-1, -.75, -.4, 0, .4, .75, 1], [.560, .545, .430, .300, .430, .545, .560])
for i in range(4):
    a = TAU * i / 4
    d = A(math.sin(a), -math.cos(a), 0)
    k = np.linspace(-1, 1, 19)
    p = d * RIB(k)[:, None] + np.outer(k * (HH - .05), (0, 0, 1)) + A(0, 0, ZC)
    g = tube(p, .021 + .010 * np.abs(k) ** 2, sides=8, res=1, sharp=180)
    m.add(gold(g, ZC - HH, ZC + HH), 'frame')
    for q in (1, -1):
        m.add(gold(lathe([(.020, -.036), (.034, -.030), (.042, -.012), (.034, .006), (.024, .018), (.030, .026), (.024, .036)], 12, res=1, sharp=180).scale(1, 1, q)).move(*(d * .553 + A(0, 0, ZC + q * (HH - .085)))), 'frame')
    m.add(gold(ball((.036, .036, .046), 14, 8)).move(*(d * .300 + A(0, 0, ZC))), 'frame')
    m.add(ball((.020, .020, .026), 14, 8).paint(ACCENT).use(GLOW).move(*(d * .325 + A(0, 0, ZC))), 'frame')
m.add(gold(ring(.300, .022, 44, 8, sharp=180).move(0, 0, ZC)), 'frame')
m.add(gold(ring(.088, .019, 24, 8, sharp=180).move(0, 0, ZC)), 'frame')
for i in range(4):
    a = TAU * i / 4
    d = A(math.sin(a), -math.cos(a), 0)
    m.add(gold(tube([d * .09 + A(0, 0, ZC), d * .29 + A(0, 0, ZC)], .013, sides=8, res=1, sharp=180)), 'frame')

GR = lerp1([0, .12, .3, .55, .75, .9, 1], [.072, .080, .150, .330, .430, .455, .450])


def see(g, col, al):
    g.col[:, :3], g.col[:, 3] = rgb(col), al
    return g.use('fx', 180)


glass_at = lambda U, V: np.stack([GR(np.abs(V)) * np.sin(U), -GR(np.abs(V)) * np.cos(U), ZC + .47 * V], -1)
kk = np.linspace(-1, 1, 25)
g = grid(glass_at, np.linspace(0, TAU, 32, endpoint=False), kk, True, (0, 0, ZC))
m.add(see(g, '#6fdcd6', .018 + .09 * smoothstep(np.abs(g.uv[:, 1]), .8, 1)), 'fx_glass')
for a, w, al in ((-55, .17, .5), (65, .17, .5), (185, .17, .5)):       # three soft gleams on each half
    for q in (1, -1):
        c = np.radians(a)
        g = grid(lambda U, V: glass_at(c + U * w * np.sin(np.clip((V - .30) / .58, 0, 1) * np.pi) ** .5, q * V) * A(1.012, 1.012, 1), np.linspace(-1, 1, 7), np.linspace(.30, .88, 12))
        m.add(see(g, '#e8fffb', .55 * al * (1 - g.uv[:, 0] ** 2) ** 1.5 * np.sin(np.clip((g.uv[:, 1] - .30) / .58, 0, 1) * np.pi)), 'fx_glass')

# ---------------------------------------------------------------- sand body

LOBES = 7
crest = lambda x: 1 - np.abs(np.sin(x / 2)) ** 1.5       # round ridge, soft valley


def dune(R, tw, zz, amp, seg=56, k=LOBES):
    """A sand swirl: a round body with k wind-blown ridges wound round it."""
    zz = np.asarray(zz, float)
    rad = lambda U, V: R(V) * (1 + amp(V) * (crest(k * U) - .45))      # U runs along the ridges
    f = lambda U, V: np.stack([rad(U, V) * np.sin(U + tw(V)), -rad(U, V) * np.cos(U + tw(V)), V], -1)
    g = grid(f, np.linspace(0, TAU, seg, endpoint=False), zz, True, (0, 0, float(zz.mean())))
    c = crest(k * g.uv[:, 0])
    g.col[:, :3] = np.where((c < .4)[:, None], mix(SAND0, SAND1, smoothstep(c, 0, .4)), mix(SAND1, SAND2, smoothstep(c, .4, .8)))
    return g.use('skin', 180).surface('smooth')


UPR = lerp1([.60, .68, .78, .90, 1.02, 1.12, 1.20, 1.27], [.046, .058, .130, .238, .272, .212, .168, .140])
twist = lerp1([.14, .30, .62, .80, 1.05, 1.27], [-1.6, -.5, 2.0, 4.0, 5.6, 6.6])
g = dune(UPR, twist, np.linspace(.60, 1.27, 29), lambda V: np.interp(V, [.6, .75, 1.0, 1.27], [.25, .42, .36, .1]))
wz = lambda v: smoothstep(v[:, 2], .62, 1.18)
put(g, {'sandw': wz(g.v), 'sandn': 1 - wz(g.v)})
LOR = lerp1([.14, .165, .20, .26, .34, .44, .54, .64], [.350, .390, .372, .285, .172, .088, .052, .046])
g = dune(LOR, twist, np.linspace(.145, .64, 26), lambda V: np.interp(V, [.14, .2, .35, .64], [.04, .20, .40, .25]))
bot = grid(lambda U, V: np.stack([LOR(.145) * V * np.sin(U), -LOR(.145) * V * np.cos(U), 0 * U + .146], -1), np.linspace(0, TAU, 48, endpoint=False), [.02, 1.0], True, (0, 0, .5)).paint(SAND0)
m.add(g, 'sandb')
m.add(bot.use('skin'), 'sandb')
# ---------------------------------------------------------------- streamers: two silk sashes from the shoulders

t = np.r_[np.linspace(0, .87, 18)[:-1], 1 - .13 * (1 - np.sin(np.linspace(0, 1, 9) * np.pi / 2))]      # closer together where the end turns round
sp = spline(STREAM, 40)
sp = np.stack([np.interp(t, np.linspace(0, 1, len(sp)), sp[:, i]) for i in range(3)], 1)
n = len(sp)
T = np.gradient(sp, axis=0)
T /= np.linalg.norm(T, axis=1, keepdims=True)
outw = unit(A(.75, .66, .25))
S1 = np.cross(T, outw)
S1 /= np.linalg.norm(S1, axis=1, keepdims=True)
O1 = np.cross(S1, T)
wd = np.interp(t, [0, .2, .8, .93, 1], [.048, .078, .108, .104, .0])
wd[t > .87] = .106 * np.sqrt(np.clip(1 - ((t[t > .87] - .87) / .13) ** 2, 0, 1))


FOLD = .13                                                               # one round pleat down the middle


def ribbon(w0, w1, h, cu=.32, nu=13):
    us = np.linspace(-1, 1, nu)
    pts = []
    for q, off in ((us, h), (us[::-1], -h)):
        for uu in q:
            x = w0 + (w1 - w0) * (uu + 1) / 2
            pts.append(sp + S1 * (wd * x)[:, None] + O1 * (off - cu * wd * x * x + FOLD * wd * np.cos(x * 1.5 * np.pi))[:, None])
    p = np.array(pts)
    k = len(p)
    g = Geo(p.reshape(-1, 3), [(i * n + j, ((i + 1) % k) * n + j, ((i + 1) % k) * n + j + 1, i * n + j + 1) for i in range(k) for j in range(n - 1)], sharp=70)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]])) + np.dot(g.v[q[0]], np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    g.tt, g.xx = np.tile(t, k), np.repeat(np.r_[us, us[::-1]], n)
    return g


g = ribbon(-1, 1, .007)
tones(g, ENAM0, ENAM1, '#c3a0f7', .22 + .30 * g.tt + .38 * np.cos(g.xx * 1.5 * np.pi))
g.tint(IVORY0, smoothstep(g.tt, .80, .90))
m.add(g.use('cloth').surface('smooth'), bones=stream, power=5, mirror=True)
x = np.r_[-np.ones(n), np.ones(n - 1)]                                   # one gold hem runs round the whole sash
k = np.r_[np.arange(n), np.arange(n - 1)[::-1]]
g = tube(sp[k] + S1[k] * (wd[k] * x)[:, None] - O1[k] * (.32 * wd[k])[:, None], .0125, sides=8, res=1, sharp=180)
m.add(gold(g).paint(GOLD1), bones=stream, power=5, mirror=True)

# ---------------------------------------------------------------- tablets

TW, TH, TT = .40, .64, .075


def slab(w, h, r):
    """Outline of an upright tablet: an arched top and large round corners below."""
    x, z, q = w / 2, h / 2, np.linspace(0, np.pi, 21)
    c = np.linspace(0, np.pi / 2, 7)
    R = .115 * w / TW
    top = [(x * np.sign(math.cos(a)) * abs(math.cos(a)) ** .8, z - R + R * math.sin(a) ** .9) for a in q]
    left = [(-x + r - r * math.cos(a), -z + r - r * math.sin(a)) for a in c]
    right = [(x - r + r * math.sin(a), -z + r - r * math.cos(a)) for a in c]
    side = lambda x0, a, b: [(x0, v) for v in np.linspace(a, b, 5)[1:-1]]
    return np.array(top + side(-x, z - R, -z + r) + left + [(0, -z)] + right + side(x, -z + r, z - R))


def board(w, h, y0, y1, r, bev, dome=.003, steps=5):
    """The slab as even rings, with a round shoulder: a stone worn smooth, thickest in the middle."""
    o = slab(w, h, r)
    at = lambda q, y: np.stack([q[:, 0], np.full(len(q), y), q[:, 1]], 1)
    k0 = 1 - 2 * bev / np.array([w, h])
    face_ = [(k0 * k, dome * (1 - k * k)) for k in (0, .35, .7, .9)]
    edge = [(k0 + (1 - k0) * math.sin(a), -bev * (1 - math.cos(a))) for a in np.linspace(0, np.pi / 2, steps)]
    half = face_ + edge
    rings = [at(o * k, y0 - d) for k, d in half] + [at(o * k, y1 + d) for k, d in half[::-1]]
    rings[0], rings[-1] = np.array([[0, y0 - dome, 0.]]), np.array([[0, y1 + dome, 0.]])
    return face(forge._stitch(rings, True, 180), (0, (y0 + y1) / 2, 0))


def stroke(pts, w, y, d, close=False, res=1):
    """A flat glowing line in the XZ plane, standing d proud of y (towards the side of y)."""
    p = spline(pts, res) if res > 1 else np.asarray(pts, float)
    q = np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], 1)
    return tube(q, np.full(len(q), w / 2), sides=6, res=1, sharp=180).warp(lambda v: np.stack([v[:, 0], y + (v[:, 1] - y) * d, v[:, 2]], 1))


def glyphs(y, d=.45, w=.024):
    k = np.linspace(0, 1, 21)
    sp = np.stack([(.012 + .052 * k) * np.cos(k * 1.75 * TAU + 1.2), .175 + (.012 + .052 * k) * np.sin(k * 1.75 * TAU + 1.2)], 1)
    out = [stroke(sp, w * .8, y, d)]
    out += [stroke([(-.085, .068), (.085, .068)], w, y, d), stroke([(-.085, -.092), (.085, -.092)], w, y, d)]
    out += [stroke([(-.066, .068), (-.050, .030), (0, -.012), (.050, -.054), (.066, -.092)], w * .9, y, d, res=3), stroke([(.066, .068), (.050, .030), (0, -.012), (-.050, -.054), (-.066, -.092)], w * .9, y, d, res=3)]
    out += [stroke([(-.090 + .18 * q, -.168 + .015 * math.sin(q * 2 * TAU)) for q in np.linspace(0, 1, 15)], w * .8, y, d)]
    out += [stroke([(-.090 + .18 * q, -.215 + .015 * math.sin(q * 2 * TAU)) for q in np.linspace(0, 1, 15)], w * .8, y, d)]
    return join(out)


for i in range(3):
    c, q = TAB0[i]
    M = np.array(q.to_matrix())
    def place(g):
        g.v = g.v @ M.T + c
        return g
    g = board(TW, TH, -TT / 2, TT / 2, .085, .034, .006)
    m.add(place(g.grad('#d9a263', '#ffe6b4').use('stone', 180).surface('smooth')), f'tab{i}')
    for s in (-1, 1):
        g = board(TW - .085, TH - .085, -.007, .007, .055, .004, .005, 2).move(0, s * (TT / 2 + .003), 0)
        m.add(place(g.grad('#150a36', '#34207a').use('gem', 180)), f'tab{i}')
        # gold frame round the dark field
        loop = slab(TW - .078, TH - .078, .058)
        fr_ = tube(np.array([(x, s * (TT / 2 + .006), z) for x, z in np.vstack([loop, loop[:2]])]), .0105, sides=6, res=1, sharp=180, cap='none')
        m.add(place(gold(fr_)), f'tab{i}')
        g = glyphs(0).move(0, s * (TT / 2 + .014), .012)
        m.add(place(g.paint(ACCENT).tint(LIT, .5 + 0 * g.v[:, 0]).use(GLOW)), f'tab{i}')
    for s in (-1, 1):
        g = pebble(.040, TT + .034, .105).move(s * (TW / 2 - .006), 0, -.01)
        m.add(place(gold(g)), f'tab{i}')
    g = pebble(.12, TT + .034, .044).move(0, 0, -TH / 2 + .006)
    m.add(place(gold(g)), f'tab{i}')

# ---------------------------------------------------------------- effects

FXH = {}


def fxbone(name, k=1.0):
    """An effect bone parked behind the monster. k: how much its bone enlarges the parts."""
    at = A(0, 3 + 1.2 * len(FXH), 1)
    FXH[name] = (at, k)
    m.bone('fx_' + name, at, at + A(0, 0, .3), 'root')

    def add(gs, solid=False):
        for g in gs if isinstance(gs, (list, tuple)) else [gs]:
            m.add(g.scale(1 / k).move(*at), 'fx_' + name)
    return add


def flat(p, f, col, al):
    g = Geo(p, f, sharp=180)
    return see(g, col, al)


def annulus(rs, cols, als, n=64, a0=0, a1=360, y=0.0):
    """Flat rings in the upright plane, faded between radii."""
    t = np.radians(np.linspace(a0, a1, n + 1))
    v = np.vstack([np.stack([np.sin(t) * r, 0 * t + y, np.cos(t) * r], 1) for r in rs])
    g = Geo(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rs) - 1) for i in range(n)], sharp=180)
    g.col[:, :3] = np.vstack([np.tile(rgb(c), (n + 1, 1)) for c in cols])
    g.col[:, 3] = np.concatenate([np.broadcast_to(a, n + 1) for a in als])
    return g.use('fx')


def bar(p, q, w, col, al=1.0, y=0.0):
    p, q = A(*p), A(*q)
    s = unit(A(-(q - p)[1], (q - p)[0])) * w / 2
    return flat([(a[0], y, a[1]) for a in (p + s, p - s, q - s, q + s)], [(0, 1, 2, 3)], col, al)


def swirl(path, r, k, turns, amp=.45, seg=16, dark='#c9721f', mid='#f6b142', light=SAND2, soft=1.0):
    """Solid rope of sand along a path, with k sharp ridges twisted round it."""
    p, r = np.asarray(path, float), np.asarray(r, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    side = np.cross(t[0], (0, 0, 1))
    side = unit(side) if np.linalg.norm(side) > 1e-3 else A(1, 0, 0)
    a, V, C = np.linspace(0, TAU, seg, endpoint=False), [], []
    for i in range(len(p)):
        side = unit(side - t[i] * side.dot(t[i]))
        u = np.cross(side, t[i])
        c, b = crest(k * a), a + TAU * turns * i / (len(p) - 1)
        rad = r[i] * (1 + amp * (c - .45))
        V.append(p[i] + np.outer(np.cos(b) * rad, side) + np.outer(np.sin(b) * rad, u))
        C.append(c)
    n = len(p)
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
    g, c = Geo(np.vstack(V), f, sharp=180), np.concatenate(C)
    q = g.v[[list(x[:3]) for x in g.f]]
    mids = np.repeat(p[:-1], seg, 0)
    if np.sum(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) - mids)) < 0:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = np.where((c < .4)[:, None], mix(dark, mid, smoothstep(c, 0, .4)), mix(mid, light, smoothstep(c, .4, .95)))
    return g.use('skin', 180).surface('smooth')


def stream_(p, side, w, al, cols=(SAND1, '#fff3cc', SAND2)):
    """A see-through ribbon of sand: path p, direction of its width, half width and opacity along it."""
    p, side = np.asarray(p, float), np.asarray(side, float)
    side = side / np.linalg.norm(side, axis=1, keepdims=True)
    n = len(p)
    v = np.stack([p + side * (w * q)[:, None] for q in (-1, -.72, .55, 1)], 1)
    g = Geo(v.reshape(-1, 3), [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n - 1) for j in range(3)], sharp=180)
    g.col[:, :3] = np.tile(np.array([rgb(cols[0]), rgb(cols[2]), rgb(cols[1]), rgb(cols[1])]), (n, 1))
    g.col[:, 3] = (np.asarray(al)[:, None] * np.array([0, .75, 1, .55])).ravel()
    return g.use('fx')


K = 4.0
LEN = 5.0
# The lance: a drill of sand along -Y, two ropes wound round it, and light inside its tail.
add = fxbone('lance', K)
y = np.concatenate([np.linspace(0, .84, 43), np.linspace(.86, 1, 9)])
r = np.interp(y, [0, .08, .30, .62, .80, .84, 1.0], [.05, .15, .185, .20, .20, .26, .004])
add(swirl(np.stack([0 * y, -y * LEN, 0 * y], 1), r, 3, 2.4, .60, 21))
add = fxbone('coil', K)
for k in range(3):
    s = np.linspace(0, 1, 84)
    a = TAU * k / 3 + s * 2.2 * TAU
    rr_ = np.interp(s, [0, .15, .85, 1], [.14, .34, .40, .20])
    add(stream_(np.stack([rr_ * np.sin(a), -s * LEN * .9, rr_ * np.cos(a)], 1), np.stack([.35 * np.sin(a), 0 * a + 1, .35 * np.cos(a)], 1), .10 * np.sin(np.pi * np.clip(s, .004, .996)) ** .6, np.sin(np.pi * s) ** .5))
# Rings of light riding down the lance.
for i in range(3):
    add = fxbone(f'halo{i}')
    add([annulus([.30, .36, .40, .52], [ACCENT, LIT, LIT, ACCENT], [0, 1, 1, 0], 40)])
# The gate's dial.
add = fxbone('gate')
add([annulus([.0, .28, .45], ['#073a4a', '#0f8f94', ACCENT], [.15, .35, .75], 48), annulus([.425, .455], [LIT, WHITE], [1, 1], 48, y=-.004), annulus([.30, .318], [LIT, LIT], [.9, .9], 48, y=-.004)])
for i in range(12):
    a = TAU * i / 12
    d, l = A(math.sin(a), math.cos(a)), (.075 if i % 3 == 0 else .045)
    add(bar(d * (.41 - l), d * .41, .028 if i % 3 == 0 else .018, WHITE, 1, -.006))
add([bar((-.12, .15), (.12, .15), .024, WHITE, 1, -.006), bar((-.12, -.15), (.12, -.15), .024, WHITE, 1, -.006), bar((-.10, .15), (.10, -.15), .020, LIT, 1, -.006), bar((.10, .15), (-.10, -.15), .020, LIT, 1, -.007)])
# Sand drawn into the gate.
add = fxbone('gather', K)
for k in range(7):
    s = np.linspace(0, 1, 26)
    a = TAU * k / 7 + s * 1.9
    q = 1.05 * (1 - s) ** 1.1 + .05
    c = np.stack([q * np.sin(a), .55 * (1 - s) ** 1.5, q * np.cos(a)], 1)
    add(stream_(c, np.stack([np.sin(a), .5 + 0 * a, np.cos(a)], 1), .085 * np.sin(np.pi * np.clip(s * .93 + .035, 0, 1)) ** .7, np.sin(np.pi * np.clip(s * .9 + .05, 0, 1)) ** .5))
# The strike: a crown of sand thrown back from the point, a flash and a wave.
add = fxbone('crown', K)
for i in range(14):
    a = TAU * i / 14
    d = A(math.sin(a), 0, math.cos(a))
    ln = .62 + .30 * (i % 2)
    s = np.linspace(0, 1, 11)
    p = np.outer(.10 + .95 * s * ln, d) + np.outer((.75 if i % 2 else .42) * s ** 1.7, (0, 1, 0)) + np.outer(.22 * np.sin(s * 2.4), np.cross(d, (0, 1, 0)))
    add(swirl(p, .155 * np.interp(s, [0, .12, .35, .8, 1], [.05, .8, 1, .5, .01]), 3, .5, .4, 9))
add(ball((.30, .22, .30), 18, 10).paint(SAND2).use('skin').surface('smooth'))
add = fxbone('wave')
add([annulus([.55, .86, .98, 1.0], [SAND1, SAND2, WHITE, WHITE], [0, .55, .95, 0], 56), annulus([.46, .50], [LIT, LIT], [1, 1], 48)])
add([bar(A(math.sin(q), math.cos(q)) * .56, A(math.sin(q), math.cos(q)) * (.74 if j % 2 else .84), .035, WHITE, .95) for j, q in enumerate(np.arange(12) * TAU / 12)])
# Trails of the turning hourglass, in the plane it turns in.
add = fxbone('turn')
for a0 in (0, 180):
    t = np.linspace(1, 0, 33) ** 1.3
    add([annulus([.60, .72, .86], [SAND1, SAND2, SAND1], [0 * t, .85 * t, 0 * t], 32, a0, a0 + 130).rot(0, 0, 90), annulus([.74, .765], [LIT, LIT], [t, t], 32, a0, a0 + 110).rot(0, 0, 90)])
# Dust on the ground.
add = fxbone('dust')
add(annulus([.40, .74, .92, 1.0], [SAND1, SAND1, SAND2, SAND2], [0, .20, .5, 0], 64).rot(90, 0, 0))
for i in range(9):
    a0 = 40 * i
    t = np.sin(np.linspace(0, np.pi, 13))
    add(annulus([.80, .93, 1.06], [SAND2] * 3, [0 * t, .75 * t, 0 * t], 12, a0, a0 + 26).rot(90, 0, 0).move(0, 0, .02))
# Light round each tablet.
for i in range(3):
    add = fxbone(f't{i}')
    for w, h, al in ((TW + .035, TH + .035, .75),):
        o = slab(w, h, .085)
        k = len(o)
        cen = o.mean(0)
        ot = cen + (o - cen) * (1 + .075 / np.linalg.norm(o - cen, axis=1, keepdims=True))
        inn = cen + (o - cen) * (1 - .02 / np.linalg.norm(o - cen, axis=1, keepdims=True))
        for y in (-.03, .03):
            g = Geo([(a, y, b) for a, b in np.vstack([inn, o, ot])], [(q * k + j, q * k + (j + 1) % k, q * k + k + (j + 1) % k, q * k + k + j) for q in range(2) for j in range(k)], sharp=180)
            g.col[:, :3] = np.vstack([np.tile(rgb(c), (k, 1)) for c in (LIT, LIT, ACCENT)])
            g.col[:, 3] = np.repeat([al, al, 0], k)
            add(g.use('fx'))
# Defence: a turning ring of sand, a second thin one, and a band of hour marks between them.
KR = 3.0
add = fxbone('ringa', KR)
R0 = 1.38
for k in range(3):
    s = np.linspace(0, 1, 48)
    a = TAU * k / 3 + s * TAU * .52
    w = np.interp(s, [0, .55, .9, 1], [.004, .075, .110, .004])
    add(swirl(np.stack([(R0 + .10 * (s - .5)) * np.sin(a), -(R0 + .10 * (s - .5)) * np.cos(a), .16 * (s - .5)], 1), w, 3, 2.0, .55, 14))
add = fxbone('ringb', KR)
for k in range(4):
    s = np.linspace(0, 1, 36)
    a = TAU * k / 4 - s * TAU * .30
    add(stream_(np.stack([1.62 * np.sin(a), -1.62 * np.cos(a), .20 - .12 * s], 1), np.stack([np.sin(a), -np.cos(a), .4 + 0 * a], 1), np.interp(s, [0, .8, 1], [.004, .085, .004]), np.interp(s, [0, .5, .95, 1], [0, .8, 1, 0])))
add = fxbone('hours')
cyl = lambda U, V: np.stack([1.36 * np.sin(U), -1.36 * np.cos(U), V], -1)
g = grid(cyl, np.linspace(0, TAU, 72, endpoint=False), [.10, .22, .42], True)
add(see(g, ACCENT, np.interp(g.uv[:, 1], [.10, .22, .42], [.0, .34, 0])))
for i in range(24):
    a = TAU * i / 24
    h, w = (.17, .016) if i % 2 == 0 else (.09, .011)
    add(see(grid(cyl, [a - w, a + w], [.24 - h / 2, .24 + h / 2]), LIT if i % 2 else WHITE, 1))

# ---------------------------------------------------------------- motion

def pchip(keys, f):
    """keys {frame: value or vector}: smooth, without overshoot."""
    fr = sorted(keys)
    y = np.array([np.atleast_1d(np.asarray(keys[q], float)) for q in fr])
    if len(fr) == 1 or f <= fr[0]:
        r = y[0]
    elif f >= fr[-1]:
        r = y[-1]
    else:
        x = np.array(fr, float)
        h = np.diff(x)
        d = np.diff(y, axis=0) / h[:, None]
        g = np.zeros_like(y)
        for i in range(1, len(x) - 1):
            a, b = d[i - 1], d[i]
            ok = a * b > 0
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            with np.errstate(divide='ignore', invalid='ignore'):
                g[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)), 0)
        i = int(np.searchsorted(x, f, 'right')) - 1
        t = (f - x[i]) / h[i]
        r = ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * g[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * g[i + 1])
    return float(r[0]) if np.ndim(keys[fr[0]]) == 0 else r


Q = lambda x=0, y=0, z=0: Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_quaternion()
deg = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
ss_ = lambda f, a, b: float(smoothstep(f, a, b))


def framed(d, n):
    """Rotation whose columns are d and the part of n that is square to it."""
    d = unit(d)
    n = unit(np.asarray(n, float) - d * np.dot(n, d))
    return Matrix(np.stack([d, n, np.cross(d, n)], 1).tolist()).to_quaternion()


def solve_arm(sd, wrist, d, n, pole, curl, spread=0.0):
    """Arm on side sd (1 left, -1 right) to a wrist target, all in the chest's own rest space, given for the left."""
    a, b = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
    v = np.asarray(wrist, float) - SH
    D = min(max(np.linalg.norm(v), .12), (a + b) * .998)
    u = unit(v)
    pl = np.asarray(pole, float)
    pl = unit(pl - u * pl.dot(u))
    x = (a * a + D * D - b * b) / (2 * D)
    e = SH + u * x + pl * math.sqrt(max(a * a - x * x, 0))
    w = SH + u * D
    bend0 = np.cross(EL - SH, WR - EL)
    bend1 = np.cross(e - SH, w - e)
    q1 = framed(e - SH, bend1) @ framed(EL - SH, bend0).inverted()
    q2 = framed(w - e, bend1) @ framed(WR - EL, bend0).inverted()
    q3 = framed(d, n) @ framed(HD, HN).inverted()
    # Let the forearm carry half of the hand's twist.
    rel = q2.inverted() @ q3
    ax = Vector(HD)
    tw = 2 * math.atan2(Vector((rel.x, rel.y, rel.z)).dot(ax), rel.w)
    tw = (tw + math.pi) % TAU - math.pi
    q2 = q2 @ Quaternion(ax, tw * .5)
    out = {'arm1': q1, 'arm2': q1.inverted() @ q2, 'hand': q2.inverted() @ q3}
    ka = Vector(HT)       # fingers curl about the thumb axis
    sg = 1 if Vector(HD).cross(Vector(HN)).dot(ka) > 0 else -1
    for i in range(4):
        c = curl * (1 + .10 * i)
        fan = Quaternion(Vector(HN), math.radians(spread * (1.5 - i)) * (1 if Vector(HN).cross(Vector(HD)).dot(Vector(HT)) > 0 else -1))
        out[f'f{i}a'] = fan @ Quaternion(ka, sg * math.radians(c * .8))
        out[f'f{i}b'] = Quaternion(ka, sg * math.radians(c))
    out['tha'] = Quaternion(ka, sg * math.radians(curl * .35))
    out['thb'] = Quaternion(ka, sg * math.radians(curl * .5))
    if sd > 0:
        return {k + '.L': q for k, q in out.items()}
    return {k + '.R': Quaternion((q.w, q.x, -q.y, -q.z)) for k, q in out.items()}


# Hand poses: wrist, fingers towards, palm towards, elbow towards, curl
REST_L = ((.80, -.26, 1.47), (.62, -.70, .36), (-.25, .30, 1), (.35, .35, -.9), 18)
REST_R = ((.40, -.46, 1.66), (.02, -.96, .28), (-.10, -.25, -.95), (.85, .15, -.35), 12)
HIGH = ((.60, -.36, 1.78), (.10, -.72, .70), (-.35, -.40, -.75), (.7, .4, -.5), 14)
LOW = ((.52, -.36, 1.30), (.05, -.98, .05), (-.25, -.1, 1), (.6, .6, -.4), 14)
DRAW = ((.47, .02, 1.45), (-.05, -.42, .90), (-.05, -.92, -.40), (.55, .75, -.3), 30)
PUSH = ((.205, -.555, 1.60), (.16, -.34, .93), (-.02, -.95, -.30), (.75, .2, -.6), 4)
WALL = ((.33, -.46, 1.66), (.12, -.20, .97), (0, -.98, -.18), (.8, .3, -.55), 6)
OPEN = ((.74, -.22, 1.60), (.75, -.55, .35), (-.1, -.55, .8), (.4, .5, -.7), 10)


def hands(keys, f, sd, breathe=0.0):
    w, d, n, p = (pchip({k: v[i] for k, v in keys.items()}, f) for i in range(4))
    return solve_arm(sd, w + A(0, 0, breathe), d, n, p, pchip({k: v[4] for k, v in keys.items()}, f), pchip({0: 4, 1000: 4}, f))


def fly(i, p, q, sc=1.0):
    """Tablet i at world place p, turned by q."""
    c, q0 = TAB0[i]
    return dict(loc=tuple(A(*p) - c), rot=deg(q @ q0.inverted()), scale=sc)


def orbit(i, th, bob):
    a = 60 + 120 * i + th
    q = Quaternion((0, 0, 1), math.radians(a))
    return A(*(q @ Vector((0, -RAD, TZ + bob)))), tabq(a)


def blend(s0, s1, w, lift=0.0, sc=(1, 1), side=0.0):
    p = s0[0] * (1 - w) + s1[0] * w + A(side, 0, lift) * math.sin(math.pi * w)
    return p, s0[1].slerp(s1[1], w), sc[0] + (sc[1] - sc[0]) * w


def fxkey(P, name, sc, at, q=None):
    h, k = FXH[name]
    s = tuple(max(x * k, HIDDEN) for x in sc) if not np.isscalar(sc) else max(sc * k, HIDDEN)
    P['fx_' + name] = dict(scale=s, loc=tuple(A(*at) - h), rot=deg(q) if q is not None else (0, 0, 0))


def assemble(f, c, T, twist_spin, arms, sway, phase):
    """One frame. c: loc, hips, spine, chest, neck, head rotations, frame offset, flip, pool."""
    P = {}
    H = Q(*c['hips'])
    P['hips'] = dict(loc=tuple(c['loc']), rot=c['hips'])
    for b in ('spine', 'chest', 'neck', 'head'):
        P[b] = dict(rot=tuple(c[b]))
    for q in arms:
        for b, r in q.items():
            P[b] = dict(rot=deg(r))
    P['frame'] = dict(loc=tuple(c['frame']), rot=(c['flip'], 0, 0) if abs(c['flip']) <= 90 else deg(Q(c['flip'])))
    P['fx_glass'] = dict(scale=1)
    spin = Quaternion((0, 0, 1), math.radians(twist_spin))
    P['sandw'] = dict(loc=tuple(c['loc']), rot=deg(H @ spin))
    P['sandn'] = dict(loc=tuple(c['frame']), rot=deg(spin))
    P['sandb'] = dict(loc=tuple(c['frame']), rot=deg(spin), scale=c['pool'])
    for i, (p, q, s) in enumerate(T):
        P[f'tab{i}'] = fly(i, p, q, s)
    for i in range(1, 6):
        a = phase - i * .13 * TAU
        w = (5 + 2.2 * i)
        v = sway(f - 1.6 * i)            # drag: how fast the body moved a moment ago (y, z)
        k = .45 + .22 * i
        for sd, s in ((1, '.L'), (-1, '.R')):
            P[f'str{i}{s}'] = dict(rot=(np.clip(-v[0] * 150 * k * .6 - v[1] * 170 * k * .5, -34, 34) + w * .5 * math.sin(a + (.5 if sd < 0 else 0)), sd * (w * .35 * math.sin(a * 1 + 1.2) - np.clip(v[1] * 120 * k * .3, -14, 14)), sd * w * .3 * math.cos(a)))
    for n in FXH:
        P.setdefault('fx_' + n, dict(scale=HIDDEN, loc=tuple(A(0, 0, 1.3) - FXH[n][0])))
    return P


# ---- idle: the sand runs, the tablets circle
IL = 90


def idle(f):
    t = f / IL
    s, c = math.sin(TAU * t), math.cos(TAU * t)
    up = .035 * (1 - c) / 2
    ctl = dict(loc=(0, 0, up), hips=(1.0 * s, 0, 2 * s), spine=(.8 * s, 0, 1 * s), chest=(-5 - 1.4 * c, 0, 1.5 * s), neck=(1, 0, 0),
               head=(-9 + 1.6 * math.sin(TAU * t - .9), 1.5 * s, -4 * s), frame=(0, 0, .022 * (1 + math.sin(TAU * t - 1.2 * 1)) / 2), flip=0, pool=1)
    arms = [hands({0: REST_L}, 0, 1, .018 * math.sin(TAU * t - .8)), hands({0: REST_R}, 0, -1, .018 * math.sin(TAU * t - 1.6))]
    T = [(*orbit(i, 120 * t, .035 * math.sin(TAU * (t + i / 3))), 1.0) for i in range(3)]
    # A bob that reads the same after a third of a turn: tablet i takes the place of tablet i + 1.
    return assemble(f, ctl, T, -360 / LOBES * 2 * t, arms, lambda q: (0, .0), TAU * t)


I0 = idle(0)
# Clips begin and end on idle's first frame.
zero = dict(loc=(0, 0, 0), chest=(-6.4, 0, 0), neck=(1, 0, 0), head=(-9 + 1.6 * math.sin(-.9), 0, 0), frame=(0, 0, .022 * (1 + math.sin(-1.2)) / 2))
BR = (.018 * math.sin(-.8), .018 * math.sin(-1.6))


def turn_of(keys, f):
    return pchip(keys, f)


def track(tb):
    """Body motion table with the resting pose at both ends."""
    return lambda k, f: pchip(tb[k], f)


# ---- attack
AL, HIT = 80, 35
at_ = track(dict(
    loc={0: (0, 0, 0), 9: (0, .02, .50), 19: (0, .05, .52), 28: (0, .16, .34), 33: (0, -.26, .20), 47: (0, -.20, .20), 56: (0, 0, .50), 66: (0, 0, .47), 80: (0, 0, 0)},
    hips={0: (0, 0, 0), 9: (-4, 0, 0), 28: (-10, 0, 0), 33: (17, 0, 0), 47: (14, 0, 0), 57: (-3, 0, 0), 80: (0, 0, 0)},
    spine={0: (0, 0, 0), 10: (-4, 0, 0), 29: (-7, 0, 0), 34: (6, 0, 0), 48: (5, 0, 0), 58: (-2, 0, 0), 80: (0, 0, 0)},
    chest={0: zero['chest'], 8: (-4, 0, 12), 18: (-4, 0, -12), 29: (-9, 0, 0), 34: (5, 0, 0), 48: (4, 0, 0), 59: (-5, 0, 8), 68: (-3, 0, -6), 80: zero['chest']},
    neck={0: zero['neck'], 80: zero['neck']},
    head={0: zero['head'], 10: (0, 0, -6), 20: (-4, 0, 6), 29: (-4, 0, 0), 34: (-30, 0, 0), 48: (-27, 0, 0), 58: (-2, 0, 0), 80: zero['head']},
    frame={0: zero['frame'], 8: (0, 0, .28), 19: (0, .02, .30), 28: (0, .10, .16), 34: (0, -.10, .08), 48: (0, -.08, .08), 55: (0, 0, .28), 66: (0, 0, .27), 80: zero['frame']}))
GATE = A(0, -1.28, 1.62)


def gate_slot(i):
    if i == 1:
        return GATE + A(0, 0, .675), tabq(0, 0, 90)
    s = 1 if i == 0 else -1
    return GATE + A(s * .515, 0, 0), tabq(s * 6, 0)


def attack(f):
    c = {k: at_(k, f) for k in ('loc', 'hips', 'spine', 'chest', 'neck', 'head', 'frame')}
    c['flip'] = 180 * ss_(f, 7, 18) + 180 * ss_(f, 55, 66)
    c['pool'] = pchip({0: 1, 7: 1, 11: .30, 17: .30, 27: .8, 33: .45, 48: .40, 54: .3, 65: .30, 78: 1, 80: 1}, f)
    L = {0: REST_L, 7: HIGH, 18: LOW, 28: DRAW, 33: PUSH, 47: PUSH, 56: LOW, 66: HIGH, 80: REST_L}
    R = {0: REST_R, 7: LOW, 18: HIGH, 28: DRAW, 33: PUSH, 47: PUSH, 56: HIGH, 66: LOW, 80: REST_R}
    b = 1 - ss_(f, 0, 8) + ss_(f, 70, 80)
    arms = [hands(L, f, 1, BR[0] * b), hands(R, f, -1, BR[1] * b)]
    T = []
    kick = .10 * math.exp(-max(f - 33, 0) / 4) * (f >= 33)
    for i in range(3):
        a, z = 10 + 2 * i, 52 + 2 * i
        w = ss_(f, a, a + 13) - ss_(f, z, z + 18)
        th = -30 * math.sin(math.pi * min(f / 24, 1)) if f < 24 else 30 * math.sin(math.pi * min(max((f - 52) / 28, 0), 1))
        bob = .035 * math.sin(TAU * i / 3)
        p, q, s = blend(orbit(i, th, bob), gate_slot(i), w, .50 if i == 1 else 0, (1, 1.25), 1.0 if i == 1 else 0)
        d = p - GATE
        T.append((p + unit(d + 1e-6) * kick * w * (np.linalg.norm(d) < 1.2), q, s))
    spin = -360 * 3 / LOBES * (f / AL) - 360 * 2 * ss_(f, 8, 66) + 0
    spin = -(360 / LOBES) * round(9) * (0.35 * f / AL + .65 * ss_(f, 4, 74))
    e = 1.0
    sway = lambda q: (at_('loc', q) - at_('loc', q - 1))[1:]
    P = assemble(f, c, T, spin, arms, sway, TAU * f / AL)
    cy = A(0, 1, 0)
    ay = lambda a: Quaternion((0, 1, 0), math.radians(a))
    fc = A(*c['frame']) + A(0, 0, ZC)
    for a, z in ((7, 18), (55, 66)):
        if a < f < z + 6:
            fade = min((f - a) / 3, 1) * (1 - ss_(f, z - 1, z + 6))
            base = 180 * ss_(f, a, z)
            fxkey(P, 'turn', .55 + .45 * min((f - a) / 4, 1) if fade > .02 else 0, fc, Q(base + 40 * (f > z) * (f - z) / 6))
            if f > z:
                fxkey(P, 'turn', max(1 - (f - z) / 6, 0) ** .6, fc, Q(base + 6 * (f - z)))
    for a, z in ((8, 26), (56, 74)):
        if a < f < z:
            u = (f - a) / (z - a)
            r = .5 + 1.0 * (1 - (1 - u) ** 2)
            fxkey(P, 'dust', (r, 1, r) if u < .8 else (r * (1 - (u - .8) * 4.9), 1, r * (1 - (u - .8) * 4.9)), (0, 0, .03), Q(0, 0, -80 * u))
    for i in range(3):
        a, z = 20 + 2 * i, 51 + i
        if a <= f <= z:
            p, q, s = T[i]
            g = s * (1 + .03 * math.sin(f * 1.3 + i)) * min((f - a + 1) / 3, 1) * min((z - f + 1) / 3, 1)
            fxkey(P, f't{i}', g, p, q)
    if 21 <= f <= 53:
        g = min(1, .25 + (f - 21) / 7) * (1 + .12 * math.exp(-max(f - 32, 0) / 3) * (f >= 32)) * min(1, (54 - f) / 4)
        fxkey(P, 'gate', g, GATE, ay(-6 * (f - 21) - 60 * ss_(f, 30, 48)))
    if 21 <= f <= 33:
        u = (f - 21) / 12
        fxkey(P, 'gather', (math.sin(math.pi * min(u * .8 + .12, 1)) ** .8) * (1.05 - .35 * u), GATE + A(0, .12, 0), ay(240 * u ** 1.4))
    if 32 <= f <= 55:
        ln = pchip({32: .16, 33: .42, 34: .75, 35: 1.0, 47: 1.02, 50: .72, 53: .36, 55: .03}, f)
        th = pchip({32: .7, 35: 1.12, 38: 1, 46: 1, 50: .7, 55: .05}, f)
        tail = pchip({32: 0, 46: 0, 50: 1.5, 53: 3.2, 55: 4.6}, f)
        fxkey(P, 'lance', (th, th, ln), GATE + A(0, .05 - tail, -.0), ay(-41 * (f - 32)))
        fxkey(P, 'coil', (th, th, ln * .96), GATE + A(0, -.05 - tail, 0), ay(-29 * (f - 32) + 40))
    for i in range(3):
        a = 33 + 4 * i
        if a <= f <= a + 9:
            u = (f - a) / 9
            fxkey(P, f'halo{i}', (.55 + .55 * u) * min(1, (1 - u) * 5 + .02), GATE + A(0, -.2 - 4.5 * u ** .8, 0), ay(30 * u))
    HP = GATE + A(0, -LEN + .05, 0)
    if 35 <= f <= 54:
        u = (f - 35) / 19
        g = pchip({0: .45, .10: 1.0, .22: 1.12, .55: 1.05, 1: .02}, u)
        fxkey(P, 'crown', g, HP, ay(-8 * (f - 35)))
    if 35 <= f <= 48:
        u = (f - 35) / 13
        fxkey(P, 'wave', (.35 + 1.35 * (1 - (1 - u) ** 2.2)) * min(1, (1 - u) * 3.5 + .01), HP + A(0, .1, 0), ay(25 * u))
    return P


# ---- defend
DL, G0, G1 = 66, 10, 50
df_ = track(dict(
    loc={0: (0, 0, 0), 4: (0, -.03, .06), 9: (0, .14, -.02), 24: (0, .13, 0), 27: (0, .20, -.02), 36: (0, .14, 0), 50: (0, .13, 0), 66: (0, 0, 0)},
    hips={0: (0, 0, 0), 9: (8, 0, 0), 24: (7, 0, 0), 27: (2, 0, 0), 36: (7, 0, 0), 50: (7, 0, 0), 66: (0, 0, 0)},
    spine={0: (0, 0, 0), 9: (4, 0, 0), 50: (4, 0, 0), 66: (0, 0, 0)},
    chest={0: zero['chest'], 4: (-7, 0, 0), 9: (5, 0, 0), 26: (3, 0, 0), 28: (0, 0, 0), 36: (4, 0, 0), 50: (5, 0, 0), 66: zero['chest']},
    neck={0: zero['neck'], 66: zero['neck']},
    head={0: zero['head'], 9: (-20, 0, 0), 26: (-20, 0, 0), 28: (-14, 0, 0), 36: (-20, 0, 0), 50: (-20, 0, 0), 66: zero['head']},
    frame={0: zero['frame'], 9: (0, .10, .02), 27: (0, .14, .02), 50: (0, .10, .03), 66: zero['frame']}))


def wall_slot(i):
    if i == 1:
        return A(0, -.98, 1.47), tabq(0, 6)
    s = 1 if i == 0 else -1
    return A(s * .505, -.90, 1.43), tabq(s * 20, 6)


def defend(f):
    c = {k: df_(k, f) for k in ('loc', 'hips', 'spine', 'chest', 'neck', 'head', 'frame')}
    c['flip'], c['pool'] = 0, 1
    b = 1 - ss_(f, 0, 6) + ss_(f, 56, 66)
    arms = [hands({0: k, 4: OPEN, 9: WALL, 50: WALL, 58: OPEN, 66: k}, f, s, BR[j] * b) for j, (k, s) in enumerate(((REST_L, 1), (REST_R, -1)))]
    hit = math.exp(-max(f - 26, 0) / 3.5) * (f >= 26)
    T = []
    for i in range(3):
        w = pchip({0: 0, 1 + i % 2: 0, 8 + i % 2: 1.04, 11: 1, 50: 1, 63 + i % 2: 0, 66: 0}, f)
        bob = .035 * math.sin(TAU * i / 3)
        w = min(w, 1.0)
        p, q, s = blend(orbit(i, 0, bob), wall_slot(i), w, .70 if i == 1 else 0, (1, 1.27), 1.0 if i == 1 else 0)
        T.append((p + A(0, .10 * hit * w, .012 * math.sin(f * .35 + i) * w), q @ Quaternion((1, 0, 0), .10 * hit * w), s))
    spin = -(360 / LOBES) * 5 * (f / DL)
    P = assemble(f, c, T, spin, arms, lambda q: (df_('loc', q) - df_('loc', q - 1))[1:], TAU * f / DL)
    for i in range(3):
        if 7 <= f <= 53:
            p, q, s = T[i]
            fxkey(P, f't{i}', s * min((f - 6) / 3, 1) * min((54 - f) / 4, 1) * (1 + .05 * hit), p, q)
    if 3 <= f <= 58:
        g = pchip({3: .25, 9: 1.06, 12: 1, 48: 1, 54: 1.08, 58: .02}, f)
        h = pchip({3: .3, 9: 1, 50: 1, 58: .02}, f)
        ctr = A(0, -.05, pchip({3: .5, 10: 1.12, 50: 1.12, 58: .75}, f))
        tilt = Q(9, 5, 0)
        z = lambda a: Quaternion((0, 0, 1), math.radians(a))
        fxkey(P, 'ringa', g * min(1, h), ctr, tilt @ z(13 * (f - 3)))
        fxkey(P, 'ringb', g * min(1, h) * 1.0, ctr + A(0, 0, .02), tilt @ z(-10 * (f - 3)))
        if 6 <= f <= 55:
            fxkey(P, 'hours', min(1, (f - 5) / 5) * min(1, (56 - f) / 5) * (1 + .06 * hit), ctr + A(0, 0, -.03), tilt @ z(5 * (f - 6)))
    if 4 < f < 26:
        u = (f - 4) / 22
        r = .6 + 1.1 * (1 - (1 - u) ** 2)
        r *= 1 if u < .8 else 1 - (u - .8) * 4.9
        fxkey(P, 'dust', (r, 1, r), (0, 0, .03), Q(0, 0, 90 * u))
    return P


every = lambda fn, L, step=1: {f: fn(f) for f in range(0, L + 1, step)}
m.clip('idle', IL, every(idle, IL), loop=True)
m.clip('attack', AL, every(attack, AL), hit=HIT)
m.clip('defend', DL, every(defend, DL), guard=(G0, G1))

# ---- summon: three tablets stand shut round a stopped glass; they open, the glass turns over and the sand begins to run
NL_ = 64
sm_ = track(dict(
    loc={0: (0, .02, -.02), 9: (0, .02, -.02), 24: (0, .02, .46), 34: (0, 0, .40), 47: (0, 0, -.025), 54: (0, 0, 0), 64: (0, 0, 0)},
    hips={0: (6, 0, 0), 10: (6, 0, 0), 26: (-6, 0, 0), 36: (-5, 0, 0), 48: (4, 0, 0), 64: (0, 0, 0)},
    spine={0: (8, 0, 0), 10: (8, 0, 0), 26: (-6, 0, 0), 36: (-5, 0, 0), 50: (2, 0, 0), 64: (0, 0, 0)},
    chest={0: (12, 0, 0), 10: (13, 0, 0), 26: (-13, 0, 0), 37: (-12, 0, 0), 50: (-3, 0, 0), 64: zero['chest']},
    neck={0: (8, 0, 0), 10: (8, 0, 0), 22: zero['neck'], 64: zero['neck']},
    head={0: (26, 0, 0), 11: (26, 0, 0), 20: (-16, 0, 0), 37: (-14, 0, 0), 64: zero['head']},
    frame={0: (0, 0, .0), 9: (0, 0, .0), 22: (0, 0, .30), 34: (0, 0, .27), 47: (0, 0, .0), 64: zero['frame']}))
FOLDED = ((.10, -.36, 1.60), (-.62, -.30, .72), (-.1, .9, .2), (.8, .1, -.7), 14)
LIFTED = ((.80, -.16, 1.96), (.55, -.25, .80), (-.35, -.55, .75), (.5, .5, -.7), 6)


def summon(f):
    c = {k: sm_(k, f) for k in ('loc', 'hips', 'spine', 'chest', 'neck', 'head', 'frame')}
    c['flip'] = -180 * (1 - ss_(f, 17, 33))
    c['pool'] = pchip({0: .3, 16: .3, 33: .3, 47: .85, 60: 1, 64: 1}, f)
    b = ss_(f, 50, 64)
    arms = [hands({0: FOLDED, 11: FOLDED, 24: LIFTED, 37: LIFTED, 60: k, 64: k}, f, s, BR[j] * b) for j, (k, s) in enumerate(((REST_L, 1), (REST_R, -1)))]
    T, glow = [], []
    for i in range(3):
        w = pchip({0: 0, 12 + i: 0, 28 + i: 1, 64: 1}, f)
        far = math.sin(math.pi * min(max((f - 12 - i) / 34, 0), 1))
        az = (1 - w) * math.radians((62, 180, 298)[i]) + w * math.radians(60 + 120 * i - 200 * (1 - ss_(f, 14, 62)))
        r = (1 - w) * .62 + w * RAD + .28 * far
        z = (1 - w) * 1.42 + w * (TZ + .035 * math.sin(TAU * i / 3)) + .30 * far
        p = A(math.sin(az) * r, -math.cos(az) * r, z)
        T.append((p, tabq(math.degrees(az), -18 * w), 1 + .25 * (1 - w)))
        glow.append(min(max(f, 0) / 5, 1) * (1 - ss_(f, 26, 40)))
    P = assemble(f, c, T, -(360 / LOBES) * 6 * ss_(f, 14, 64), arms, lambda q: (sm_('loc', q) - sm_('loc', q - 1))[1:], TAU * f / NL_)
    for i in range(3):
        if glow[i] > .02:
            fxkey(P, f't{i}', T[i][2] * glow[i], *T[i][:2])
    fc = A(*c['frame']) + A(0, 0, ZC)
    if 17 < f < 38:
        fxkey(P, 'turn', min((f - 17) / 4, 1) * (1 - ss_(f, 31, 38)), fc, Q(-180 * (1 - ss_(f, 17, 33)) + 4 * max(f - 33, 0)))
    for a, z in ((11, 30), (45, 63)):
        if a < f < z:
            u = (f - a) / (z - a)
            r = .5 + 1.15 * (1 - (1 - u) ** 2)
            r *= 1 if u < .8 else 1 - (u - .8) * 4.9
            fxkey(P, 'dust', (r, 1, r), (0, 0, .03), Q(0, 0, -80 * u))
    if 13 <= f <= 48:                        # hour marks open round him and fade
        fxkey(P, 'hours', (.45 + .6 * ss_(f, 13, 26)) * min(1, (f - 12) / 4) * min(1, (49 - f) / 7), A(0, 0, 1.0), Q(0, 0, 5 * f))
    return P



m.clip('summon', NL_, every(summon, NL_))

if __name__ == '__main__':
    if os.environ.get('TRIS'):
        tally = {}
        for g in m.parts:
            k = (next(iter(g.w[1])), g.mat.split(':')[0])
            tally[k] = tally.get(k, 0) + sum(len(q) - 2 for q in g.f)
            if np.isnan(g.v).any():
                print('NAN', k, len(g.v))
        print(sorted(((n, *k) for k, n in tally.items()), reverse=True)[:45])
        sys.exit()
    m.finish(soft=1, ao=0 if os.environ.get('FAST') else .4, ao_dist=.3, ao_tint='#5a3a2a', card=dict(clip='attack', frame=27, yaw=-36, pitch=9, zoom=1.26, shift=(.075, -.012)))

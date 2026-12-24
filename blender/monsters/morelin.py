"""Morelin, Spore Conjurer: a stout little hedge mage under a mushroom cap, with a puffball staff and a lantern snail.

On top of the kit this script adds:
  onto()   lays leaves, spots and lines on curved surfaces
  Morelin  exact weights for robe and cap, and softer baked shade
  drag()   springs for cap, moustache, hem and eyestalks
Staff, snail and the great shelter cap are modelled apart from him (so that baked shade does not stain) and brought in by the stance.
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

CAP0, CAP1, CAP2 = '#3a1a78', '#6a35bd', '#a274ea'      # the Magician deck is violet
CREAM0, CREAM1 = '#ecd0a0', '#fff4dc'
MOSS0, MOSS1, MOSS2 = '#24521f', '#4c8a2c', '#9ccb4a'
ROBE0, ROBE1 = '#35206e', '#7d55c8'
CORAL0, CORAL1, CORAL2 = '#e8431f', '#ff7a45', '#ffc08a'
BARK0, BARK1 = '#4a2a1c', '#8f5a34'
GOLD0, GOLD1 = '#a8691f', '#f7c766'
SKIN0, SKIN1 = '#d9986a', '#f6cfa0'
INK = '#2c1a26'
GLOW = 'glow:#ff7a45'


class Morelin(Monster):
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
    at.foreach_set('color', c0 * .5 + c1 * .5)


_kit._bake_ao = _ao_soft

m = Morelin('morelin', 'Morelin, Spore Conjurer', attribute='EARTH', type='Plant', level=3, atk=1400, defense=1900,
            accent='#ff7a45', deck='Magician', role='small', range='ranged',
            lore='He planted a single spell beneath the old oak and forgot which one. The village that stood there is very quiet '
                 'now, and the mushrooms greet him by name.')

# ---------------------------------------------------------------- skeleton

NH = 8
CAP_R = .50
STAFF, STAFF_AT = A(-2.4, 0, 0), A(-.405, -.200, 0)
SNAIL, SNAIL_AT = A(2.4, 0, 0), A(.72, -.14, 0)
BIG, BIG_AT = A(0, 4.0, 0), A(0, -.80, 0)

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .30), (0, 0, .46), 'root')
m.bone('chest', (0, 0, .46), (0, 0, .66), 'hips')
m.bone('head', (0, 0, .68), (0, 0, .88), 'chest')
for q, n in ((1, '.L'), (-1, '.R')):
    m.bone('eye' + n, (q * .078, -.19, .845), (q * .078, -.19, .895), 'head')
    m.bone('brow' + n, (q * .08, -.21, .915), (q * .08, -.21, .955), 'head')
SH, EL, WR = A(.165, 0, .60), A(.315, .01, .60), A(.455, 0, .60)
for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    m.bone('arm1' + n, SH * q, EL * q, 'chest')
    m.bone('arm2' + n, EL * q, WR * q, 'arm1' + n)
    m.bone('hand' + n, WR * q, (WR + A(.10, 0, 0)) * q, 'arm2' + n)
    m.bone('sleeve' + n, (EL + A(.03, 0, -.03)) * q, (WR + A(0, 0, -.18)) * q, 'arm2' + n)
    m.bone('foot' + n, A(.13, -.10, .05) * q, A(.14, -.34, .05) * q, 'root')
m.bone('skirt', (0, 0, .15), (0, 0, .3), 'root')

# ---------------------------------------------------------------- surfaces and ornaments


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
    rs = [lay(1, 0), lay(1, -thick * .7), lay(.92, -thick - bulge * .1)]
    rs += [lay(t, -thick - bulge * (1 - t * t)) for t in np.linspace(.92, 0, n + 1)[1:-1]]
    return _stitch(rs + [np.array([[c[0], -thick - bulge, c[1]]])], False, 60)


def circle(r, n=24):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([r * cos(a), r * sin(a)], 1)


def cloth(g):
    return g.use('cloth').surface('smooth')


# ---------------------------------------------------------------- robe: a bell under four rows of leaves

_PZ = [.035, .08, .16, .26, .36, .45, .53, .60, .66, .70, .73]
_PR = [.335, .352, .340, .312, .282, .256, .232, .205, .172, .140, .105]
_sp = spline(np.stack([_PZ, _PR], 1), 8)
prof = lambda z: np.interp(z, _sp[:, 0], _sp[:, 1])


def robe(a, z, off=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    r = prof(z) + off
    return np.stack([r * sin(a), -r * cos(a) * .96, z], -1)


for i in range(NH):
    a = 2 * pi * i / NH
    m.bone(f'hem{i}', robe(a, .27), robe(a, .04), 'skirt')


def robe_w(g, z0=None):
    """Chest above, hips in the middle, and the hem on its own ring of bones that stays on the ground."""
    x, y, z = g.v.T
    a = np.arctan2(x, -y) % (2 * pi)
    hem, top = smoothstep(z, .34, .10), smoothstep(z, .40, .54)
    w = {'chest': (1 - hem) * top, 'hips': (1 - hem) * (1 - top)}
    q = a / (2 * pi) * NH
    k = np.floor(q).astype(int) % NH
    t = smoothstep(q - np.floor(q))
    for i in range(NH):
        w[f'hem{i}'] = hem * ((k == i) * (1 - t) + ((k + 1) % NH == i) * t)
    g.w = ('map', {n: v for n, v in w.items() if v.max() > 0}, 0)
    return g


ang = np.linspace(0, 2 * pi, 64, endpoint=False)
zs = np.linspace(.73, .035, 18)
rows = [robe(ang, z) for z in zs] + [robe(ang, .028, -.01)] + [robe(ang, z, -.02) for z in (.05, .14, .26)]
m.add(robe_w(cloth(rings(rows).grad('#1f1244', ROBE0, 'z', .0, .6))))


def leaf_shape(w, h, n=9):
    """A clean leaf hanging from z = 0 to -h: broad shoulders, one soft step on each side, a drawn point."""
    t = np.linspace(0, 1, n) ** .9
    half = w / 2 * np.interp(t, [0, .10, .35, .55, .62, .80, 1], [.80, .94, 1.0, .93, .88, .60, 0])
    r = np.stack([half, -t * h], 1)
    return np.vstack([r, (r * [-1, 1])[-2::-1]])


def leaf_row(z0, w, h, n, lift, c0, c1, phase=0.0, skip=0.0, wt=robe_w, surf=robe, flare=.03):
    """One ordered row of overlapping leaves; every second one lies a little lower."""
    for low in (0, 1):
        for i in range(n):
            if i % 2 != low:
                continue
            a = 2 * pi * (i + phase) / n
            d = (a + pi) % (2 * pi) - pi
            if abs(d) < skip:
                continue
            off = lift + .010 * (1 - low)

            def fn(x, z, a=a, off=off):
                zz = z0 + z
                r = np.maximum(prof(np.clip(zz, .035, .73)), .12)
                return surf(a + x / r, zz, off + flare * np.clip(-z / h, 0, 1.2) ** 2)
            g = onto(flat(leaf_shape(w, h), .010, .012, 2), fn)
            t = -g.p0[:, 2] / h
            g.col[:, :3] = mix(c0, c1, smoothstep(t, 0, 1))
            edge = smoothstep(np.abs(g.p0[:, 1]), .011, .002)
            g.tint('#c3a4f2', edge * .45)
            m.add(wt(cloth(g)))
            if wt is not robe_w:         # the mantle stays calm
                continue
            v = [(0, -h * q_) for q_ in (.12, .34, .57, .78)]
            p = np.array([fn(np.array([x]), np.array([z]))[0] for x, z in v])
            nrm = A(sin(a), -cos(a), .15)
            m.add(wt(cloth(tube(p + nrm * .018, [.0085, .0095, .0085, .0045], 5, 1).paint(MOSS2))))


leaf_row(.250, .270, .212, 10, .006, '#43278a', '#7a4fc6', .5)
leaf_row(.385, .245, .190, 10, .014, '#5535a0', '#9570dc', 0, .25)
leaf_row(.520, .225, .185, 9, .022, '#43278a', '#7a4fc6', .5, .25)

# Cream tunic front with three coral toadstool buttons.
gap = lambda z: .055 + .055 * smoothstep(z, .60, .10)
z = np.linspace(.62, .06, 15)
cols = [robe(gap(z) / prof(z) * s, z, .016 - .010 * s * s) for s in np.linspace(-1, 1, 9)]
g = loft([np.array(c) for c in cols], sharp=180)
if (g.normals()[:, 1].mean()) > 0:
    g.f = [q[::-1] for q in g.f]
m.add(robe_w(cloth(g.grad(CREAM0, CREAM1, 'z', .05, .6))))
for q in (1, -1):
    m.add(robe_w(tube(robe(q * gap(z) / prof(z), z, .010), .0095, 8, 2).grad(GOLD0, GOLD1, 'z', .0, .6).use('metal')))
for z in (.17, .275, .38):
    m.add(robe_w(ball((.024, .015, .021), 16, 8).move(*robe(0, z, .024)).paint(CORAL0).use('skin')))

# Belt of rope with a gold snail clasp, low on the round belly.
bz = .425
m.add(robe_w(cloth(rings([robe(ang, bz + dz, o) for dz, o in ((.026, .030), (.018, .044), (0, .049), (-.018, .046), (-.026, .034))]).grad(BARK0, BARK1, 'z'))))


def spiral(R, turns, r, n=30):
    """A flat spiral line in the XZ plane."""
    t = np.linspace(.06, 1, n)
    a = 2 * pi * turns * t
    return tube(np.stack([R * t * cos(a), 0 * t, R * t * sin(a)], 1), [r * (.55 + .45 * k) for k in t], 8, 1, up=(0, 1, 0))


m.add(robe_w(spiral(.044, 2.1, .0105).move(*robe(0, bz, .058)).paint(GOLD1).use('metal')))

# Mantle: broad leaves over the shoulders, longer behind.


def mantle(a, z, off=0.0):
    p = robe(a, z, off)
    k = smoothstep(z, .72, .52)
    return p * np.stack([1 + .22 * k, 1 + .16 * k, np.ones_like(k)], -1)


def mantle_w(g):
    x, z = g.v[:, 0], g.v[:, 2]
    s = smoothstep(np.abs(x), .10, .27) * smoothstep(z, .30, .50) * .45
    g.w = ('map', {'chest': 1 - s, 'arm1.L': s * (x > 0), 'arm1.R': s * (x < 0)}, 0)
    return g


leaf_row(.71, .245, .260, 8, .020, '#5a2f9e', '#a67fe6', .5, .22, mantle_w, mantle, .040)
leaf_row(.745, .185, .150, 7, .036, '#4c9440', '#a4d65a', .5, .16, mantle_w, mantle, .03)
m.add(rings([np.stack([r * sin(ang[::2]), -r * cos(ang[::2]), np.full(32, z)], 1) for r, z in
             ((.115, .690), (.142, .700), (.150, .718), (.138, .734), (.10, .738))]).paint(GOLD1).use('metal'), 'chest')

# ---------------------------------------------------------------- head: a round stem with a big nose, sleepy eyes and a moustache

HC, HR = A(0, 0, .845), A(.205, .195, .185)


def globe(x, z, lift=0.0):
    az, el = np.asarray(x, float) / .2, np.asarray(z, float) / .19
    n = np.stack([sin(az) * cos(el), -cos(az) * cos(el), sin(el)], -1)
    return HC + n * (HR + lift)


face = lambda lift, dx=0, dz=0: (lambda x, z: globe(x + dx, z + dz, lift))
g = ball(tuple(HR), 40, 24).grad(SKIN0, SKIN1, 'z', -.15, .10)
for q in (1, -1):
    g.tint(CORAL1, lambda v, n: .55 * smoothstep(np.linalg.norm(v - A(q * .125, -.135, -.03), axis=1), .075, .02))
m.add(g.move(*HC).use('skin'), 'head')
for q, n in ((1, '.L'), (-1, '.R')):
    ex, ez = q * .076, .018
    m.add(onto(flat(circle(1, 26) * [.040, .046], .004, .010, 3), face(.0, ex, ez)).paint(CREAM1).use('skin'), 'eye' + n)
    m.add(onto(flat(circle(1, 24) * [.0285, .035], .004, .006, 3), face(.0125, ex - q * .003, ez - .003)).paint(INK).use('glow:#2c1a26'), 'eye' + n)
    m.add(onto(flat(circle(1, 14) * [.0095, .0115], .003, .003, 2), face(.0215, ex + .007, ez + .012)).paint('#ffffff').use('glow:#ffffff'), 'eye' + n)
    m.add(onto(flat(circle(1, 12) * [.0055, .0065], .003, .002, 1), face(.0215, ex - .008, ez - .013)).paint(CORAL1).use(GLOW), 'eye' + n)
    # half lid
    lid = np.vstack([np.stack([.045 * cos(t), .050 * sin(t)]) for t in np.radians(np.linspace(18, 162, 12))])
    m.add(onto(flat(lid, .017, .010, 2), face(.004, ex, ez)).paint(SKIN0).use('skin'), 'eye' + n)
    # ears like small shelf mushrooms
    e = lathe([(.012, -.02), (.030, -.012), (.048, .012), (.044, .026), (.020, .034), (0, .036)], 20, 2)
    m.add(e.rot(0, q * 90, 0).scale(1, .8, 1.15).move(q * .19, .01, .845).grad(SKIN1, CORAL1, 'x', q * .19, q * .23).use('skin'), 'head')
    # brow: a soft cream tuft that sweeps up
    p = [globe(q * .020, .092, .014), globe(q * .068, .112, .032), globe(q * .122, .088, .044), globe(q * .165, .036, .064)]
    m.add(cloth(tube(p, [(.015, .013), (.026, .020), (.022, .017), 0] if False else [.014, .024, .021, 0], 12, 5).grad(CREAM0, CREAM1, 'z')), 'brow' + n)
m.add(ball((.056, .058, .050), 24, 14).move(0, -.232, .832).grad(CORAL1, '#ffb489', 'z').use('skin'), 'head')
MU = {}
for q, n in ((1, '.L'), (-1, '.R')):
    # Two overlapping waves of hair on each side, with a curl at the tip.
    p = [(q * .012, -.222, .785), (q * .090, -.268, .785), (q * .185, -.285, .700), (q * .215, -.300, .560), (q * .180, -.325, .420), (q * .215, -.350, .315),
         (q * .285, -.350, .320), (q * .290, -.345, .370)]
    MU[n] = m.chain('mous' + n[1], [p[0], p[2], p[3], p[4], p[6]], 'head')
    m.add(cloth(tube(p, [.026, .054, .058, .050, .037, .026, .016, 0], 16, 6).grad('#e9cfa4', CREAM1, 'z', .3, .72)), bones=MU[n], power=5)
    p = [(q * .010, -.240, .775), (q * .075, -.302, .762), (q * .125, -.328, .665), (q * .110, -.340, .560), (q * .135, -.350, .480)]
    m.add(cloth(tube(p, [.022, .042, .042, .028, 0], 14, 6).grad(CREAM0, '#ffffff', 'z', .48, .76)), bones=MU[n], power=5)
    m.add(ring(.0445, .0095, 24, 8).aim((q * .187, -.322, .445), (-q * .22, -.16, -1)).paint(GOLD1).use('metal'), MU[n][2])

# ---------------------------------------------------------------- the cap

TILT = -27
HO = A(0, .020, .955)
RT = np.array(Euler((math.radians(TILT), math.radians(-5), 0)).to_matrix())
hat = lambda p: HO + np.asarray(p, float) @ RT.T
_dome = spline(np.array([(0, .335), (.10, .328), (.215, .292), (.318, .222), (.398, .128), (.446, .030), (.456, -.035)]), 8)
_dl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_dome, axis=0), axis=1))])
DL = _dl[-1]


def dome(a, t):
    """Smooth top of the cap: t = 0 at the crown, 1 at the rim. The front is shorter and lifts, so the face stays open."""
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    r, z = np.interp(t * DL, _dl, _dome[:, 0]), np.interp(t * DL, _dl, _dome[:, 1])
    f = ((1 + cos(a)) / 2) ** 2
    r = r * (1 - .22 * f * t ** 2)
    z = z + (.060 * f + .010 * cos(3 * a + .4)) * t ** 3
    return np.stack([r * sin(a), -r * cos(a), z], -1)


m.bone('cap', hat((0, 0, -.02)), hat((0, 0, .14)), 'head')
FL = [(0, 'capF'), (pi / 2, 'cap.L'), (pi, 'capB'), (-pi / 2, 'cap.R')]
for a, n in FL:
    m.bone(n, hat(dome(a, .55)), hat(dome(a, 1)), 'cap')


def cap_w(g):
    p = (g.v - HO) @ RT
    a, t = np.arctan2(p[:, 0], -p[:, 1]), smoothstep(np.hypot(p[:, 0], p[:, 1]), .24, .50)
    w = {'cap': 1 - t}
    for c, n in FL:
        w[n] = t * np.maximum(cos(a - c), 0) ** 2
    g.w = ('map', w, 0)
    return g


def plane(fn, ca, ct, L):
    """Local coordinates round a point of a dome: x along the ring, z towards the crown."""
    q0 = ct * L * A(sin(ca), -cos(ca))
    r0 = max(float(np.hypot(*fn(ca, ct)[:2])), .02)
    s = 1.0 if ct < .08 else ct * L / r0

    def f(x, z):
        ex, ez = A(cos(ca), sin(ca)), A(-sin(ca), cos(ca))
        q = q0 + np.multiply.outer(x * s, ex) + np.multiply.outer(z, ez)
        return fn(np.arctan2(q[..., 0], -q[..., 1]), np.hypot(q[..., 0], q[..., 1]) / L)
    return f


def mushroom_cap(fn, put, wt, L, gills=26, seg=88, spots=(), rim=.0135, glow=True):
    """Dome, rolled rim, gills below, raised spots and a glowing line above the rim."""
    an = np.linspace(0, 2 * pi, seg, endpoint=False)
    ts = np.linspace(.015, 1, 16)
    g = rings([[put(fn(0, 0))]] + [put(fn(an, t)) for t in ts])
    t = np.concatenate([[0], np.repeat(ts, seg)])
    g.col[:, :3] = mix(CAP2, CAP1, smoothstep(t, .0, .65))
    g.tint(CAP0, smoothstep(t, .62, 1.0) * .9)
    axis = put(A(0, 0, 1)) - put(A(0, 0, 0))
    if ((g.v - put(A(0, 0, -.2))) * g.normals()).sum(1).mean() < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(wt(g.use('skin')))
    edge = fn(an, 1.0)
    under = []
    for k, dz, w in ((1.0, 0, 0), (.985, -.030, 0), (.94, -.034, 0), (.90, -.012, .3), (.74, .035, 1), (.52, .075, 1), (.34, .095, .6), (.22, .085, 0), (.03, .075, 0)):
        p = edge * [k, k, 1] + [0, 0, dz * L / .66]
        p[:, 2] += w * .015 * L / .66 * cos(gills * an)
        under.append(put(p))
    g = rings(under)
    k = np.repeat(np.arange(9), seg)
    rid = np.tile(cos(gills * an), 9)
    g.col[:, :3] = mix(CREAM0, CREAM1, smoothstep(k, 0, 3))
    g.tint(CORAL1, smoothstep(k, 2, 7) * .75 * smoothstep(rid, -.6, .8))
    if (g.normals()[seg * 4:] @ axis).mean() > 0:
        g.f = [q[::-1] for q in g.f]
    m.add(wt(cloth(g)))
    if glow:
        q = [put(fn(an, .925 + .016 * cos(s)) + A(0, 0, 1) * 0 + (fn(an, .925) - fn(an, .925) * [.97, .97, 1]) * (.35 + .75 * sin(s))) for s in np.linspace(0, 2 * pi, 6, endpoint=False)]
        m.add(wt(rings(q + [q[0]]).paint(CORAL1).use(GLOW)))
    for a, t, r in spots:
        o = circle(1, 22 if r > .05 * L / .66 else 16) * r
        g = onto(flat(o, .010 * L / .66, .022 * r / .08 * L / .66, 2), lambda x, z, f=plane(fn, a, t, L): put(f(x, z)))
        d = np.hypot(g.p0[:, 0], g.p0[:, 2]) / r
        g.col[:, :3] = mix(CREAM1, CREAM0, smoothstep(d, .5, 1))
        m.add(wt(g.use('skin')))


SPOTS = [(0, 0, .088)] + [(2 * pi * (i + .5) / 6, .43, .062 if i % 2 else .050) for i in range(6)] + \
        [(2 * pi * i / 12 + .0, .745, .036 if i % 2 else .046) for i in range(12) if i not in (5, 6, 7)]
SPOTS = [q for q in SPOTS if not (q[1] == .43 and abs(q[0] - pi) < .6)]
mushroom_cap(dome, hat, cap_w, DL, spots=SPOTS)
# His sign, on the back of the cap where everyone behind him can see it: a glowing spiral in a gold ring.
sign = lambda g, lift=0.0: cap_w(onto(g, lambda x, z, f=plane(dome, pi, .60, DL): hat(f(x, z))))
m.add(sign(flat(circle(.118, 40), .010, .006, 3)).paint(CAP0).use('skin'))
g = ring(.118, .0135, 44, 8).rot(90, 0, 0)
m.add(sign(g.move(0, -.006, 0)).paint(GOLD1).use('metal'))
m.add(sign(spiral(.084, 2.0, .0125, 40).move(0, -.018, 0)).paint(CORAL1).use(GLOW))
for i in range(8):
    a = 2 * pi * (i + .5) / 8
    m.add(sign(flat(circle(.0135, 10), .008, .008, 1).move(.146 * cos(a), 0, .146 * sin(a))).paint(GOLD1).use('metal'))
# Where the cap sits on his head.
m.add(cap_w(cloth(rings([hat(np.stack([r * sin(ang), -r * cos(ang), np.full(64, z)], 1)) for r, z in
                         ((.150, .062), (.192, .040), (.205, .010), (.200, -.018), (.180, -.026))]).grad(CREAM0, CREAM1, 'z'))))


def small_mushroom(base, up_, h, R, bone, lean=0.0):
    """A little mushroom that grows on something."""
    base, up_ = A(*base), unit(up_)
    side = unit(np.cross(up_, A(0, 1, .2)))
    p = [base - up_ * .02, base + up_ * h * .5 + side * lean * .5, base + up_ * h + side * lean]
    m.add(cloth(tube(p, [R * .36, R * .27, R * .30], 14, 5).grad(CREAM0, CREAM1, 'z')), bone)
    c = lathe([(0, R * .72), (R * .4, R * .66), (R * .80, R * .36), (R, -.02 * R), (R * .93, -R * .16), (R * .6, -R * .04), (R * .2, R * .02)], 24, 3)
    c.col[:, :3] = mix(CORAL0, CORAL1, smoothstep(c.v[:, 2], 0, R * .7))
    c.tint(CREAM0, smoothstep(c.v[:, 2], .02 * R, -.06 * R))
    d = unit(p[2] - p[1])
    m.add(c.aim(p[2], d).use('skin'), bone)
    for a, e, r in ((0, 90, .2), (0, 42, .15), (72, 42, .12), (144, 42, .15), (216, 42, .12), (288, 42, .15)):
        a, e = math.radians(a), math.radians(e)
        n = A(cos(e) * cos(a), cos(e) * sin(a), sin(e))
        s = ball((R * r, R * r, R * .06), 14, 6).aim(A(0, 0, 0), unit(n * [1, 1, 1.25])).move(*(n * [R * .93, R * .93, R * .735]))
        m.add(s.aim(p[2], d).paint(CREAM1).use('skin'), bone)


q = hat(dome(math.radians(82), .33))
m.bone('sprout', q, q + A(-.02, .03, .2), 'cap')
small_mushroom(q, (.34, -.06, 1), .135, .092, 'sprout', -.02)
q = hat(dome(math.radians(116), .42))
small_mushroom(q, (.60, .40, 1), .072, .058, 'sprout', .01)

# ---------------------------------------------------------------- sleeves, hands, clogs

for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    N, X = 36, np.linspace(.10, .43, 13)
    k = (X - .10) / .33
    b = np.linspace(0, 2 * pi, N, endpoint=False)
    ry, rz, cz = .062 + .042 * k ** 1.5, .064 + .066 * k ** 1.5, .602 - .035 * k ** 1.7
    # The cuff is cut into five leaf points.
    pts = lambda x, a, c, z, w: np.stack([x + w * .030 * np.abs(cos(2.5 * b)) ** 1.3, a * cos(b), z + c * sin(b)], 1) * q
    rows = [pts(x, a, c, z, k_ ** 3) for x, a, c, z, k_ in zip(X, ry, rz, cz, k)]
    kk = len(rows)
    rows += [pts(X[-1] + .001, ry[-1] - .009, rz[-1] - .009, cz[-1], 1)] + [pts(x, a - .013, c - .013, z, k_ ** 3) for x, a, c, z, k_ in list(zip(X, ry, rz, cz, k))[::-1][:6]]
    g = rings(rows)
    out = np.arange(len(g.v)) < N * kk
    g.col[:, :3] = np.where(out[:, None], mix(ROBE0, ROBE1, smoothstep(np.abs(g.v[:, 0]), .12, .44)), rgb('#c85a30'))

    def sleeve_w(g, n=n):
        x, z = np.abs(g.v[:, 0]), g.v[:, 2]
        up, sl = smoothstep(x, .27, .36), smoothstep(z, .60, .48) * smoothstep(x, .33, .42) * .8
        g.w = ('map', {'arm1' + n: 1 - up, 'arm2' + n: up * (1 - sl), 'sleeve' + n: up * sl}, 0)
        return g
    m.add(sleeve_w(cloth(g)))
    e = [pts(X[-1] + .001 + .007 * cos(s), ry[-1] - .004 + .009 * sin(s), rz[-1] - .004 + .009 * sin(s), cz[-1], 1) for s in np.linspace(0, 2 * pi, 7, endpoint=False)]
    m.add(sleeve_w(rings(e + [e[0]]).paint(MOSS2).use('cloth')))
    # Round hand: the right one is a fist round the staff, the left one is open.
    W0 = WR
    parts = [tube([W0 + A(-.10, 0, 0), W0], [.032, .032], 14, 3), ball((.052, .050, .042), 18, 12).move(*(W0 + A(.045, 0, 0)))]
    if n == '.L':
        for y, l in ((-.034, .052), (0, .062), (.034, .050)):
            parts.append(tube([W0 + A(.07, y * .8, .004), W0 + A(.075 + l * .6, y * 1.15, 0), W0 + A(.08 + l, y * 1.3, -.012)], [.0225, .0215, .019], 12, 4))
        parts.append(tube([W0 + A(.02, -.035, .01), W0 + A(.048, -.075, .012), W0 + A(.078, -.086, .008)], [.023, .021, .018], 12, 4))
    else:
        for z_ in (-.036, 0, .036):
            parts.append(tube([W0 + A(.070, .034, z_), W0 + A(.112, .010, z_), W0 + A(.110, -.040, z_), W0 + A(.066, -.054, z_)], [.0225, .0225, .0215, .019], 12, 4))
        parts.append(tube([W0 + A(.03, -.030, .035), W0 + A(.060, -.062, .042), W0 + A(.092, -.066, .030)], [.022, .021, .018], 12, 4))
    hnd = fuse([p if q[0] > 0 else p.mirrored() for p in parts], voxel=.0075, smooth=8, tris=1500).grad(SKIN1, SKIN0, 'x', q[0] * .44, q[0] * .62).use('skin')
    m.add(hnd, bones=['arm2' + n, 'hand' + n], power=8)
    # Clogs
    f = [(.12, .02, .16), (.12, .00, .09), (.125, -.10, .058), (.135, -.24, .060), (.140, -.335, .075), (.142, -.375, .110)]
    m.add(tube([A(*p) * q for p in f], [(.05, .05), (.06, .055), (.078, .056), (.086, .058), (.060, .046), (.018, .018)], 20, 5).grad(BARK0, BARK1, 'y', .0, -.34).use('skin'), 'foot' + n)
    m.add(tube([A(.123, -.02, .013) * q, A(.133, -.20, .013) * q, A(.140, -.33, .015) * q], [(.062, .013), (.084, .013), (.058, .013)], 16, 4).paint('#e9b271').use('skin'), 'foot' + n)

# ---------------------------------------------------------------- staff

S = lambda *p: STAFF + A(*p)
m.bone('staff', S(0, 0, 0), S(0, 0, .62), 'root')
m.bone('puff', S(0, 0, 1.22), S(0, 0, 1.36), 'staff')
wood = lambda g: g.grad(BARK0, '#a9713f', 'z', 0, 1.2).use('skin')
p = [S(0, 0, .0), S(.012, .0, .12), S(-.014, .006, .30), S(.0, 0, .48), S(.0, 0, .66), S(.018, -.004, .82), S(-.010, 0, .97), S(0, 0, 1.08)]
m.add(wood(tube(p, [.026, .027, .031, .027, .027, .034, .030, .044], 14, 6)), 'staff')
for z_, r in ((.30, .043), (.82, .046)):       # two smooth knots
    c = S(-.012 if z_ < .5 else .017, 0, z_)
    m.add(wood(ball((r, r, r * .72), 18, 10).move(*c)), 'staff')
for a in (20, 140, 260):       # three curling arms hold the puffball
    a = math.radians(a)
    d = A(cos(a), sin(a), 0)
    p = [S(0, 0, 1.05), S(0, 0, 1.09) + d * .06, S(0, 0, 1.17) + d * .125, S(0, 0, 1.28) + d * .138, S(0, 0, 1.345) + d * .098, S(0, 0, 1.325) + d * .062]
    m.add(wood(tube(p, [.028, .028, .024, .018, .013, .009], 10, 5)), 'staff')
m.add(ring(.040, .013, 24, 8).move(*S(0, 0, 1.055)).paint(GOLD1).use('metal'), 'staff')
m.add(ring(.034, .011, 24, 8).move(*S(0, 0, .03)).paint(GOLD1).use('metal'), 'staff')
PF = S(0, 0, 1.225)
g = ball((.103, .103, .098), 32, 18)
g.col[:, :3] = mix('#d2330f', '#ff8038', smoothstep(g.v[:, 2], -.09, .08))
m.add(g.move(*PF).use(GLOW), 'puff')
for k, (n_, e) in enumerate(((1, 90), (6, 45), (8, 2), (6, -38))):     # even rows of pale pearls on the puffball
    for i in range(n_):
        a, e_ = 2 * pi * (i + .5 * (k % 2)) / n_, math.radians(e)
        d = A(cos(e_) * cos(a), cos(e_) * sin(a), sin(e_))
        m.add(ball(.0165, 8, 5).move(*(PF + d * [.105, .105, .100])).paint('#ffe9c4').use('glow:#ffd9a8'), 'puff')
for a, z_ in ((200, .96), (330, .90)):     # two leaves
    a = math.radians(a)
    d = A(cos(a), sin(a), .35)
    lf = flat(leaf_shape(.085, .15), .008, .008, 2).rot(180, 0, 0)
    lf.v[:, 1] *= -1
    lf.f = [q[::-1] for q in lf.f]
    m.add(cloth(lf.aim(S(0, 0, z_), unit(d), (-d[0], -d[1], 1)).grad(MOSS1, MOSS2, 'z')), 'staff')

# ---------------------------------------------------------------- the snail with a lantern shell

KS = 1.18
N_ = lambda *p: SNAIL + A(*p) * KS
m.bone('snail', N_(0, .05, 0), N_(0, .05, .15), 'root')
m.bone('shell', N_(0, .06, .10), N_(0, .06, .34), 'snail')
neck = m.chain('neck', [N_(0, -.10, .06), N_(0, -.25, .10), N_(0, -.30, .25)], 'snail')
for q, n in ((1, '.L'), (-1, '.R')):
    m.bone('stalk' + n, N_(q * .03, -.325, .285), N_(q * .062, -.355, .42), neck[-1])
p = [N_(0, .36, .012), N_(0, .24, .030), N_(0, .06, .050), N_(0, -.12, .055), N_(0, -.245, .095), N_(0, -.290, .190), N_(0, -.325, .262)]
g = tube(p, [(0, 0), (.060, .024), (.098, .048), (.092, .052), (.066, .058), (.054, .054), (.060, .056)], 24, 6, up=(0, 0, 1))
g.grad('#f0a878', '#ffe3bd', 'z', SNAIL[2], .30)
g.tint(CORAL1, lambda v, n: .6 * smoothstep(v[:, 2], .045, .0))
m.add(g.use('skin'), bones=['snail'] + neck, power=5)
for q, n in ((1, '.L'), (-1, '.R')):
    p = [N_(q * .026, -.325, .270), N_(q * .046, -.340, .345), N_(q * .066, -.360, .415)]
    m.add(tube(p, [.022, .016, .017], 12, 5).grad('#ffd9ae', CORAL1, 'z').use('skin'), 'stalk' + n)
    c = N_(q * .068, -.362, .436)
    m.add(ball(.040, 20, 12).move(*c).paint(CREAM1).use('skin'), 'stalk' + n)
    m.add(ball((.024, .012, .027), 16, 8).move(c[0] + q * .004, c[1] - .034, c[2] + .004).paint(INK).use('glow:#2c1a26'), 'stalk' + n)
    m.add(ball((.0085, .005, .0095), 10, 6).move(c[0] + .010, c[1] - .046, c[2] + .014).paint('#ffffff').use('glow:#ffffff'), 'stalk' + n)
    p = [N_(q * .030, -.360, .235), N_(q * .050, -.405, .215), N_(q * .060, -.430, .225)]
    m.add(tube(p, [.012, .010, .013], 10, 4).paint(CORAL1).use('skin'), neck[-1])
    m.add(ball((.018, .010, .013), 12, 6).move(*N_(q * .044, -.358, .262)).paint(CORAL1).use('skin'), neck[-1])
s = np.linspace(-1, 1, 9)
m.add(tube([N_(.028 * k, -.378 + .008 * k * k, .240 + .010 * k * k) for k in s], [.0045 + .003 * (1 - abs(k)) for k in s], 8, 1).paint(INK).use('glow:#2c1a26'), neck[-1])
# Shell: one spiral tube of glowing glass between bronze ribs.
SC, TURN = N_(0, .085, .245), 2.35
shell_ = len(m.parts)
t = np.linspace(0, 1, 74)
phi = math.radians(-62) - 2 * pi * TURN * (1 - t)
Rr = KS * (.006 + .128 * t ** 1.35)
tr = KS * (.018 + .070 * t ** 1.5)
wx = KS * (.030 + .066 * t)
path = np.stack([SC[0] + KS * .085 * (1 - t) ** 1.2, SC[1] - Rr * cos(phi), SC[2] + Rr * sin(phi)], 1)
g = tube(path, np.stack([wx, tr], 1), 18, 1, up=(0, 0, 1))
d = np.linalg.norm(g.v - SC, axis=1) / (KS * .22)
g.col[:, :3] = mix('#ffae48', '#d8360f', smoothstep(d, .1, .95))
m.add(g.use(GLOW), 'shell')
for i in range(24, 74, 6):
    j = min(max(i, 1), 72)
    m.add(tube(path[j - 1:j + 2], np.stack([wx, tr], 1)[j - 1:j + 2] + .008, 18, 1, up=(0, 0, 1), cap='flat', sharp=40).grad(GOLD0, GOLD1, 'z').use('metal'), 'shell')
j = 73
m.add(tube([path[70], path[73] + (path[73] - path[70]) * .3], [(wx[70] + .014, tr[70] + .014), (wx[73] + .018, tr[73] + .018)], 24, 1, up=(0, 0, 1), cap='flat').paint(GOLD1).use('metal'), 'shell')
for q in (1,):       # a boss in the eye of the spiral
    m.add(ball((.026, .030, .030), 18, 10).move(SC[0] + KS * .110, SC[1], SC[2]).paint(GOLD1).use('metal'), 'shell')
lean = np.array(Euler((0, math.radians(-40), 0)).to_matrix())
for g in m.parts[shell_:]:
    if g.w[1] == ['shell']:
        g.v = (g.v - SC) @ lean.T + SC + A(-.02, 0, .012)
ax = lean @ A(1, 0, 0)       # a carrying ring on the eye of the spiral: the shell is a lantern
tp = SC + A(-.02, 0, .012) + ax * KS * .128
m.add(lathe([(.034, -.016), (.030, .002), (.016, .012), (0, .014)], 18, 2).aim(tp, ax).paint(GOLD1).use('metal'), 'shell')
m.add(ring(.034, .0085, 22, 8).rot(90, 0, 0).move(0, 0, .044).aim(tp, ax).paint(GOLD1).use('metal'), 'shell')

# ---------------------------------------------------------------- the great cap that shelters him (hidden until he defends)

m.bone('shelter', BIG, BIG + A(0, 0, .3), 'root')
m.bone('fx_big', BIG, BIG + A(0, 0, .4), 'shelter')
RB = np.array(Euler((math.radians(36), 0, 0)).to_matrix())
KB = 1.95
bput = lambda p: BIG + A(0, -.02, .86) + (np.asarray(p, float) * KB * [1, 1, .92]) @ RB.T


def bdome(a, t):
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    r, z = np.interp(t * DL, _dl, _dome[:, 0]), np.interp(t * DL, _dl, _dome[:, 1])
    return np.stack([r * sin(a), -r * cos(a), z + .010 * cos(4 * a) * t ** 3], -1)


big_w = lambda g: g.rigid('fx_big')
mushroom_cap(bdome, bput, big_w, DL, gills=30, seg=96, rim=.02,
             spots=[(0, 0, .085)] + [(2 * pi * (i + .5) / 7, .42, .060 if i % 2 else .048) for i in range(7)] + [(2 * pi * i / 14, .74, .040 if i % 2 else .050) for i in range(14)])
g = tube([BIG + A(0, 0, -.02), BIG + A(0, .02, .10), BIG + A(0, .02, .45), BIG + A(0, -.03, .85), BIG + A(0, -.06, 1.0)], [.26, .20, .15, .15, .19], 32, 6)
m.add(big_w(cloth(g.grad(CREAM0, CREAM1, 'z', 0, .8))))
m.add(big_w(cloth(rings([np.stack([BIG[0] + r * (1 + .05 * cos(12 * ang)) * sin(ang), BIG[1] - .005 - r * (1 + .05 * cos(12 * ang)) * cos(ang), np.full(64, z_)], 1)
                         for r, z_ in ((.14, .66), (.21, .62), (.285, .545), (.275, .535), (.17, .59))]).grad(CREAM0, CREAM1, 'z'))))

# ---------------------------------------------------------------- stance

STANCE = {
    'hips': (0, 0, 0), 'chest': (0, 0, 0), 'head': (-8, 0, 6),
    'arm1.L': (0, 30, -30), 'arm2.L': (0, -34, -22), 'hand.L': (0, -14, 0),
    'arm1.R': (0, -26, 34), 'arm2.R': (0, 8, 30),
    'staff': dict(rot=(4, -7, 0), loc=tuple(STAFF_AT - STAFF)), 'snail': dict(rot=(0, 0, 10), loc=tuple(SNAIL_AT - SNAIL)),
    'shelter': dict(loc=tuple(BIG_AT - BIG)), 'foot.L': (0, 0, 16), 'foot.R': (0, 0, -16),
}
m.stance(STANCE)
m.ik('hand.R', ('arm1.R', 'arm2.R', 'hand.R'), follow='staff', at=tuple(S(.088, .02, .60)))
rot_of = lambda b: STANCE[b]['rot'] if isinstance(STANCE.get(b), dict) else STANCE.get(b, (0, 0, 0))
quat = lambda r: Euler([math.radians(v) for v in r], 'XYZ').to_quaternion()


def to(bone, rot):
    """The extra rotation that brings a bone to an absolute one, whatever the stance."""
    e = (quat(rot) @ quat(rot_of(bone)).inverted()).to_euler('XYZ')
    return tuple(math.degrees(v) for v in e)


def left(up, fwd, eup, efwd):
    """Left arm: raise and forward, for upper arm and forearm, in degrees from straight out."""
    return {'arm1.L': to('arm1.L', (0, -up, -fwd)), 'arm2.L': to('arm2.L', (0, -eup, -efwd))}


def staff(pos=(0, 0, 0), rot=(0, 0, 0)):
    """Staff: offset from its place in the stance and extra tilt."""
    return {'staff': dict(loc=tuple(pos), rot=tuple(rot))}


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


def drag(L, keys, loop=False, breeze=1.0):
    """Add what trails behind the body: cap, moustache, sleeves, hem, eyestalks."""
    rad_ = math.pi / 180
    hl, hr, cr, dr = (track(keys, L, *q) for q in (('hips', 'loc'), ('hips', 'rot'), ('chest', 'rot'), ('head', 'rot')))
    lean = hr + cr
    head = hl + np.stack([lean[:, 1] * rad_ * .4, -lean[:, 0] * rad_ * .4, 0 * lean[:, 0]], 1)
    tip = head + np.stack([dr[:, 1], -dr[:, 0], 0 * dr[:, 0]], 1) * rad_ * .3
    vel = lambda p: np.vstack([[0, 0, 0], np.diff(p, axis=0)])
    vt, vh = spring(vel(tip), loop=loop), spring(vel(hl), .5, .35, loop)
    vs = spring(vel(track(keys, L, 'snail', 'loc')) + vel(track(keys, L, neck[0], 'rot')) * [0, -.002, 0], .5, .25, loop)
    env = np.ones(L + 1) if loop else smoothstep(np.arange(L + 1), L, L - 10)
    cl = lambda v, c: float(np.clip(v, -c, c))
    for f in range(0, L + 1, 2):
        d = keys.setdefault(f, {})
        e, ph = float(env[f]), 2 * pi * f / L
        fl = breeze * (1 if loop else math.sin(pi * f / L))
        tx, ty, tz = vt[f] * e
        lift = cl(-tz * 300, 20)
        d['capF'] = (-lift * .5 + fl * 1.5 * math.sin(ph), 0, 0)
        d['capB'] = (cl(lift - ty * 120, 22) - fl * 2 * math.sin(ph + .4), 0, 0)
        d['cap.L'] = (0, -lift * .8 - fl * 1.8 * math.sin(ph + .8), 0)
        d['cap.R'] = (0, lift * .8 + fl * 1.8 * math.sin(ph + 1.1), 0)
        d['sprout'] = (cl(ty * 300, 18) + fl * 3 * math.sin(ph), cl(-tx * 300, 18) + fl * 3 * math.sin(ph + 1), 0)
        for n, s in (('.L', 1), ('.R', -1)):
            for i, b in enumerate(MU[n]):
                wx, wy, wz = vt[max(f - 2 * i, 0)] * e
                k = (.3, .8, 1, 1)[i]
                d[b] = (cl(-wy * 260 - wz * 60, 16) * k + fl * 2.0 * k * math.sin(ph - .8 * i), cl(wx * 260 - s * wz * 160, 18) * k + s * fl * 2.6 * k * math.sin(ph + .5 - .8 * i), 0)
            d['sleeve' + n] = (cl(-ty * 260, 20) + fl * 2.5 * math.sin(ph + s), cl(tx * 260, 20) + fl * 2.5 * math.sin(ph + .5), 0)
            sx, sy, sz = vs[f] * e
            d['stalk' + n] = (cl(sy * 500 - sz * 300, 30) + fl * 6 * math.sin(2 * ph + .8 * s), cl(-sx * 500, 30) + s * (4 + fl * 5 * math.sin(ph + s)) * (1 if loop else fl), 0)
        d['skirt'] = dict(loc=(hl[f][0], hl[f][1], max(float(hl[f][2]), 0) * .8), rot=(0, 0, hr[f][2] * .8))
        sx, sy, sz = vh[f] * e
        for i in range(NH):
            a = 2 * pi * i / NH
            out = cl(-sz * 260 - min(float(hl[f][2]), 0) * 60, 16) + fl * 1.5 * math.sin(ph - 2 * a)
            d[f'hem{i}'] = tuple(A(-cos(a), -sin(a), 0) * out + A(cl(-sy * 220, 14), cl(sx * 220, 14), 0))
    return keys


# ---------------------------------------------------------------- effects

FX0, FX1, FX2, FX3 = '#ff4f24', '#ff8a4c', '#ffc988', '#fff3d6'
FT0, FT1 = '#7a45c8', '#c9a6ff'
fxg = lambda g, c, al=1.0: g.paint(c, alpha=al).use('fx')
torus = lambda R, r, at, n=56: ring(R, r, n, 6).move(*at)

# Fairy ring: twelve small mushrooms of light and two rings on the grass.
FR = 1.18
fairy = []
for i in range(12):
    a = 2 * pi * (i + .5) / 12
    at = A(FR * sin(a), -FR * cos(a), .0)
    b = m.bone(f'fx_fairy{i}', at, at + A(0, 0, .1), 'root')
    fairy.append((b, a))
    k = 1.25 if i % 2 else .9
    m.add(fxg(tube([at, at + A(0, 0, .09 * k), at + A(0, 0, .17 * k)], [.032 * k, .022 * k, .024 * k], 10, 2), FX3), b)
    c = lathe([(0, .085), (.045, .078), (.090, .042), (.108, -.004), (.095, -.018), (.02, .0)], 18, 2).scale(k).move(*(at + A(0, 0, .165 * k)))
    c.col[:, :3] = mix(FX0, FX1, smoothstep(c.v[:, 2], .15 * k, .25 * k))
    m.add(c.use('fx'), b)
    m.add(fxg(ball((.030 * k, .030 * k, .012 * k), 10, 5).move(*(at + A(0, 0, .250 * k))), FX3), b)
m.bone('fx_grass', (0, 0, .02), (0, 0, .2), 'root')
m.add(fxg(ring(FR, 0, 80, section=[(-.020, -.004), (.020, -.004), (.020, .004), (-.020, .004)]).move(0, 0, .02), FX2, .95), 'fx_grass')
m.add(fxg(ring(FR * .82, 0, 72, section=[(-.009, -.004), (.009, -.004), (.009, .004), (-.009, .004)]).move(0, 0, .02), FT1, .9), 'fx_grass')
for i in range(12):
    a = 2 * pi * i / 12
    g = flat(leaf_shape(.10, .20), .006, .003, 1).rot(-90, 0, 0)
    g.v[:, 2] = np.abs(g.v[:, 2]) + .012
    m.add(fxg(g.rot(0, 0, math.degrees(a)).move(FR * .80 * sin(a) * -1, FR * .80 * cos(a), .008), FT0 if i % 2 else FT1, .9), 'fx_grass')

# Three spores: a glowing seed under a little parasol of pearls.
TIP = A(-.50, -.24, 1.28)
T_END = [A(-1.15, -7.05, .95), A(0, -7.4, 1.35), A(1.15, -7.05, .95)]
spore = []
for i in range(3):
    b = m.bone(f'fx_spore{i}', TIP, TIP + A(0, 0, .2), 'root')
    spore.append(b)
    m.add(fxg(ball(.155, 18, 9).move(*TIP), FX3), b)
    m.add(fxg(ball(.215, 22, 11).move(*TIP), FX2, .65), b)
    m.add(fxg(ball(.270, 24, 12).move(*TIP), FX1, .42), b)
    for k in range(9):
        a = 2 * pi * k / 9
        d = A(cos(a), sin(a), 0)
        p = [TIP + A(0, 0, .16), TIP + d * .17 + A(0, 0, .33), TIP + d * .33 + A(0, 0, .40)]
        m.add(fxg(tube(p, [.016, .013, .013], 6, 3, cap='flat'), FX3), b)
        m.add(fxg(ball(.040, 8, 5).move(*p[2]), FX0), b)
    for j in range(3):
        r = (.075, .055, .040)[j]
        e = m.bone(f'fx_dust{i}{j}', TIP, TIP + A(0, 0, .1), 'root')
        m.add(fxg(ball(r, 12, 7).move(*TIP), FX2 if j % 2 else FX1), e)

# Bursts: soft rings, a crown of round puffs, and one mushroom of light in the middle.
for i, at in enumerate(T_END):
    k = 1.25 if i == 1 else .85
    g0 = A(at[0], at[1], .12)
    b = m.bone(f'fx_puffs{i}', at, at + A(0, 0, .3), 'root')
    for lv, (n_, e, R, r) in enumerate(((10, .0, .62, .24), (7, .75, .55, .21), (1, pi / 2, .52, .25))):
        for j in range(n_):
            a = 2 * pi * (j + .5 * (lv % 2)) / n_
            d = A(cos(e) * cos(a), cos(e) * sin(a), sin(e))
            g = ball(r * k, 11, 6)
            g.col[:, :3] = mix((FX0, FX0, FX1)[lv], (FX1, FX2, FX3)[lv], smoothstep(g.v[:, 2], -r * k * .9, r * k * .7))
            m.add(g.move(*(at + d * R * k)).use('fx'), b)
    b = m.bone(f'fx_ringa{i}', at, at + A(0, 0, .3), 'root')
    m.add(fxg(torus(1.02 * k, .052 * k, at, 52), FX3, .95), b)
    b = m.bone(f'fx_ringb{i}', g0, g0 + A(0, 0, .3), 'root')
    m.add(fxg(torus(1.30 * k, .034 * k, g0, 52), FT1, .95), b)
    m.add(fxg(torus(1.12 * k, .018 * k, g0, 52), FT0, .9), b)
G0 = A(0, -7.4, .0)
m.bone('fx_bloom', G0, G0 + A(0, 0, .5), 'root')
m.add(fxg(tube([G0, G0 + A(0, 0, .5), G0 + A(0, 0, 1.25)], [.34, .20, .24], 20, 5), FX3), 'fx_bloom')
c = lathe([(0, .62), (.36, .56), (.74, .32), (.95, -.02), (.86, -.14), (.5, .0), (.1, .06)], 44, 4).move(*(G0 + A(0, 0, 1.22)))
c.col[:, :3] = mix(FX0, FX1, smoothstep(c.v[:, 2], 1.2, 1.8))
c.tint(FX2, smoothstep(c.v[:, 2], 1.24, 1.12))
m.add(c.use('fx'), 'fx_bloom')
for a, e, r in [(0, 90, .17)] + [(72 * i, 42, .12) for i in range(5)] + [(72 * i + 36, 14, .085) for i in range(5)]:
    a, e = math.radians(a), math.radians(e)
    d = A(cos(e) * cos(a), cos(e) * sin(a), sin(e))
    m.add(fxg(ball((r, r, .035), 16, 6).aim(A(0, 0, 0), unit(d * [1, 1, 1.3])).move(*(G0 + A(0, 0, 1.22) + d * [.93, .93, .63])), FX3), 'fx_bloom')
m.bone('fx_flash', PF, PF + A(0, 0, .2), 'puff')
m.add(fxg(ring(.23, .018, 40, 6).move(*PF), FX3, .95), 'fx_flash')
m.add(fxg(ring(.32, .010, 40, 6).move(*PF), FX1, .9), 'fx_flash')
for i in range(8):
    a = 2 * pi * i / 8
    d = A(cos(a), sin(a), 0)
    m.add(fxg(tube([PF + d * .26, PF + d * .34, PF + d * .44], [.014, .020, 0], 6, 3), FX2), 'fx_flash')
m.bone('fx_guard', (0, -.80, .03), (0, -.80, .3), 'root')
m.add(fxg(torus(1.24, .026, (0, -.80, .03), 80), FT1, .95), 'fx_guard')
m.add(fxg(torus(1.10, .014, (0, -.80, .03), 80), FX2, .9), 'fx_guard')
motes = []
for i in range(8):
    a = 2 * pi * (i + .5) / 8
    at = A(1.02 * sin(a), -.80 - 1.02 * cos(a), .25)
    b = m.bone(f'fx_mote{i}', at, at + A(0, 0, .1), 'root')
    m.add(fxg(ball(.070, 12, 8).move(*at), FX2 if i % 2 else FT1), b)
    motes.append((b, at))

# ---------------------------------------------------------------- idle

blink = lambda k: {'eye.L': dict(scale=(1, k, 1)), 'eye.R': dict(scale=(1, k, 1))}
IDLE = 80
keys = {
    0: blink(1),
    20: {'hips': dict(loc=(.012, 0, -.010), rot=(0, 2, 0)), 'chest': (1, 1, 2), neck[0]: (3, 0, 6), neck[1]: (-4, 0, 6), 'puff': dict(scale=1.05)},
    40: {'hips': dict(loc=(0, 0, -.024)), 'chest': (3, 0, 0), 'head': (3, -3, 0), **left(-22, 34, 42, 26), 'hand.L': (0, -10, 0), neck[0]: (-4, 0, -4), neck[1]: (6, 0, -8),
         'puff': dict(scale=1.0), 'shell': dict(rot=(2, 0, 0)), **staff((0, 0, 0), (1, -1.5, 0))},
    50: blink(1), 53: blink(.06), 56: blink(1),
    60: {'hips': dict(loc=(-.012, 0, -.010), rot=(0, -2, 0)), 'chest': (1, -1, -2), neck[0]: (2, 0, -8), neck[1]: (0, 0, -4), 'puff': dict(scale=1.05)},
}
m.clip('idle', IDLE, drag(IDLE, keys, loop=True), loop=True)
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


# ---------------------------------------------------------------- attack: stamp, fairy ring, three drifting spores, soft bursts

ATT, STAMP, T0, HIT = 75, 14, 20, 48
glare = {'eye.L': dict(scale=(1.08, 1.1, 1)), 'eye.R': dict(scale=(1.08, 1.1, 1)), 'brow.L': dict(loc=(0, 0, .016), rot=(0, -8, 0)), 'brow.R': dict(loc=(0, 0, .016), rot=(0, 8, 0))}
keys = {
    0: blink(1),
    5: {'hips': dict(loc=(0, .02, -.05), rot=(4, 0, -4)), 'chest': (6, 0, -6), 'head': (4, 0, 2), **staff((.02, 0, .01), (-4, 0, 0)), **left(-40, 30, 30, 30), **blink(.7)},
    10: {'hips': dict(loc=(-.02, .04, .035), rot=(-7, -3, -8)), 'chest': (-10, -4, -10), 'head': (-6, 4, 10), **staff((.03, -.02, .24), (-10, 4, 0)), **left(36, 0, 24, 0), **glare,
         neck[0]: (-14, 0, 0), neck[1]: (-10, 0, 0)},
    STAMP: {'hips': dict(loc=(0, -.05, -.095), rot=(9, 2, 6)), 'chest': (13, 2, 8), 'head': (-12, 0, -4), **staff((.02, -.05, 0), (7, 0, 0)), **left(-6, 10, 8, 0),
            'snail': dict(loc=(0, 0, .10)), neck[0]: (10, 0, 0), neck[1]: (14, 0, 0), **blink(.35)},
    19: {'hips': dict(loc=(0, -.04, -.06), rot=(5, 1, 3)), 'chest': (6, 0, 4), 'head': (-10, 0, 0), **staff((.02, -.04, 0), (4, 0, 0)), **left(24, 4, 20, 0), 'snail': dict(loc=(0, 0, 0)), **glare},
    28: {'hips': dict(loc=(0, .02, -.01), rot=(-4, 0, -3)), 'chest': (-7, 0, -4), 'head': (-4, 0, 4), **staff((.02, -.02, 0), (-2, 0, 0)), **left(26, 2, 22, 0), 'hand.L': (0, -20, 0)},
    38: {'hips': dict(loc=(0, .00, -.03), rot=(0, 0, 0)), 'chest': (-2, 0, 0), 'head': (-6, 0, 0), **staff((.02, -.03, 0), (2, 0, 0)), **left(24, 30, 18, 4), 'hand.L': (0, -10, 0)},
    HIT - 3: {'hips': dict(loc=(0, -.07, -.07), rot=(9, 0, 6)), 'chest': (11, 0, 8), 'head': (-18, 0, -6), **staff((.02, -.10, 0), (12, 0, 0)), **left(10, 82, 4, 0), 'hand.L': (0, 14, 0), **glare},
    HIT + 7: {'hips': dict(loc=(0, -.06, -.06), rot=(8, 0, 5)), 'chest': (9, 0, 7), 'head': (-17, 0, -6), **staff((.02, -.09, 0), (11, 0, 0)), **left(12, 80, 6, 2), **glare},
    HIT + 16: {'hips': dict(loc=(0, 0, .0), rot=(-2, 0, 0)), 'chest': (-3, 0, 0), 'head': (2, 0, 3), **staff((0, 0, 0), (-1, 0, 0)), **left(-20, 36, 44, 26), 'snail': dict(loc=(0, 0, 0)), **blink(1)},
}
put_ = lambda f, b, **kw: keys.setdefault(int(f), {}).__setitem__(b, kw)


def drift(i, f):
    """Lazy flight: up from the staff, apart in wide bends, then down on the target."""
    t = float(np.clip((f - T0 - 2 * i) / (HIT + (0, 2, 4)[i] - 3 - T0 - 2 * i), 0, 1))
    u = t ** 1.35
    side = (-1, 0, 1)[i]
    c = TIP * (1 - u) + T_END[i] * u
    c = c + A(side * 1.05 * sin(pi * t) + .22 * sin(2 * pi * t * 1.5 + 2 * i) * sin(pi * t), 0, (1.25 if i == 1 else .95) * sin(pi * t ** .8) + .10 * sin(2 * pi * t * 2.5 + i) * sin(pi * t))
    return c, t


for i, b in enumerate(spore):
    s0, s1 = T0 + 2 * i, HIT + (0, 2, 4)[i] - 3
    for f in range(s0, s1 + 2):
        c, t = drift(i, f)
        s = float(np.interp(f, [s0, s0 + 3, s0 + 8, s1 - 1, s1 + 1], [HIDDEN, .35, 1, 1.15, HIDDEN]))
        put_(f, b, loc=tuple(c - TIP), rot=(-18 * math.sin(pi * t), 14 * math.sin(2 * pi * t * 1.5 + 2 * i), 150 * t), scale=s)
    for j in range(3):
        lag = 2.6 + 2.0 * j
        for f in range(s0 + 5, s1 + 7):
            c, _ = drift(i, f - lag)
            s = float(np.interp(f, [s0 + 5, s0 + 10, s1 + 2, s1 + 6], [HIDDEN, 1, 1, HIDDEN]))
            put_(f, f'fx_dust{i}{j}', loc=tuple(c - TIP - A(0, 0, .05 * j)), scale=s)
fx = [dict(bone='fx_grass', start=STAMP - 1, peak=STAMP + 6, hold=HIT - 4, end=HIT + 4),
      dict(bone='fx_flash', start=STAMP, peak=STAMP + 5, hold=STAMP + 6, end=STAMP + 11, scale=1.5)]
for k, (b, a) in enumerate(fairy):
    s = STAMP + 1 + (k if k < 6 else 11 - k)
    e = HIT - 4 + (k if k < 6 else 11 - k)
    fx.append(dict(bone=b, start=s, peak=s + 3, hold=e, end=e + 4, scale=1.15))
for i in range(3):
    t = HIT + (0, 2, 4)[i] - 2
    fx += [dict(bone=f'fx_puffs{i}', start=t - 1, peak=t + 4, hold=t + 6, end=t + 12, scale=1.12),
           dict(bone=f'fx_ringa{i}', start=t - 1, peak=t + 6, hold=t + 7, end=t + 12, scale=1.25),
           dict(bone=f'fx_ringb{i}', start=t, peak=t + 8, hold=t + 9, end=t + 14, scale=1.2)]
fx.append(dict(bone='fx_bloom', start=HIT + 1, peak=HIT + 8, hold=HIT + 12, end=HIT + 16))
m.clip('attack', ATT, drag(ATT, keys), fx=fx, hit=HIT)

# ---------------------------------------------------------------- defend: a great cap grows and shelters both

G0_, G1, DEF = 14, 42, 62
duck = {'hips': dict(loc=(0, .13, -.10), rot=(5, 0, 0)), 'chest': (10, 0, 4), 'head': (4, 0, 6), **staff((.05, .22, 0), (-13, 6, 0)), **left(18, 60, 40, 20)}
hide = {'snail': dict(loc=(-.10, .22, 0)), neck[0]: dict(rot=(4, 0, 0), scale=.55), neck[1]: dict(rot=(20, 0, 0), scale=.8), 'shell': dict(loc=(0, 0, -.035))}
keys = {
    0: {neck[0]: dict(scale=1), neck[1]: dict(scale=1), **blink(1)},
    5: {'hips': dict(loc=(0, .02, .015), rot=(-4, 0, 0)), 'chest': (-6, 0, 0), 'head': (-3, 0, 4), **staff((0, 0, .13), (-5, 0, 0)), **left(20, 20, 30, 10), **glare, neck[0]: dict(scale=1), neck[1]: dict(scale=1)},
    9: {'hips': dict(loc=(0, .06, -.08), rot=(6, 0, 0)), 'chest': (10, 0, 2), 'head': (0, 0, 2), **staff((.03, .02, 0), (4, 3, 0)), **left(20, 50, 34, 14)},
    G0_: {**duck, **hide, **blink(.2)},
    22: {**duck, 'hips': dict(loc=(0, .19, -.125), rot=(3, 0, 0)), 'chest': (13, 0, 4), **hide, **blink(.15)},
    30: {**duck, **hide, **blink(.35)},
    G1 - 2: {**duck, 'head': (-4, 0, -14), **hide, **glare},
    G1 + 6: {'hips': dict(loc=(0, .03, -.02), rot=(-2, 0, 0)), 'chest': (0, 0, 0), 'head': (-2, 0, 0), **staff((0, 0, 0), (1, 0, 0)), **left(-10, 34, 44, 24), 'snail': dict(loc=(0, 0, 0)),
             neck[0]: dict(rot=(-6, 0, 0), scale=1.05), neck[1]: dict(rot=(-8, 0, 0), scale=1), 'shell': dict(loc=(0, 0, 0)), **blink(1)},
}
for f, r, s in ((7, 0, HIDDEN), (10, 0, (.75, .55, .75)), (13, 0, (.92, 1.16, .92)), (16, 0, (1.05, .94, 1.05)), (19, 0, (1, 1, 1)), (22, 6, (1.05, .92, 1.05)), (25, -1.5, (.99, 1.03, .99)),
                (29, 0, (1, 1, 1)), (G1, 0, (1, 1, 1)), (G1 + 4, 0, (.9, 1.08, .9)), (G1 + 9, 0, HIDDEN)):
    keys.setdefault(f, {})['fx_big'] = dict(rot=(-r, 0, 0), scale=s)
for i, (b, at) in enumerate(motes):
    for f, h, s in ((12 + i % 4, 0, HIDDEN), (18 + i % 4, .25, 1), (30, .75, 1), (G1, 1.2, .8), (G1 + 5, 1.4, HIDDEN)):
        a = 2 * pi * (i + .5) / 8 + h * .6
        c = A(1.02 * sin(a), -.80 - 1.02 * cos(a), .25 + h)
        keys.setdefault(f, {})[b] = dict(loc=tuple(c - at), scale=s)
m.clip('defend', DEF, drag(DEF, keys), fx=[dict(bone='fx_guard', start=8, peak=16, hold=G1, end=G1 + 7)], guard=(G0_, G1))

# ---------------------------------------------------------------- summon: an old mushroom stands up, and the ring answers his staff

SUM, BLOW = 58, 34
low = {'hips': dict(loc=(0, .02, -.15), rot=(7, 0, 0)), 'chest': (15, 0, 0), 'head': (24, 0, 0), **staff((.05, .10, 0), (-6, 4, 0)), **left(-50, 50, 20, 40)}
shut = {'snail': dict(loc=(-.06, .14, 0)), neck[0]: dict(rot=(6, 0, 0), scale=.5), neck[1]: dict(rot=(24, 0, 0), scale=.75), 'shell': dict(loc=(0, 0, -.035))}
keys = {
    0: {**low, **shut, **blink(.06)},
    12: {**low, 'hips': dict(loc=(0, .02, -.165), rot=(8, 0, 0)), **shut, **blink(.06)},
    21: {'hips': dict(loc=(0, .02, -.06), rot=(2, 0, -4)), 'chest': (6, 0, -6), 'head': (12, 0, 0), **staff((.03, .02, .02), (-4, 2, 0)), **left(-10, 30, 24, 20), **shut, **blink(.5)},
    29: {'hips': dict(loc=(-.01, .04, .035), rot=(-7, -2, -8)), 'chest': (-10, -3, -10), 'head': (-10, 3, 8), **staff((.03, -.02, .24), (-9, 4, 0)), **left(34, 4, 24, 0), **glare,
         'snail': dict(loc=(-.02, .04, 0)), neck[0]: dict(rot=(0, 0, 0), scale=.85), neck[1]: dict(rot=(6, 0, 0), scale=.95), 'shell': dict(loc=(0, 0, -.01))},
    BLOW: {'hips': dict(loc=(0, -.05, -.095), rot=(9, 2, 6)), 'chest': (12, 2, 8), 'head': (-14, 0, -4), **staff((.02, -.05, 0), (6, 0, 0)), **left(18, 4, 16, 0), **glare,
           'snail': dict(loc=(0, 0, .06)), neck[0]: dict(rot=(-14, 0, 0), scale=1.05), neck[1]: dict(rot=(-10, 0, 0), scale=1), 'shell': dict(loc=(0, 0, 0))},
    43: {'hips': dict(loc=(0, -.02, -.02), rot=(-2, 0, 2)), 'chest': (-4, 0, 3), 'head': (-10, 0, 0), **staff((.01, -.02, 0), (1, 0, 0)), **left(26, 8, 22, 4), **glare,
         'snail': dict(loc=(0, 0, 0)), neck[0]: dict(rot=(-4, 0, 0), scale=1), neck[1]: dict(rot=(-4, 0, 0), scale=1)},
    SUM: {neck[0]: dict(scale=1), neck[1]: dict(scale=1), **blink(1)},
}
fx = [dict(bone='fx_grass', start=BLOW - 1, peak=BLOW + 6, hold=48, end=54), dict(bone='fx_flash', start=BLOW, peak=BLOW + 5, hold=BLOW + 6, end=BLOW + 11, scale=1.5)]
for k, (b, a) in enumerate(fairy):
    j = k if k < 6 else 11 - k
    fx.append(dict(bone=b, start=BLOW + 1 + j, peak=BLOW + 4 + j, hold=46 + j // 2, end=51 + j // 2, scale=1.15))
keys = drag(SUM, keys)
for f, d in keys.items():                # the moustache folds on the ground while he is down
    k = 1 - float(smoothstep(f, 12, 22))
    for n in ('.L', '.R'):
        for b, x in zip(MU[n], (-14, -22, -30, -20)):
            if b in d:
                d[b] = (d[b][0] + x * k, d[b][1], d[b][2])
m.clip('summon', SUM, land(SUM, keys, FIRST), fx=fx)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=26, yaw=20, pitch=16, zoom=.97, shift=(0, .0)), ao_tint='#23303a', ao=0 if '--draft' in sys.argv else .55)

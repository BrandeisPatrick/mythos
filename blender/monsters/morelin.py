"""Morelin, Spore Conjurer: a stout old hedge mage under a mushroom cap, his face a carved mask of bark and bronze with a braided
beard, with a puffball staff and a lantern snail. Built from few large curved shells: two robe tiers, one mantle, one mask, one cap.

On top of the kit this script adds:
  tier()   one closed cloth shell with a hem cut like broad leaves
  onto()   lays spots and lines on curved surfaces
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
MOSS1, MOSS2 = '#4c8a2c', '#9ccb4a'
ROBE0, ROBE1 = '#35206e', '#7d55c8'
CORAL0, CORAL1, CORAL2 = '#e8431f', '#ff7a45', '#ffc08a'
BARK0, BARK1 = '#4a2a1c', '#8f5a34'
GOLD0, GOLD1 = '#a8691f', '#f7c766'
BRONZE0, BRONZE1 = '#8a5422', '#eab35c'
GLOVE0, GLOVE1 = '#4a3068', '#7a58a4'
HIDE0, HIDE1 = '#5d4a86', '#a994cf'
INK = '#3a2440'
GLOW = 'glow:#ff7a45'


class Morelin(Monster):
    def add(s, geo, *a, **kw):
        if geo.mat.startswith('glow'):       # the arena gives glowing parts twice their light: keep the colour below white
            geo = geo.copy()
            geo.col[:, :3] *= .72
        if geo.surf is None:
            geo.surface('smooth')
        if geo.mat.split(':')[0] in ('metal', 'skin', 'glow') and geo.sharp == 60:
            geo.sharp = 180                  # swept tubes and turned parts are round already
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


def leaf_shape(w, h, n=9):
    """A round-shouldered leaf hanging from z = 0 to -h, with a blunt tip."""
    t = np.linspace(0, 1, n) ** .9
    half = w / 2 * np.interp(t, [0, .10, .35, .55, .80, .94, 1], [.60, .84, 1.0, .95, .62, .30, .10])
    r = np.stack([half, -t * h], 1)
    return np.vstack([r, (r * [-1, 1])[::-1]])


def spiral(R, turns, r, n=30):
    """A flat spiral line in the XZ plane."""
    t = np.linspace(.06, 1, n)
    a = 2 * pi * turns * t
    return tube(np.stack([R * t * cos(a), 0 * t, R * t * sin(a)], 1), [r * (.55 + .45 * k) for k in t], 10, 1, up=(0, 1, 0), sharp=180)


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


ang = np.linspace(0, 2 * pi, 48, endpoint=False)
zs = np.linspace(.73, .035, 8)
rows = [robe(ang, z) for z in zs] + [robe(ang, .028, -.01)] + [robe(ang, z, -.02) for z in (.06, .20)]
m.add(robe_w(cloth(rings(rows, sharp=180).grad('#4a3288', '#6d4ab8', 'z', .0, .6))))


def tier(z0, z1, n, amp, off, flare, cols, surf=robe, wt=robe_w, turn=0.0, puff=.014, seg=12, trim=None):
    """One closed shell of cloth whose hem is cut into n broad round-tipped leaves. Each leaf swells a little and carries one shallow
    engraved rib; between leaves the cloth sinks in a soft pleat. trim: a fine rolled border along the hem."""
    a = np.linspace(0, 2 * pi, n * seg, endpoint=False)
    c = .5 + .5 * cos(n * (a - turn))
    drop = amp * c                                                         # round leaves, round notches
    d = ((n * (a - turn) + pi) % (2 * pi) - pi) / pi                       # -1..1 across a leaf, 0 on the rib

    def at(t, o=0.0):
        z = z0 + (z1 - drop - z0) * t
        k = np.clip(t, 0, 1)
        rib = np.exp(-(d / .11) ** 2) * smoothstep(k, .15, .45) * (1 - smoothstep(k, .80, .97))
        return surf(a, z, off + o + flare * k ** 2 + puff * k ** 1.3 * (2 * c ** .8 - 1) - .0055 * rib), rib
    T = np.concatenate([[0, .02], np.linspace(.12, .97, 8), [1.0]])
    rows, col = [], []
    for t, o in [(0, -.012)] + [(t, 0) for t in T] + [(1.012, -.006), (1.0, -.014), (.93, -.018), (.7, -.018), (.45, -.016)]:
        q, rib = at(t, o)
        rows.append(q)
        k = np.clip(t, 0, 1)
        base = mix(cols[0], cols[1], np.full(len(a), smoothstep(k, .05, 1.0)))
        base = base * (1 - (.30 * (1 - c) ** 2 * smoothstep(k, .2, .9))[:, None]) + rgb(cols[0]) * (.30 * (1 - c) ** 2 * smoothstep(k, .2, .9))[:, None]
        w = .55 * rib + .45 * smoothstep(k, .86, .97)                      # a lighter second tone: the rib and the rim
        col.append(base * (1 - w[:, None]) + rgb(cols[2]) * w[:, None])
    g = rings(rows, sharp=180)
    g.col[:, :3] = np.vstack(col)
    m.add(wt(cloth(g)))
    if trim:
        e, _ = at(1.0, -.004)
        nx = np.roll(e, -1, 0) - np.roll(e, 1, 0)
        o1 = e * [1, 1, 0]
        o1 = o1 / np.linalg.norm(o1, axis=1, keepdims=True)
        o2 = np.cross(nx, o1)
        o2 /= np.linalg.norm(o2, axis=1, keepdims=True)
        q = [e + trim * (cos(x) * o1 + sin(x) * o2) for x in np.linspace(0, 2 * pi, 6, endpoint=False)]
        m.add(wt(rings(q + [q[0]], sharp=180).paint(BRONZE1).use('metal')))


tier(.36, .150, 9, .095, .010, .030, ('#4b2c96', '#7549c4', '#b794ee'))
tier(.56, .300, 8, .095, .026, .036, ('#5a37a8', '#8558d2', '#c6a8f4'), turn=pi / 8)

# Mantle: one leaf-cut shell over the shoulders.


def mantle(a, z, off=0.0):
    p = robe(a, z, off)
    k = smoothstep(z, .72, .52)
    return p * np.stack([1 + .22 * k, 1 + .16 * k, np.ones_like(k)], -1)


def mantle_w(g):
    x, z = g.v[:, 0], g.v[:, 2]
    s = smoothstep(np.abs(x), .10, .27) * smoothstep(z, .30, .50) * .45
    g.w = ('map', {'chest': 1 - s, 'arm1.L': s * (x > 0), 'arm1.R': s * (x < 0)}, 0)
    return g


tier(.725, .535, 7, .120, .024, .030, ('#6a43bc', '#9a70e2', '#d6c0fa'), mantle, mantle_w, turn=pi / 7, puff=.012, trim=.0085, seg=14)
# A moss-green collar, the one leaf-coloured note.
tier(.742, .672, 7, .040, .040, .022, ('#4c8a34', '#86b94a', '#c8e58a'), mantle, mantle_w, puff=.006, seg=12)
m.add(rings([np.stack([r * sin(ang[::2]), -r * cos(ang[::2]), np.full(24, z)], 1) for r, z in
             ((.115, .712), (.146, .718), (.156, .734), (.146, .750), (.11, .754))], sharp=180).paint(BRONZE1).use('metal'), 'chest')

# ---------------------------------------------------------------- head: a carved mask of bark and bronze, narrow burning eyes, a braided beard

HC, HR = A(0, 0, .845), A(.205, .195, .185)


def globe(x, z, lift=0.0):
    az, el = np.asarray(x, float) / .2, np.asarray(z, float) / .19
    n = np.stack([sin(az) * cos(el), -cos(az) * cos(el), sin(el)], -1)
    return HC + n * (HR + np.asarray(lift, float)[..., None])


gs = lambda x, w: np.exp(-(x / w) ** 2)


def relief(x, z):
    """The carving: heavy brow, deep eye channels, a long blade of a nose, cheekbones and a mouthless upper lip."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    q = np.abs(x)
    line = .030 + .30 * (q - .07)                                   # the slant of the eyes
    h = .022 + .022 * gs(z - line - .036, .017) * smoothstep(q, .175, .13)
    h = h - .022 * gs(z - line, .020) * smoothstep(q, .012, .035) * smoothstep(q, .150, .115)
    nose = np.interp(z, [-.085, -.060, -.038, .0, .045, .085], [0, .034, .062, .044, .022, 0])
    h = h + nose * gs(x, .021 + .012 * smoothstep(z, .02, -.05)) + .010 * gs(x, .05) * gs(z + .055, .035)
    h = h + .020 * gs(q - .100, .038) * gs(z + .032, .026)
    # three shallow grooves that run with the cheek: the grain of the wood
    for c in (.0, .022, .044):
        h = h - .0060 * gs(z + .070 + c - .40 * (q - .12), .0062) * smoothstep(q, .110, .135) * smoothstep(q, .225, .195)
    return h


sculpt = lambda lift=0.0, dx=0.0, dz=0.0: (lambda x, z: globe(x + dx, z + dz, relief(x + dx, z + dz) + lift))
g = ball(tuple(HR), 22, 12, sharp=180).grad('#4d3480', '#6b4aa8', 'z')          # the cowl behind the mask
m.add(cloth(g.move(*HC)), 'head')
m.add(cloth(ball((.196, .190, .150), 20, 8, sharp=180).move(0, .010, .925).grad('#5a3c96', '#6b4aa8', 'z')), 'head')
nu, nv = 48, 36
U, V = np.linspace(-1, 1, nu), np.linspace(0, 1, nv)
_hf = spline(np.array([(0, .40), (.10, .66), (.30, .92), (.60, 1.0), (.85, .97), (1, .86)]), 8)
half = lambda v: .272 * np.interp(v, _hf[:, 0], _hf[:, 1])
X = np.array([U * half(v) for v in V])
Z = np.array([np.full(nu, -.150 + .270 * v) - .020 * (1 - v) * U ** 2 for v in V])
P_ = globe(X, Z, relief(X, Z) * (1 - np.abs(U) ** 10)[None])
g = Geo(P_.reshape(-1, 3), [(i * nu + j, i * nu + j + 1, i * nu + nu + j + 1, i * nu + nu + j) for i in range(nv - 1) for j in range(nu - 1)], sharp=180)
if g.normals()[:, 1].mean() > 0:
    g.f = [q[::-1] for q in g.f]
x, z = X.ravel(), Z.ravel()
hgt = relief(x, z)
g.col[:, :3] = mix('#6a4026', '#a9703f', smoothstep(z, -.14, .06))
g.tint('#d9a262', smoothstep(hgt, .036, .066) * .75)
g.tint('#4a2a1a', smoothstep(hgt, .019, .004) * .85)
gr = np.zeros_like(x)
for c in (.0, .022, .044):
    gr += gs(z + .070 + c - .40 * (np.abs(x) - .12), .0065) * smoothstep(np.abs(x), .110, .135) * smoothstep(np.abs(x), .225, .195)
g.tint('#4a2a1a', np.clip(gr, 0, 1) * .75)
g.tint('#c08048', .55 * gs(np.abs(x) - .105, .045) * gs(z + .025, .030))
m.add(g.use('skin'), 'head')
edge = np.vstack([P_[0], P_[1:, -1], P_[-1, -2::-1], P_[-2:0, 0]])
nr = unit(A(0, -1, 0))
o1 = (edge - HC) / np.linalg.norm(edge - HC, axis=1, keepdims=True)
o2 = np.cross(np.roll(edge, -1, 0) - np.roll(edge, 1, 0), o1)
o2 /= np.linalg.norm(o2, axis=1, keepdims=True) + 1e-9
q = [edge + .0095 * (cos(a) * o1 + sin(a) * o2) for a in np.linspace(0, 2 * pi, 6, endpoint=False)]
m.add(rings(q + [q[0]], sharp=180).paint(BRONZE1).use('metal'), 'head')          # the one border of the mask
for q, n in ((1, '.L'), (-1, '.R')):
    # a long narrow eye in its channel: an ember with a hot line in the middle
    e = np.array([(-.050, -.016), (-.022, -.013), (.014, -.006), (.046, .010), (.060, .026), (.034, .021), (.0, .015), (-.030, .002)]) * [q, 1]
    m.add(onto(flat(e, .004, .007, 3, 4), sculpt(.007, q * .080, .032)).paint('#ff6a1e').use('glow:#ff7a2a'), 'eye' + n)
    m.add(onto(flat(e * [.62, .42] + [q * .002, .003], .002, .004, 2, 4), sculpt(.0165, q * .080, .032)).paint('#ffd98a').use('glow:#ffc070'), 'eye' + n)
    # brow: one bronze shell that sweeps up past the edge of the mask like a horn, blunt at the end
    p = [sculpt(.006)(q * .018, .050), sculpt(.008)(q * .062, .066), sculpt(.010)(q * .118, .087), globe(q * .180, .112, .050), globe(q * .222, .150, .074)]
    m.add(tube(p, [(.010, .008), (.019, .012), (.021, .014), (.017, .013), (.009, .009)], 14, 5, sharp=180).grad(BRONZE0, BRONZE1, 'z', .88, .97).use('metal'), 'brow' + n)
    # an inlaid line that rises from the root of the nose and follows the brow over the forehead
    fx_, fz_ = np.linspace(.004, .150, 16), None
    fz_ = .070 + .034 * sin(pi * np.linspace(0, 1, 16) * .55)
    m.add(tube(sculpt(.0010)(q * fx_, fz_ + .006), [.0022 + .0022 * sin(pi * k) for k in np.linspace(0, 1, 16)], 7, 1, sharp=180).paint(BRONZE1).use('metal'), 'head')
    # a carved spiral on the cheekbone, laid in bronze
    t = np.linspace(.12, 1, 18)
    a = 2 * pi * 1.45 * t + (0 if q > 0 else 0)
    sx, sz = .024 * t * cos(a) * q, .024 * t * sin(a)
    m.add(tube(sculpt(.0015, q * .112, -.038)(sx, sz), [.0028 + .0022 * k for k in t], 7, 1, sharp=180).paint(BRONZE1).use('metal'), 'head')


def plait(P, R, turns, cols, bones, end=.62):
    """A carved plait: two strands of bark and one of bronze, wound round the path; each strand is one smooth round rope."""
    P = spline(np.asarray(P, float), 14)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    f = np.linspace(0, 1, int(turns * 13) + 1)
    C = np.stack([np.interp(f * L[-1], L, P[:, c]) for c in range(3)], 1)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    S = np.cross(T, A(0, -1, 0))
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    N = np.cross(S, T)
    rr = R * np.interp(f, [0, .08, .3, 1], [.80, 1, 1, end])
    for i, (c0, c1, mat) in enumerate(cols):
        a = 2 * pi * (turns * f + i / 3)
        Q = C + S * (rr * .62 * sin(a))[:, None] + N * (rr * .36 * sin(2 * a))[:, None]
        g = tube(Q, np.stack([rr * .56, rr * .47], 1), 9, 1, sharp=180)
        d = np.abs(g.p0[:, 1]) / (R * .5)
        g.col[:, :3] = mix(c1, c0, smoothstep(d, .1, 1.0))
        m.add(g.use(mat), bones=bones, power=5)
    return C[-1], T[-1], rr[-1]


def finial(c, d, r, bone):
    """The end of a plait: a bronze band, a bead of glowing amber, a blunt tip."""
    c, d = A(*c), unit(d)
    g = lathe([(r * .55, -r * 1.0), (r * 1.10, -r * .8), (r * 1.20, -r * .2), (r * 1.05, r * .4), (r * .75, r * .8), (r * .50, r * 1.6), (r * .30, r * 2.1), (0, r * 2.25)], 18, 2, sharp=180)
    m.add(g.grad(BRONZE1, BRONZE0, 'z').aim(c, d).use('metal'), bone)


WOOD, METAL = [('#5a3420', '#a06a3c', 'skin'), ('#6a4026', '#b67c48', 'skin')], ('#8a5422', '#f0be6a', 'metal')
MU = {}
for q, n in ((1, '.L'), (-1, '.R')):
    p = [(q * .024, -.232, .778), (q * .098, -.268, .772), (q * .180, -.285, .690), (q * .206, -.312, .565), (q * .186, -.345, .440), (q * .214, -.368, .330)]
    MU[n] = m.chain('mous' + n[1], [p[0], p[2], p[3], p[4], p[5]], 'head')
    c, d, e = plait(p, .042, 3.4, WOOD + [METAL], MU[n])
    finial(c, d, e, MU[n][-1])
p = [(0, -.232, .745), (0, -.300, .680), (0, -.345, .585), (0, -.378, .470), (0, -.392, .350)]
BEARD = m.chain('beard', [p[0], p[2], p[3], p[4]], 'head')
c, d, e = plait(p, .062, 2.8, WOOD + [METAL], BEARD, .60)
finial(c, d, e * 1.05, BEARD[-1])
# Where the plaits spring from the mask: one bronze clasp under the nose.
m.add(ball((.050, .034, .034), 24, 12, sharp=180).move(0, -.268, .762).grad(BRONZE0, BRONZE1, 'z').use('metal'), 'head')
m.add(ball((.024, .014, .019), 18, 10, sharp=180).move(0, -.294, .763).paint('#ff7a2a').use(GLOW), 'head')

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


def mushroom_cap(fn, put, wt, L, gills=16, seg=80, spots=(), rim=.0135, glow=True):
    """Dome, rolled rim, gills below, raised spots and a glowing line above the rim."""
    an = np.linspace(0, 2 * pi, seg, endpoint=False)
    ts = np.linspace(.015, 1, 12)
    g = rings([[put(fn(0, 0))]] + [put(fn(an, t)) for t in ts], sharp=180)
    t = np.concatenate([[0], np.repeat(ts, seg)])
    g.col[:, :3] = mix(CAP2, CAP1, smoothstep(t, .0, .65))
    g.tint(CAP0, smoothstep(t, .62, 1.0) * .9)
    axis = put(A(0, 0, 1)) - put(A(0, 0, 0))
    if ((g.v - put(A(0, 0, -.2))) * g.normals()).sum(1).mean() < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(wt(g.use('skin')))
    edge = fn(an, 1.0)
    under = []
    for k, dz, w in ((1.0, 0, 0), (.985, -.030, 0), (.94, -.034, 0), (.90, -.012, .3), (.74, .035, 1), (.52, .075, 1), (.34, .095, .6), (.03, .078, 0)):
        p = edge * [k, k, 1] + [0, 0, dz * L / .66]
        p[:, 2] += w * .015 * L / .66 * cos(gills * an)
        under.append(put(p))
    g = rings(under, sharp=180)
    k = np.repeat(np.arange(8), seg)
    rid = np.tile(cos(gills * an), 8)
    g.col[:, :3] = mix(CREAM0, CREAM1, smoothstep(k, 0, 3))
    g.tint('#b79ad6', smoothstep(k, 2, 7) * .8 * smoothstep(rid, .8, -.8))
    if (g.normals()[seg * 4:] @ axis).mean() > 0:
        g.f = [q[::-1] for q in g.f]
    m.add(wt(cloth(g)))
    if glow:
        q = [put(fn(an, .925 + .016 * cos(s)) + A(0, 0, 1) * 0 + (fn(an, .925) - fn(an, .925) * [.97, .97, 1]) * (.35 + .75 * sin(s))) for s in np.linspace(0, 2 * pi, 6, endpoint=False)]
        m.add(wt(rings(q + [q[0]], sharp=180).paint(CORAL1).use(GLOW)))
    for a, t, r in spots:
        o = circle(1, 20 if r > .05 * L / .66 else 16) * r
        g = onto(flat(o, .010 * L / .66, .022 * r / .08 * L / .66, 2), lambda x, z, f=plane(fn, a, t, L): put(f(x, z)))
        d = np.hypot(g.p0[:, 0], g.p0[:, 2]) / r
        g.col[:, :3] = mix(CREAM1, CREAM0, smoothstep(d, .5, 1))
        g.sharp = 180
        m.add(wt(g.use('cloth')))          # matt warts; the web model keeps cloth whole, so they stay round


SPOTS = [(0, 0, .092)] + [(2 * pi * (i + .5) / 5, .44, .064 if i % 2 else .052) for i in range(5)] + \
        [(2 * pi * i / 8, .765, .040 if i % 2 else .050) for i in range(8) if i not in (3, 4, 5)]
SPOTS = [q for q in SPOTS if not (q[1] == .44 and abs(q[0] - pi) < .5)]
mushroom_cap(dome, hat, cap_w, DL, spots=SPOTS)
# His sign, on the back of the cap where everyone behind him can see it: a glowing spiral in a gold ring.
sign = lambda g, lift=0.0: cap_w(onto(g, lambda x, z, f=plane(dome, pi, .60, DL): hat(f(x, z))))
m.add(sign(flat(circle(.118, 40), .010, .006, 3)).paint(CAP0).use('skin'))
g = ring(.118, .0140, 40, 8, sharp=180).rot(90, 0, 0)
m.add(sign(g.move(0, -.010, 0)).paint(GOLD1).use('metal'))
m.add(sign(spiral(.084, 2.0, .0125, 40).move(0, -.018, 0)).paint(CORAL1).use(GLOW))
for i in range(8):
    a = 2 * pi * (i + .5) / 8
    m.add(sign(flat(circle(.0135, 10), .008, .008, 1).move(.146 * cos(a), 0, .146 * sin(a))).paint(GOLD1).use('metal'))
# Where the cap sits on his head: one bronze band.
m.add(cap_w(rings([hat(np.stack([r * sin(ang), -r * cos(ang), np.full(48, z)], 1)) for r, z in
                   ((.170, .060), (.206, .040), (.216, .012), (.208, -.016), (.180, -.024))], sharp=180).grad(BRONZE0, BRONZE1, 'z').use('metal')))


def small_mushroom(base, up_, h, R, bone, lean=0.0):
    """A little mushroom that grows on something."""
    base, up_ = A(*base), unit(up_)
    side = unit(np.cross(up_, A(0, 1, .2)))
    p = [base - up_ * .02, base + up_ * h * .5 + side * lean * .5, base + up_ * h + side * lean]
    m.add(cloth(tube(p, [R * .36, R * .27, R * .30], 14, 5).grad(CREAM0, CREAM1, 'z')), bone)
    c = lathe([(0, R * .72), (R * .4, R * .66), (R * .80, R * .36), (R, -.02 * R), (R * .93, -R * .16), (R * .6, -R * .04), (R * .2, R * .02)], 24, 3, sharp=180)
    c.col[:, :3] = mix(CAP1, '#c39cf2', smoothstep(c.v[:, 2], 0, R * .7))
    c.tint(CREAM0, smoothstep(c.v[:, 2], .02 * R, -.06 * R))
    d = unit(p[2] - p[1])
    m.add(c.aim(p[2], d).use('skin'), bone)
    for a, e, r in ((0, 90, .24), (30, 38, .17), (150, 38, .17), (270, 38, .17)):
        a, e = math.radians(a), math.radians(e)
        n = A(cos(e) * cos(a), cos(e) * sin(a), sin(e))
        s = ball((R * r, R * r, R * .06), 12, 5).aim(A(0, 0, 0), unit(n * [1, 1, 1.25])).move(*(n * [R * .93, R * .93, R * .735]))
        m.add(s.aim(p[2], d).paint(CREAM1).use('skin'), bone)


q = hat(dome(math.radians(82), .33))
m.bone('sprout', q, q + A(-.02, .03, .2), 'cap')
small_mushroom(q, (.34, -.06, 1), .135, .092, 'sprout', -.02)
q = hat(dome(math.radians(116), .42))
small_mushroom(q, (.60, .40, 1), .072, .058, 'sprout', .01)

# ---------------------------------------------------------------- sleeves, hands, clogs

for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    N, X = 40, np.linspace(.10, .43, 8)
    k = (X - .10) / .33
    b = np.linspace(0, 2 * pi, N, endpoint=False)
    ry, rz, cz = .062 + .042 * k ** 1.5, .064 + .066 * k ** 1.5, .602 - .035 * k ** 1.7
    # The cuff is cut into five leaf points.
    pts = lambda x, a, c, z, w: np.stack([x + w * .034 * (.5 + .5 * cos(5 * b)), a * cos(b), z + c * sin(b)], 1) * q
    rows = [pts(x, a, c, z, k_ ** 3) for x, a, c, z, k_ in zip(X, ry, rz, cz, k)]
    kk = len(rows)
    rows += [pts(X[-1] + .001, ry[-1] - .009, rz[-1] - .009, cz[-1], 1)] + [pts(x, a - .013, c - .013, z, k_ ** 3) for x, a, c, z, k_ in list(zip(X, ry, rz, cz, k))[::-1][:6]]
    g = rings(rows)
    out = np.arange(len(g.v)) < N * kk
    g.col[:, :3] = np.where(out[:, None], mix(ROBE0, ROBE1, smoothstep(np.abs(g.v[:, 0]), .12, .44)), rgb('#7d55b8'))

    def sleeve_w(g, n=n):
        x, z = np.abs(g.v[:, 0]), g.v[:, 2]
        up, sl = smoothstep(x, .27, .36), smoothstep(z, .60, .48) * smoothstep(x, .33, .42) * .8
        g.w = ('map', {'arm1' + n: 1 - up, 'arm2' + n: up * (1 - sl), 'sleeve' + n: up * sl}, 0)
        return g
    m.add(sleeve_w(cloth(g)))
    e = [pts(X[-1] + .001 + .007 * cos(s), ry[-1] - .004 + .009 * sin(s), rz[-1] - .004 + .009 * sin(s), cz[-1], 1) for s in np.linspace(0, 2 * pi, 7, endpoint=False)]
    m.add(sleeve_w(rings(e + [e[0]]).paint(BRONZE1).use('metal')))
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
    hnd = fuse([p if q[0] > 0 else p.mirrored() for p in parts], voxel=.0065, smooth=9, tris=1700).grad(GLOVE0, GLOVE1, 'x', q[0] * .44, q[0] * .62).use('cloth')
    m.add(hnd, bones=['arm2' + n, 'hand' + n], power=8)
    g = lathe([(.034, -.022), (.046, -.018), (.050, 0), (.046, .018), (.034, .022)], 28, 3, sharp=180).rot(0, 90, 0).move(*((W0 + A(-.008, 0, 0)) * q))
    m.add(g.grad(BRONZE0, BRONZE1, 'z').use('metal'), 'hand' + n)
    if n == '.L':                        # a bronze shell on the back of the hand
        m.add(ball((.036, .034, .013), 22, 10, sharp=180).move(*(W0 + A(.050, 0, .036)) * q).grad(BRONZE0, BRONZE1, 'x').use('metal'), 'hand' + n)
    # Clogs
    f = [(.12, .02, .16), (.12, .00, .09), (.125, -.10, .058), (.135, -.24, .060), (.141, -.325, .062)]
    m.add(tube([A(*p) * q for p in f], [(.05, .05), (.06, .055), (.078, .056), (.086, .058), (.066, .050)], 20, 4, sharp=180).grad(BARK0, BARK1, 'y', .0, -.34).use('skin'), 'foot' + n)
    m.add(tube([A(.123, -.02, .013) * q, A(.133, -.20, .013) * q, A(.140, -.33, .015) * q], [(.062, .013), (.084, .013), (.058, .013)], 20, 4, sharp=180).paint(BRONZE0).use('metal'), 'foot' + n)

# ---------------------------------------------------------------- staff

S = lambda *p: STAFF + A(*p)
m.bone('staff', S(0, 0, 0), S(0, 0, .62), 'root')
m.bone('puff', S(0, 0, 1.22), S(0, 0, 1.36), 'staff')
wood = lambda g: g.grad(BARK0, '#a9713f', 'z', 0, 1.2).use('skin')
p = [S(0, 0, .0), S(.012, .0, .12), S(-.014, .006, .30), S(.0, 0, .48), S(.0, 0, .66), S(.018, -.004, .82), S(-.010, 0, .97), S(0, 0, 1.08)]
m.add(wood(tube(p, [.026, .027, .031, .027, .027, .034, .030, .044], 18, 5, sharp=180)), 'staff')
for z_, r in ((.30, .043), (.82, .046)):       # two smooth knots
    c = S(-.012 if z_ < .5 else .017, 0, z_)
    m.add(wood(ball((r, r, r * .72), 18, 10).move(*c)), 'staff')
for a in (20, 140, 260):       # three curling arms hold the puffball
    a = math.radians(a)
    d = A(cos(a), sin(a), 0)
    p = [S(0, 0, 1.05), S(0, 0, 1.09) + d * .06, S(0, 0, 1.17) + d * .125, S(0, 0, 1.28) + d * .138, S(0, 0, 1.345) + d * .098, S(0, 0, 1.325) + d * .062]
    m.add(wood(tube(p, [.028, .029, .026, .021, .017, .015], 12, 4, sharp=180)), 'staff')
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
        m.add(ball(.0165, 8, 4).move(*(PF + d * [.105, .105, .100])).paint('#ffe9c4').use('glow:#ffd9a8'), 'puff')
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
g.grad(HIDE0, HIDE1, 'z', SNAIL[2], .30)
g.tint('#4a3670', lambda v, n: .7 * smoothstep(v[:, 2], .045, .0))
m.add(g.use('skin'), bones=['snail'] + neck, power=5)
for q, n in ((1, '.L'), (-1, '.R')):
    p = [N_(q * .026, -.325, .270), N_(q * .046, -.340, .345), N_(q * .066, -.360, .415)]
    m.add(tube(p, [.022, .016, .017], 12, 5).grad(HIDE1, HIDE0, 'z').use('skin'), 'stalk' + n)
    c = N_(q * .068, -.362, .436)
    m.add(ball(.029, 22, 14, sharp=180).move(*c).paint('#ff8a2e').use(GLOW), 'stalk' + n)
    m.add(ball((.0065, .010, .020), 14, 8, sharp=180).move(c[0] + q * .002, c[1] - .024, c[2] + .002).paint(INK).use('glow:#3a2440'), 'stalk' + n)
    m.add(ring(.021, .0075, 20, 8, sharp=180).aim(c - A(0, -.004, .026), (q * .15, -.2, 1)).paint(BRONZE1).use('metal'), 'stalk' + n)
    p = [N_(q * .030, -.360, .235), N_(q * .050, -.405, .215), N_(q * .060, -.430, .225)]
    m.add(tube(p, [.012, .011, .014], 14, 4, sharp=180).paint(HIDE1).use('skin'), neck[-1])
# Shell: one spiral tube of glowing glass between bronze ribs.
SC, TURN = N_(0, .085, .245), 2.35
shell_ = len(m.parts)
t = np.linspace(0, 1, 74)
phi = math.radians(-62) - 2 * pi * TURN * (1 - t)
Rr = KS * (.006 + .128 * t ** 1.35)
tr = KS * (.018 + .070 * t ** 1.5)
wx = KS * (.030 + .066 * t)
path = np.stack([SC[0] + KS * .085 * (1 - t) ** 1.2, SC[1] - Rr * cos(phi), SC[2] + Rr * sin(phi)], 1)
g = tube(path, np.stack([wx, tr], 1), 18, 1, up=(0, 0, 1), sharp=180)
d = np.linalg.norm(g.v - SC, axis=1) / (KS * .22)
g.col[:, :3] = mix('#ffae48', '#d8360f', smoothstep(d, .1, .95))
m.add(g.use(GLOW), 'shell')
for i in range(30, 74, 11):
    j = min(max(i, 1), 72)
    c, w = path[j], unit(path[j + 1 if j < 73 else 73] - path[j - 1])
    x, y = A(1, 0, 0), np.cross(w, A(1, 0, 0))
    b = np.linspace(0, 2 * pi, 28, endpoint=False)
    q = [c + np.outer(cos(b) * (wx[j] + .001 + .011 * cos(e)), x) + np.outer(sin(b) * (tr[j] + .001 + .011 * cos(e)), y) + w * .017 * sin(e) for e in np.linspace(0, 2 * pi, 8, endpoint=False)]
    m.add(rings(q + [q[0]], sharp=180).grad(BRONZE0, BRONZE1, 'z').use('metal'), 'shell')
j = 73
c, w = path[73], unit(path[73] - path[71])       # the rolled lip
y, b = np.cross(w, A(1, 0, 0)), np.linspace(0, 2 * pi, 28, endpoint=False)
q = [c + np.outer(cos(b) * (wx[73] + .016 * cos(e)), A(1, 0, 0)) + np.outer(sin(b) * (tr[73] + .016 * cos(e)), y) + w * .020 * sin(e) for e in np.linspace(0, 2 * pi, 8, endpoint=False)]
m.add(rings(q + [q[0]], sharp=180).grad(BRONZE0, BRONZE1, 'z').use('metal'), 'shell')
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
mushroom_cap(bdome, bput, big_w, DL, gills=16, seg=80, rim=.02,
             spots=[(0, 0, .085)] + [(2 * pi * (i + .5) / 7, .42, .060 if i % 2 else .048) for i in range(7)] + [(2 * pi * i / 14, .74, .040 if i % 2 else .050) for i in range(14)])
g = tube([BIG + A(0, 0, -.02), BIG + A(0, .02, .10), BIG + A(0, .02, .45), BIG + A(0, -.03, .85), BIG + A(0, -.06, 1.0)], [.26, .20, .15, .15, .19], 28, 4, sharp=180)
m.add(big_w(cloth(g.grad(CREAM0, CREAM1, 'z', 0, .8))))
m.add(big_w(cloth(rings([np.stack([BIG[0] + r * (1 + .05 * cos(12 * ang)) * sin(ang), BIG[1] - .005 - r * (1 + .05 * cos(12 * ang)) * cos(ang), np.full(48, z_)], 1)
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
            if n == '.L':
                for i, b in enumerate(BEARD):
                    wx, wy, wz = vt[max(f - 2 * i, 0)] * e
                    d[b] = (cl(-wy * 220 - wz * 60 - dr[f][0] * .22, 15) + fl * 1.8 * math.sin(ph - .8 * i), cl(wx * 240, 16) + fl * 2.0 * math.sin(ph + .9 - .8 * i), 0)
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
    m.add(fxg(tube([at, at + A(0, 0, .09 * k), at + A(0, 0, .17 * k)], [.032 * k, .022 * k, .024 * k], 7, 2, cap='flat'), FX3), b)
    c = lathe([(0, .085), (.045, .078), (.090, .042), (.108, -.004), (.095, -.018), (.02, .0)], 12, 2).scale(k).move(*(at + A(0, 0, .165 * k)))
    c.col[:, :3] = mix(FX0, FX1, smoothstep(c.v[:, 2], .15 * k, .25 * k))
    m.add(c.use('fx'), b)
    m.add(fxg(ball((.030 * k, .030 * k, .012 * k), 10, 5).move(*(at + A(0, 0, .250 * k))), FX3), b)
m.bone('fx_grass', (0, 0, .02), (0, 0, .2), 'root')
m.add(fxg(ring(FR, 0, 80, section=[(-.020, -.004), (.020, -.004), (.020, .004), (-.020, .004)]).move(0, 0, .02), FX2, .95), 'fx_grass')
m.add(fxg(ring(FR * .82, 0, 60, section=[(-.009, -.004), (.009, -.004), (.009, .004), (-.009, .004)]).move(0, 0, .02), FT1, .9), 'fx_grass')
for i in range(12):
    a = 2 * pi * i / 12
    g = flat(leaf_shape(.10, .20), .006, .003, 1).rot(-90, 0, 0)
    g.v[:, 2] = np.abs(g.v[:, 2]) + .012
    m.add(fxg(g.rot(0, 0, math.degrees(a)).move(FR * .80 * sin(a) * -1, FR * .80 * cos(a), .008), FT0 if i % 2 else FT1, .9), 'fx_grass')

# Three spores: a glowing seed under a little parasol of pearls.
TIP = A(-.50, -.24, 1.28)
BURST = A(0, -6.0, 1.2)       # the enemy: the game sets a shooter's blow 6.0 m in front of him
spore, seeds_later = [], []
for i in range(3):
    b = m.bone(f'fx_spore{i}', TIP, TIP + A(0, 0, .2), 'root')
    spore.append(b)
    seeds_later.append(b)
    for k in range(7):
        a = 2 * pi * k / 7
        d = A(cos(a), sin(a), 0)
        p = [TIP + A(0, 0, .16), TIP + d * .17 + A(0, 0, .33), TIP + d * .33 + A(0, 0, .40)]
        m.add(fxg(tube(p, [.016, .013, .013], 5, 3, cap='flat'), FX3), b)
        m.add(fxg(ball(.040, 7, 4).move(*p[2]), FX0), b)
    for j in range(3):
        r = (.075, .055, .040)[j]
        e = m.bone(f'fx_dust{i}{j}', TIP, TIP + A(0, 0, .1), 'root')
        m.add(fxg(ball(r, 8, 5).move(*TIP), FX2 if j % 2 else FX1), e)

# The burst: a mushroom cloud of spores. Nothing in it is solid: every billow is a thin curved sheet that fades to nothing at its rim,
# laid in three shells round a glowing core, and the spores are fine dots painted on the sheets. Drawn from the inside to the outside.
CX, CY = BURST[0], BURST[1]
CAPC = A(CX, CY, 1.70)
rnd = np.random.default_rng(7)
VEIL0, VEIL2, EMB0, EMB1 = '#43189a', '#cfa9ff', '#ff5a22', '#ffcf8a'
cloud = {}          # bone -> its rest place
dots = {}           # bone -> list of (point, normal)


def billow(bone, at, nrm, R, L, lift, c0, c1, al, up_=(0, 0, 1), seg=14, spores=0):
    """One soft sheet: R wide, L long along `up_`, domed by `lift`, opaque only towards the middle. Its outline is never a circle."""
    at, n = A(*at), unit(nrm)
    y = A(*up_) - n * (A(*up_) @ n)
    y = unit(y) if np.linalg.norm(y) > 1e-3 else unit(np.cross(n, A(1, 0, 0)))
    x = np.cross(y, n)
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    w = 1 + .11 * cos(3 * a + rnd.uniform(0, 6)) + .07 * cos(5 * a + rnd.uniform(0, 6))
    place = lambda q, a, w: at + np.outer(q * w * R * cos(a), x) + np.outer(q * w * L * sin(a), y) + np.outer(lift * (1 - q ** 2) * np.ones_like(a), n)
    v, col = [(at + n * lift)[None]], [[*mix(c0, c1, 1.0), al]]
    for q, k in ((.36, .90), (.70, .40), (1.0, 0)):
        v.append(place(q, a, w))
        lit = np.clip(.5 + .5 * (v[-1][:, 2] - at[2]) / max(L, .05), 0, 1) * (1 - .45 * q) + .15     # light from above
        col += [[*c, al * k] for c in mix(c0, c1, lit)]
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(2):
        o, u = 1 + i * seg, 1 + (i + 1) * seg
        f += [(o + j, u + j, u + (j + 1) % seg, o + (j + 1) % seg) for j in range(seg)]
    m.add(Geo(np.vstack(v), f, col, mat='fx', sharp=180), bone)
    for _ in range(spores):
        q, b = math.sqrt(rnd.uniform(0, .85)), rnd.uniform(0, 2 * pi)
        dots.setdefault(bone, []).append((place(q, np.array([b]), 1.0)[0] + n * .012, n, q))


for b in seeds_later:       # each flying seed is a soft light: crossed glows round a small hot heart, dotted with spores
    for n in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.7, .7, 0), (.7, -.7, 0)):
        billow(b, TIP, n, .36, .36, 0, '#ff5a22', '#fff3d6', .80, up_=(0, 0, 1) if n[2] == 0 else (0, 1, 0), seg=18, spores=10)


def puff_bone(name, at):
    cloud[name] = A(*at)
    return m.bone(name, at, A(*at) + A(0, 0, .2), 'root')


def halo(bone, at, R, w, c, al, n=56):
    """A flat ring of light, soft to both sides."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rows, col = [], []
    for q, k in ((R - w, 0), (R, al), (R + w * .7, 0)):
        rows.append(np.stack([at[0] + q * cos(a), at[1] + q * sin(a), np.full(n, at[2])], 1))
        col += [[*rgb(c), k]] * n
    m.add(Geo(np.vstack(rows), [(i * n + j, i * n + n + j, i * n + n + (j + 1) % n, i * n + (j + 1) % n) for i in range(2) for j in range(n)], col, mat='fx'), bone)


for name, at in (('fx_wave', (CX, CY, .05)), ('fx_collar', (CX, CY, 1.22))):
    m.bone(name, at, A(*at) + A(0, 0, .2), 'root')
halo('fx_wave', (CX, CY, .05), 1.25, .30, FT1, .85)
halo('fx_wave', (CX, CY, .06), 1.52, .10, EMB1, .80)
halo('fx_collar', (CX, CY, 1.22), .62, .16, EMB1, .75)


# the glowing heart of the cap and of the stem
puff_bone('fx_core', CAPC)
for n in ((1, 0, 0), (0, 1, 0), (.7, .7, 0), (.7, -.7, 0), (0, 0, 1)):      # flat glows crossed in one point look soft from every side
    billow('fx_core', CAPC - A(0, 0, .10), n, .74, .46 if n[2] == 0 else .74, 0, '#ff7a35', '#fff0cf', .55, up_=(0, 0, 1) if n[2] == 0 else (0, 1, 0))
puff_bone('fx_stem', (CX, CY, .85))
for lay, (n_, k, al, c0, c1) in enumerate(((6, .60, .62, EMB0, EMB1), (10, 1.0, .54, '#4d1b9c', '#e08ab8'))):
    for i in range(n_):
        for j, z in enumerate((.30, .72, 1.14)):
            a = 2 * pi * (i + .5 * (j % 2)) / n_ + .5 * z
            rr = k * float(np.interp(z, [0, .3, .72, 1.14, 1.4], [.56, .38, .27, .33, .50]))
            d = A(cos(a), sin(a), 0)
            billow('fx_stem', (CX + rr * d[0], CY + rr * d[1], z), d, .17 * (.8 + .4 * k), .34, .04, c0, c1, al, up_=(-.35 * sin(a), .35 * cos(a), 1), seg=10,
                   spores=7 if lay else 0)
# the low cloud that rolls out over the floor
SEC = 6
for q in range(SEC):
    a = 2 * pi * (q + .5) / SEC
    b = puff_bone(f'fx_foot{q}', (CX + .74 * cos(a), CY + .74 * sin(a), .16))
    for i, (da, rr, z, R) in enumerate(((-.34, .56, .22, .34), (.18, .64, .26, .36), (-.12, .92, .17, .34), (.38, .90, .13, .30))):
        d = A(cos(a + da), sin(a + da), 1.15 if i < 2 else .8)
        billow(b, (CX + rr * d[0], CY + rr * d[1], z), d, R, R * .80, .12, VEIL0, '#c79cf0' if i % 2 else '#f59a78', .62, spores=9)
# the underside of the cap, lit by the core
under = [(2 * pi * i / 12, .66, 1.46, .30) for i in range(12)]
for q in range(SEC):
    a = 2 * pi * (q + .5) / SEC
    puff_bone(f'fx_cap{q}', CAPC + A(.66 * cos(a), .66 * sin(a), .10))
sector = lambda a: f'fx_cap{int((a % (2 * pi)) / (2 * pi) * SEC) % SEC}'
for a, rr, z, R in under:
    d = A(cos(a), sin(a), -.9)
    billow(sector(a), (CX + rr * cos(a), CY + rr * sin(a), z), d, R, R * .8, .06, '#c23a6a', '#ff9a5c', .50)
# two shells of the cap: the inner one warm lilac, the outer one violet with pale crowns, and a rolled rim
for n_, k, R, al, c0, c1, sp in ((20, .80, .38, .50, '#7a2aa8', '#ff9f80', 0), (40, 1.0, .38, .58, VEIL0, VEIL2, 38)):
    for i in range(n_):
        h = 1 - (i + .5) / n_ * 1.22                       # from the crown to a little below the widest place
        e, a = math.asin(max(h, -.24)), i * 2.39996
        d = A(cos(e) * cos(a), cos(e) * sin(a), sin(e))
        wide = 1 + .06 * cos(3 * a)
        at = CAPC + d * [.98 * k * wide, .98 * k * wide, .56 * k]
        size = R * (.86 + .26 * rnd.random())
        billow(sector(a), at, d * [1, 1, 1.55], size, size * .84, .30 * size, c0, c1, al, spores=sp)
for i in range(16):
    a = 2 * pi * i / 16
    d = A(cos(a), sin(a), -.15)
    billow(sector(a + .01), CAPC + A(1.02 * cos(a), 1.02 * sin(a), -.17), d, .27, .20, .09, '#54209a', '#f08fae', .54, spores=20)
# the spores themselves: small glowing specks, a few larger ones with a halo
for b, l in dots.items():
    v, f, col = [], [], []
    for i, (c, n, q) in enumerate(l):
        x = unit(np.cross(n, A(.13, .21, 1)))
        y = np.cross(n, x)
        big = i % 9 == 0
        t = rnd.uniform(0, 1)
        c_ = mix('#ffb070', '#fffbe6', t)
        if big:
            k, h = 6, rnd.uniform(.022, .036)
            o = len(v)
            v.append(c); col.append([*c_, 1.0])
            for j in range(k):
                e = 2 * pi * j / k
                v.append(c + h * (cos(e) * x + sin(e) * y)); col.append([*mix('#ff8a4c', '#ffd9a0', t), 0.0])
            f += [(o, o + 1 + j, o + 1 + (j + 1) % k) for j in range(k)]
        else:
            h, o = rnd.uniform(.0055, .0105), len(v)
            v += [c + h * x, c + h * y, c - h * x, c - h * y]
            col += [[*c_, .95]] * 4
            f.append((o, o + 1, o + 2, o + 3))
    m.add(Geo(np.array(v), f, col, mat='fx', sharp=180), b)
print('spores', sum(len(l) for l in dots.values()))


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
    m.add(fxg(ball(.070, 9, 6).move(*at), FX2 if i % 2 else FT1), b)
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
            'snail': dict(loc=(0, 0, .10)), neck[0]: (10, 0, 0), neck[1]: (14, 0, 0), **glare},
    19: {'hips': dict(loc=(0, -.04, -.06), rot=(5, 1, 3)), 'chest': (6, 0, 4), 'head': (-10, 0, 0), **staff((.02, -.04, 0), (4, 0, 0)), **left(24, 4, 20, 0), 'snail': dict(loc=(0, 0, 0)), **glare},
    28: {'hips': dict(loc=(0, .02, -.01), rot=(-4, 0, -3)), 'chest': (-7, 0, -4), 'head': (-4, 0, 4), **staff((.02, -.02, 0), (-2, 0, 0)), **left(26, 2, 22, 0), 'hand.L': (0, -20, 0)},
    38: {'hips': dict(loc=(0, .00, -.03), rot=(0, 0, 0)), 'chest': (-2, 0, 0), 'head': (-6, 0, 0), **staff((.02, -.03, 0), (2, 0, 0)), **left(24, 30, 18, 4), 'hand.L': (0, -10, 0)},
    HIT - 3: {'hips': dict(loc=(0, -.07, -.07), rot=(9, 0, 6)), 'chest': (11, 0, 8), 'head': (-18, 0, -6), **staff((.02, -.10, 0), (12, 0, 0)), **left(10, 82, 4, 0), 'hand.L': (0, 14, 0), **glare},
    HIT + 7: {'hips': dict(loc=(0, -.06, -.06), rot=(8, 0, 5)), 'chest': (9, 0, 7), 'head': (-17, 0, -6), **staff((.02, -.09, 0), (11, 0, 0)), **left(12, 80, 6, 2), **glare},
    HIT + 16: {'hips': dict(loc=(0, 0, .0), rot=(-2, 0, 0)), 'chest': (-3, 0, 0), 'head': (2, 0, 3), **staff((0, 0, 0), (-1, 0, 0)), **left(-20, 36, 44, 26), 'snail': dict(loc=(0, 0, 0)), **blink(1)},
}
put_ = lambda f, b, **kw: keys.setdefault(int(f), {}).__setitem__(b, kw)


LAND_ = [HIT - 6, HIT - 5, HIT - 4]


def drift(i, f):
    """Lazy flight along the straight line in front of him: the three wind round it like a loose cord and meet in the middle of the enemy."""
    t = float(np.clip((f - T0 - 2 * i) / (LAND_[i] - T0 - 2 * i), 0, 1))
    c = A(TIP[0] * (1 - float(smoothstep(t, 0, .30))), TIP[1] + (BURST[1] - TIP[1]) * t ** 1.3, TIP[2] + (BURST[2] - TIP[2]) * t + .42 * sin(pi * t))
    a = 2 * pi * (i / 3 + 1.15 * t)
    return c + A(cos(a), 0, sin(a)) * .24 * sin(pi * t) ** .8, t


for i, b in enumerate(spore):
    s0, s1 = T0 + 2 * i, LAND_[i]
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
fx += [dict(bone='fx_wave', start=HIT - 5, peak=HIT + 4, hold=HIT + 5, end=HIT + 11, scale=1.15), dict(bone='fx_collar', start=HIT - 3, peak=HIT + 5, hold=HIT + 6, end=HIT + 12, scale=1.3)]
# The cloud: it springs up from the floor, stands full at the blow, swells and rolls on, then drifts apart puff by puff.
for b, h in cloud.items():
    part = b[3:6]
    order = int(b[-1]) if b[-1].isdigit() else 0
    gone = {'cor': HIT + 14, 'ste': HIT + 17, 'foo': HIT + 17 + (order * 5 % 6) * .5}.get(part, HIT + 14 + (order * 5 % 6) * .9)
    root_ = A(CX, CY, 0)
    for f in range(HIT - 6, int(math.ceil(gone)) + 2):
        g = float(np.interp(f, [HIT - 6, HIT - 4, HIT - 2, HIT, HIT + 6, HIT + 18], [0, .42, .86, 1.0, 1.10, 1.20]))
        z = float(np.interp(f, [HIT - 6, HIT - 3, HIT, HIT + 18], [.25, .72, 1.0, 1.12]))         # it rises while it grows
        turn = .035 * (f - HIT) * (1 if part != 'foo' else -.6)
        d = h - root_
        away = 1 + .30 * float(smoothstep(f, gone - 8, gone + 1)) * (part in ('cap', 'foo'))
        x, y = [k * g * away for k in (d[0] * math.cos(turn) - d[1] * math.sin(turn), d[0] * math.sin(turn) + d[1] * math.cos(turn))]
        at = root_ + A(x, y, d[2] * (z if part != 'foo' else 1))
        k = g * (1 - float(smoothstep(f, gone - 6, gone + 1)))
        put_(f, b, loc=tuple(at - h), rot=(0, 0, math.degrees(turn)), scale=max(k, HIDDEN) if part != 'ste' or k >= g * .999 else (max(k, HIDDEN), g if k > .02 else HIDDEN, max(k, HIDDEN)))      # the stem thins out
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
    for b, x in zip(BEARD, (-20, -30, -24)):
        if b in d:
            d[b] = (d[b][0] + x * k, d[b][1], d[b][2])
m.clip('summon', SUM, land(SUM, keys, FIRST), fx=fx)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=14, yaw=24, pitch=3, zoom=1.12, shift=(0, .01)), ao_tint='#23303a', ao=0 if '--draft' in sys.argv else .40, soft=1)

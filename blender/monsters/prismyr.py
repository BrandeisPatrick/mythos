"""Prismyr, Shard Drake: a slender ruby dragon that carries a church window on each shoulder.

How it is built
* One smooth ruby body (`fuse`) with rows of round wine-red scales on it, each with a thin gold rim.
* A wing is a set of window panes between four long fingers. `pane(k, s, t)` is the surface between finger k and the next one:
  s runs from the wrist (0) to the free edge (1), t from finger to finger. Glass (see-through), lead lines and gold all lie on it.
* The light that falls through the wings lies on the floor as a painted sheet: the same panes, thrown down along the light.
* `Rig` works out every frame in the monster's own space, so that feet stay where they stand and rays start on the glass.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *
from forge import _flip, _stitch

K = .86                                    # the script is written on a larger drake
TAU = 2 * math.pi


class Drake(Monster):
    """Two more kinds of skinning: ('at', bones, power, point), a stiff part that rides on smooth skin, and ('map', {bone: weights})."""

    def _weights(s, g):
        if g.w[0] == 'at':
            q = Geo([g.w[3]], [])
            q.w = ('skin', g.w[1], g.w[2])
            return {n: np.full(len(g.v), w[0]) for n, w in super()._weights(q).items()}
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def _basis(s, b, key):
        return super()._basis(b, (key[0], tuple(np.asarray(key[1], float) * K), key[2]))

    def _report(s, *a):
        r = super()._report(*a)
        r['_warn'] = [w for w in r['_warn'] if 'visible all the time' not in w]     # the glass of the wings is meant to be
        return r

    def finish(s, **kw):
        for g in s.parts:
            g.v, g.p0 = g.v * K, g._p0() * K
            if g.w[0] == 'at':
                g.w = (*g.w[:3], g.w[3] * K)
        s.bones = {n: (h * K, t * K, p) for n, (h, t, p) in s.bones.items()}
        super().finish(**kw)

    def _textures(s, *a):
        """Hide the effects while baking: at rest they lie around the body and would shade it."""
        fx = [o for o in bpy.data.objects if o.name.endswith('_fx')]
        for o in fx:
            o.hide_render = True
        super()._textures(*a)
        for o in fx:
            o.hide_render = False


m = Drake('prismyr', 'Prismyr, Shard Drake', deck='Dragon', attribute='LIGHT', type='Dragon', level=4,
          atk=1700, defense=1400, accent='#ff5a4a', range='ranged',
          lore='It hatched where the first dawn struck the glass mountains, and it has never forgiven the dark. '
               'Those who counted the seven colours of its breath did not live to dispute the number.')

WINE0, WINE1, RUBY0, RUBY1, RUBY2 = '#3d0713', '#6e0f22', '#a01426', '#d0242f', '#ff5a48'
GOLD0, GOLD1, GOLD2 = '#a8641c', '#eeb040', '#ffe6a0'
LEAD = '#2b0a12'
SEVEN = ['#ff3040', '#ff8420', '#ffd82e', '#46d977', '#2fb4ff', '#4a62ff', '#b24cff']
A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
rs = np.random.RandomState(7)


def gold(g, a=GOLD0, b=GOLD2):
    z = g.normals()[:, 2]
    g.paint(GOLD1).tint(b, smoothstep(z, .2, .95) * .7).tint(a, smoothstep(-z, .2, .95) * .7)
    return g.use('metal', 180)


def join(gs):
    v, f, c, p, n = [], [], [], [], 0
    for g in gs:
        v.append(g.v), c.append(g.col), p.append(g._p0())
        f += [tuple(i + n for i in q) for q in g.f]
        n += len(g.v)
    o = Geo(np.vstack(v), f, np.vstack(c), gs[0].mat, gs[0].sharp)
    o.p0, o.surf = np.vstack(p), gs[0].surf
    return o


def put(g, wmap):
    g.w, g.fx = ('map', wmap), g.mat == 'fx'
    m.parts.append(g)
    return g


def mirror(g):
    """The same part on his right."""
    w, g.w = g.w, None
    q, g.w = g.mirrored(), w
    q.w = ('map', {_flip(b): x for b, x in w[1].items()})
    q.fx = g.fx
    m.parts.append(q)


def sheet(P, nu, nv, th):
    """A thin closed sheet along P(u, v), u and v in 0..1. P gives points; the front is where u x v points."""
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    p, e = P(U, V), 1e-3
    n = np.cross(P(U + e, V) - P(U - e, V), P(U, V + e) - P(U, V - e))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    N, q = nu * nv, lambda i, j: i * nv + j
    f = [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for i in range(nu - 1) for j in range(nv - 1)]
    f += [tuple(N + a for a in x[::-1]) for x in f]
    ed = [q(i, 0) for i in range(nu)] + [q(nu - 1, j) for j in range(1, nv)] + [q(i, nv - 1) for i in range(nu - 2, -1, -1)] + [q(0, j) for j in range(nv - 2, 0, -1)]
    f += [(ed[i], N + ed[i], N + ed[(i + 1) % len(ed)], ed[(i + 1) % len(ed)]) for i in range(len(ed))]
    g = Geo(np.concatenate([(p + n * th / 2).reshape(-1, 3), (p - n * th / 2).reshape(-1, 3)]), f, sharp=180)
    g.uv = np.tile(np.stack([U.ravel(), V.ravel()], 1), (2, 1))
    return g


# ---------------------------------------------------------------- skeleton
def low(p):
    """He was drawn on long legs: this shortens them and lets the rest sink."""
    p = np.array(p, float)
    p[..., 2] -= .13 * smoothstep(p[..., 2], .08, .55)
    return p


m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', low((0, .40, .82)), low((0, .10, .90)), 'root')
m.bone('chest', low((0, .10, .90)), low((0, -.24, 1.02)), 'hips')
NECK = [(0, -.25, 1.05), (0, -.42, 1.17), (0, -.505, 1.34), (0, -.50, 1.53), (0, -.475, 1.70), (0, -.52, 1.85)]
NECK = [tuple(low(p)) for p in NECK]
neck = m.chain('neck', NECK, 'chest')
HEAD0 = A(0, -.52, 1.73)
m.bone('head', HEAD0, HEAD0 + A(0, -.34, -.02), 'neck5')
m.bone('jaw', HEAD0 + A(0, -.07, -.045), HEAD0 + A(0, -.32, -.075), 'head')
TAIL = [(0, .46, .80), (0, .68, .68), (0, .91, .53), (0, 1.14, .41), (0, 1.36, .35), (0, 1.57, .36), (0, 1.76, .44), (0, 1.92, .57)]
TAIL = [tuple(low(p)) for p in TAIL]
tail = m.chain('tail', TAIL, 'hips')
FL = [A(.135, -.20, .93), A(.175, -.06, .60), A(.165, -.17, .13), A(.165, -.31, .035)]
HL = [A(.125, .36, .82), A(.195, .14, .50), A(.185, .47, .27), A(.185, .40, .06), A(.185, .26, .035)]
FL, HL = [low(p) for p in FL], [low(p) for p in HL]
m.bone('fl1.L', FL[0], FL[1], 'chest'), m.bone('fl2.L', FL[1], FL[2], 'fl1.L'), m.bone('ffoot.L', FL[2], FL[3], 'fl2.L')
m.bone('hl1.L', HL[0], HL[1], 'hips'), m.bone('hl2.L', HL[1], HL[2], 'hl1.L'), m.bone('hmeta.L', HL[2], HL[3], 'hl2.L'), m.bone('htoe.L', HL[3], HL[4], 'hmeta.L')

# The wing stands up like a window, leaning back a little: everything in it is drawn as (outwards, up) on that slope.
W_ = lambda x, z: A(x, .02 + .10 * x + .40 * (z - 1.08), z - .13)
ROOT, ELB, WRI = W_(.11, 1.08), W_(.40, 1.38), W_(.56, 1.86)
TIPS = [W_(.90, 2.72), W_(1.50, 2.42), W_(1.80, 1.82), W_(1.56, 1.20)]
BOW = [-.10, -.10, -.09, -.07]              # how far each finger is bent (upwards)
LEAN = unit(np.cross(W_(1, 1) - W_(0, 1), W_(0, 2) - W_(0, 1)))
LEAN = LEAN if LEAN[1] < 0 else -LEAN       # the front of the window


def finger(i, s):
    s = np.asarray(s, float)
    d = TIPS[i] - WRI
    side = unit(np.cross(LEAN, d))
    side = side if side[2] > 0 or side[0] < 0 else -side
    return WRI + d * s[..., None] + side * (-BOW[i] * 4 * s * (1 - s))[..., None] + LEAN * (.05 * np.sin(np.pi * s))[..., None]


m.bone('wing1.L', ROOT, ELB, 'chest'), m.bone('wing2.L', ELB, WRI, 'wing1.L')
for i in range(4):
    a, b = finger(i, .5), finger(i, 1.0)
    m.bone(f'f{i}a.L', WRI, a, 'wing2.L'), m.bone(f'f{i}b.L', a, b, f'f{i}a.L')
m.mirror_bones()
wingb = ['wing1', 'wing2'] + [f'f{i}{q}' for i in range(4) for q in 'ab']

# ---------------------------------------------------------------- the ruby body
SP = [(0, .50, .80), (0, .38, .82), (0, .22, .86), (0, .05, .90), (0, -.10, .95), (0, -.22, 1.02), (0, -.36, 1.12)]
SP = [tuple(low(p)) for p in SP] + NECK[2:]
torso = tube(SP, [(.075, .080), (.120, .128), (.098, .108), (.112, .138), (.140, .180), (.122, .156), (.092, .104), (.072, .080), (.060, .066), (.055, .060), (.054, .060)], sides=28, res=8)
limbs = []
for q in (1, -1):
    X = lambda p, q=q: tuple((low(p) if isinstance(p, tuple) else p) * A(q, 1, 1))   # joints are low already
    limbs += [
        tube([X((.085, -.19, .98)), X((.135, -.17, .84)), X((.170, -.09, .66)), X(FL[1]), X((.172, -.11, .40)), X((.166, -.155, .22)), X(FL[2])],
             [(.090, .125), (.082, .112), (.058, .070), (.050, .056), (.040, .046), (.032, .034), (.038, .040)], sides=20, res=5),
        tube([X((.165, -.14, .075)), X((.165, -.22, .062)), X((.165, -.28, .045))], [.046, .058, .042], sides=16),
        tube([X((.075, .37, .83)), X((.150, .30, .70)), X((.188, .19, .56)), X(HL[1]), X((.194, .30, .39)), X(HL[2])],
             [(.095, .150), (.100, .140), (.070, .084), (.056, .062), (.038, .044), (.032, .036)], sides=20, res=5),
        tube([X(HL[2]), X((.185, .445, .16)), X(HL[3])], [.032, .030, .040], sides=16),
        tube([X((.185, .41, .058)), X((.185, .33, .058)), X((.185, .27, .045))], [.044, .057, .042], sides=16),
        tube([X((.05, -.02, 1.00)), X(ROOT), X((ROOT * .55 + ELB * .45)), X(ELB)], [.080, .062, .046, .040], sides=16),
    ]
    for dx in (-.044, 0, .044):
        far = .014 if dx == 0 else 0
        limbs.append(tube([X((.165 + dx * .7, -.25, .050)), X((.165 + dx * 1.15, -.335 - far, .028))], [.032, .024], sides=10))
        limbs.append(tube([X((.185 + dx * .7, .30, .050)), X((.185 + dx * 1.15, .215 - far, .028))], [.031, .024], sides=10))
tl = tube([tuple(low((0, .38, .82)))] + TAIL, [.115, .098, .080, .064, .050, .039, .030, .022, .014], sides=20, res=8)
body = fuse([torso, tl, *limbs], voxel=.0125, smooth=7, tris=15500)
n_ = body.normals()
body.paint(RUBY1)
body.tint(RUBY0, smoothstep(n_[:, 2], .1, .9) * .8)
body.tint(RUBY2, smoothstep(-n_[:, 2] - .4 * n_[:, 1], .2, .95) * smoothstep(body.v[:, 2], .45, .60) * .55)
leg = (np.abs(body.v[:, 0]) > .07) * (body.v[:, 1] < .60)
body.tint(WINE1, leg * smoothstep(body.v[:, 2], .42, .12) * .95)
body.tint(WINE1, smoothstep(body.v[:, 1], 1.0, 1.75) * .9)
body.surface('scales', .55, .35)
SPINE = ['hips', 'chest', *neck, 'head', *tail]
LIMB = [b + s for b in ('fl1', 'fl2', 'ffoot', 'hl1', 'hl2', 'hmeta', 'htoe', 'wing1') for s in ('.L', '.R')]
m.add(body, bones=['hips', 'chest', *neck, *tail, *LIMB], power=5)
SKIN = BVHTree.FromPolygons([tuple(p) for p in body.v], [tuple(q) for q in body.f])


def seat(p, d, tree=SKIN):
    """Where a ray from the point p (inside) along d leaves the skin: (point, normal)."""
    d, p = unit(d), np.asarray(p, float)
    h = tree.ray_cast(Vector(p + d * 1.0), Vector(-d), 1.0)
    if h[0] is None:
        raise ValueError(f'no skin from {p} along {d}')
    n = np.array(h[1])
    return np.array(h[0]), n if n.dot(d) > 0 else -n


def ride(g, p, bones=SPINE, power=5):
    g.w = ('at', list(bones), power, np.asarray(p, float))
    g.fx = False
    m.parts.append(g)
    return g


# ---------------------------------------------------------------- scales in rows, wine-red with a thin gold rim
def scute(l, w, h, c0=WINE1, c1=RUBY0, c2='#e0424a', rim=.0065, nu=6, nv=7):
    """A round-ended domed scale that grows along +Z, its face towards -Y. Returns the scale and its gold rim."""
    prof = lambda v: (.55 + .45 * np.sin(np.clip(v / .55, 0, 1) * np.pi / 2)) * np.sqrt(np.clip(1 - np.clip((v - .52) / .4802, 0, 1) ** 2.2, 0, 1))
    P = lambda U, V: np.stack([(np.asarray(U) * 2 - 1) * w / 2 * prof(V), -h * (1 - (np.asarray(U) * 2 - 1) ** 2) * (.35 + .65 * np.sin(np.asarray(V) * np.pi * .8)), np.asarray(V) * l + 0 * np.asarray(U)], -1)
    g = sheet(P, nu, nv, .012)
    top = (nu - 1) * (nv - 1)               # no underside: nobody sees it, and it would poke through in the light web model
    g.f = g.f[:top] + g.f[2 * top:]
    u, v = np.abs(g.uv[:, 0] * 2 - 1), g.uv[:, 1]
    g.col[:, :3] = mix(c0, c1, smoothstep(v, .1, .9))
    g.tint(c2, (1 - smoothstep(u, 0, .55)) * smoothstep(v, .25, .7) * .55)
    e = 1 - .7 * (1 - np.linspace(0, 1, 8)) ** 1.7
    pth = np.vstack([P(0 * e, e), P(0 * e + 1, e)[::-1][1:]])
    return g.use('gem', 180).surface('smooth'), gold(tube(pth, rim, sides=4, res=1, cap='flat', sharp=180)).paint(GOLD1)


LINE = spline([(0, -.52, 1.70)] + NECK[4:1:-1] + [tuple(low(p)) for p in ((0, -.36, 1.12), (0, -.22, 1.02), (0, -.10, .95), (0, .05, .90), (0, .22, .86), (0, .38, .82))] + TAIL, 20)
DIST = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))])
L = DIST[-1]
at = lambda s: np.array([np.interp(s, DIST, LINE[:, k]) for k in range(3)])
SH = float(DIST[np.argmin(np.abs(LINE[:, 1] + .02) + (LINE[:, 2] > .97))])          # between the wings


def lay(s, ang, l, w, h, lift, **kw):
    """A scale on the skin at length s along the spine, ang degrees round from the ridge, pointing to the tail."""
    p, d = at(s), unit(at(s + .02) - at(s - .02))
    side = A(1, 0, 0)
    up = np.cross(d, side)
    up = up if up[2] + up[1] > 0 else -up
    a = math.radians(ang)
    q, n = seat(p, up * math.cos(a) + side * math.sin(a))
    n = unit(n - d * n.dot(d) * .6)
    fl, b = unit(d - n * n.dot(d)), math.radians(lift)
    for g in scute(l, w, h, **kw):
        ride(g.aim(q - n * .008 - fl * l * .15, fl * math.cos(b) + n * math.sin(b), n * math.cos(b) - fl * math.sin(b)), q)


s = .05
while s < L - .10:                          # the ridge
    z = np.interp(s / L, [0, .14, .30, .42, .60, .85, 1], [.115, .130, .190, .215, .165, .095, .06])
    lay(s, 0, z * 1.25, z, z * .20, np.interp(s / L, [0, .35, 1], [22, 15, 13]))
    s += z * .74
s = .12
while s < 2.35:                             # one row on each side
    z = np.interp(s, [.12, .6, SH, 1.45, 2.35], [.090, .125, .175, .150, .080])
    for sg in (1, -1):
        if abs(s - SH + .03) > .13:
            lay(s, sg * np.interp(s, [.12, .7, SH, 1.5, 2.3], [58, 56, 44, 52, 58]), z * 1.2, z * .98, z * .17, 10, c0=WINE0, c1=WINE1, c2=RUBY1)
    s += z * .82
s = .10
while s < 1.12:                             # broad bright plates down the throat and the chest
    z = np.interp(s, [.1, .45, .80, 1.12], [.105, .135, .215, .20])
    lay(s, 180, z * .95, z * 1.12, z * .13, 9, c0=RUBY0, c1='#ef4a3c', c2='#ffa070')
    s += z * .62
for y, z, a, l, w, b, dr in ((-.18, .77, 88, .30, .205, 'fl1.L', A(.05, .25, -.9)), (.33, .64, 88, .33, .23, 'hl1.L', A(.06, -.42, -.85))):      # one large shell on shoulder and thigh
    q, n = seat((0, y, z), (math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
    d = unit(dr - n * n.dot(dr))
    for g in scute(l, w, .045, WINE1, RUBY1, '#ff7060', .009, 8, 9):
        m.add(g.aim(q - d * l * .36 + n * .004, unit(d + n * .05), n), b, mirror=True)
for bone, a, b_, r, y in (('fl2.L', FL[1], FL[2], .054, -.03), ('hmeta.L', HL[2], HL[3], .040, -.012)):    # shin guards
    d = unit(b_ - a)
    n = unit(A(0, -1, 0) - d * -d[1])
    ln = np.linalg.norm(b_ - a)
    for g in scute(ln * .74, r * 2.1, .020, WINE1, RUBY0, RUBY1, .0065):
        m.add(g.aim(a + d * ln * .10 + n * (r * .72), d, n), bone, mirror=True)
for dx in (-.044, 0, .044):                 # claws: gold, round at the tip
    far = .014 if dx == 0 else 0
    for x, y, b in ((.165, -.335, 'ffoot.L'), (.185, .215, 'htoe.L')):
        c = tube([(x + dx * 1.15, y - far + .012, .034), (x + dx * 1.2, y - far - .028, .034), (x + dx * 1.24, y - far - .062, .012)], [.020, .016, .006], sides=10, res=3)
        m.add(gold(c), b, mirror=True)

# A gold collar at the foot of the neck, with one drop of glass.
s0 = float(DIST[np.argmin(np.abs(LINE[:, 2] - 1.07) + (LINE[:, 1] > -.2))])
c0, cd = at(s0), unit(at(s0 + .03) - at(s0 - .03))
cu = np.cross(cd, A(1, 0, 0))
cu = cu if cu[1] < 0 else -cu               # to the front
loop = []
for a in np.linspace(0, TAU, 33):
    q, n = seat(c0, cu * math.cos(a) + A(1, 0, 0) * math.sin(a))
    loop.append(q + n * .012)
m.add(gold(tube(loop, [(.015, .019)] * 33, sides=10, res=2, cap='none')), bones=['chest', *neck], power=5)
q, n = seat(c0, cu)
ride(gold(ring(.047, .012, 28, 9).rot(90, 0, 0)).aim(q + n * .026, -cd, n), q)
ride(ball((.040, .024, .040), 20, 12).grad('#ff9a3c', '#fff2c0').use('glow:#ffb050').aim(q + n * .026, -cd, n), q)

# ---------------------------------------------------------------- head: long, proud, with the prism in the brow
H = lambda x, y, z: HEAD0 + A(x, y, z)
HB = [H(0, .05, -.03), H(0, -.03, .022), H(0, -.11, .030), H(0, -.19, .008), H(0, -.27, -.018), H(0, -.345, -.030), H(0, -.395, -.040)]
bits = [tube(HB, [(.056, .060), (.084, .080), (.088, .080), (.064, .057), (.043, .040), (.033, .029), (.015, .013)], sides=26, res=7)]
for q in (1, -1):
    bits.append(ball((.040, .070, .044), 18, 12).move(*H(q * .054, -.055, -.022)))                       # cheek
    bits.append(tube([H(q * .016, -.250, .020), H(q * .044, -.175, .060), H(q * .074, -.095, .086), H(q * .084, .0, .092)], [.010, .022, .029, .014], sides=14))    # heavy brow
    bits.append(ball((.013, .024, .012), 12, 8).move(*H(q * .020, -.350, -.006)))                        # nostril
head = fuse(bits, voxel=.0066, smooth=5, tris=8500)
hn = head.normals()
head.paint(RUBY1).tint(RUBY0, smoothstep(hn[:, 2], .3, .95) * .8).tint(WINE1, smoothstep(head.v[:, 1], HEAD0[1] - .27, HEAD0[1] - .40) * .55)
head.tint(RUBY2, smoothstep(-hn[:, 2], .1, .9) * .4)
m.add(head.surface('smooth'), 'head')
HSK = BVHTree.FromPolygons([tuple(p) for p in head.v], [tuple(q) for q in head.f])
jaw = tube([H(0, -.03, -.060), H(0, -.11, -.076), H(0, -.20, -.076), H(0, -.29, -.074), H(0, -.355, -.070)], [(.066, .034), (.062, .029), (.043, .022), (.031, .017), (.013, .010)], sides=20, res=6)
m.add(jaw.paint(RUBY0).tint(RUBY2, smoothstep(-jaw.normals()[:, 2], .1, .9) * .6).surface('smooth'), 'jaw')
m.add(tube([H(0, -.05, -.050), H(0, -.15, -.058), H(0, -.25, -.057), H(0, -.335, -.056)], [(.026, .010), (.024, .010), (.018, .009), (.008, .006)], sides=16, res=4).paint('#ff7a3a').use('glow:#ff7030'), 'jaw')   # light in the throat
for x, y, l in ((.030, -.325, .034), (.040, -.265, .024)):
    m.add(gold(tube([H(x, y, -.034), H(x * 1.04, y - .003, -.034 - l * .6), H(x, y + .003, -.034 - l)], [.0095, .0075, .0025], sides=8, res=3)), 'head', mirror=True)
for sg in (1,):                             # eye: a narrow amber blade under the brow
    d = unit(A(.86, -.40, .20))
    o = H(.018, -.135, .022)
    p, n = seat(o, d, HSK)
    fr = unit(A(-.36, -.92, -.26))
    fr = unit(fr - d * fr.dot(d))
    up = np.cross(d, fr)
    up = up if up[2] > 0 else -up
    for a, b, h, off, c0_, c1_, mat in ((.052, .027, .005, -.002, LEAD, LEAD, 'skin'), (.041, .0165, .008, .0035, '#ff9a20', '#fff0a0', 'glow:#ffc040'), (.0055, .0150, .004, .0100, LEAD, LEAD, 'skin')):
        g = lathe([(1, 0), (.86, .5), (.5, .87), (0, 1)], 24, res=2, sharp=180).scale(a, b, h).grad(c0_, c1_, 'y').use(mat)
        g.v = p + d * off + np.outer(g.v[:, 0], fr) + np.outer(g.v[:, 1], up) + np.outer(g.v[:, 2], d)
        if np.cross(fr, up).dot(d) < 0:
            g.f = [q[::-1] for q in g.f]
        m.add(g.surface('smooth'), 'head', mirror=True)
    lid = tube([p + d * a + fr * b + up * c for a, b, c in ((.004, .064, -.010), (.012, .030, .014), (.015, -.012, .025), (.010, -.056, .026))], [.004, .012, .013, .004], sides=10, res=5)
    m.add(gold(lid), 'head', mirror=True)
# Horns: two long ones that sweep back like a lyre, two short ones below.
for pts, r in (([(.050, .0, .070), (.080, .10, .125), (.112, .23, .160), (.118, .37, .215), (.092, .49, .315)], [.031, .030, .025, .018, .007]),
               ([(.076, .01, .010), (.115, .085, .010), (.150, .17, .035), (.165, .245, .085)], [.021, .020, .015, .006])):
    g = tube([H(*p) for p in pts], r, sides=16, res=8, sharp=180)
    t = np.clip((g.v[:, 1] - HEAD0[1]) / pts[-1][1], 0, 1)
    g.paint(WINE0).tint(WINE1, smoothstep(t, .1, .5)).tint(GOLD1, smoothstep(t, .66, .72)).tint(GOLD2, smoothstep(t, .85, 1))
    m.add(g.use('metal', 180).surface('smooth'), 'head', mirror=True)
    c = spline([H(*p) for p in pts], 8)
    m.add(gold(ring(r[0] * 1.12, .007, 24, 7)).aim(c[5], c[6] - c[5]), 'head', mirror=True)
# The prism: a three-sided window of clear glass, white in the middle, all colours at its rim, in a gold setting.
n = unit(A(0, -.80, .60))
p = H(0, -.128, .128)
fw = unit(A(0, 0, 1) - n * n[2])          # one corner points up
sd = A(1, 0, 0)
tri = []
for k in range(3):
    a0 = TAU * k / 3
    for a in np.linspace(-.42, .42, 5):
        c = A(math.cos(a0), math.sin(a0)) * .056 + A(math.cos(a0 + a * 2.2), math.sin(a0 + a * 2.2)) * .020
        tri.append(c)
tri = np.array(tri)
T3 = lambda k, h: p + n * h + np.outer(tri[:, 0] * k, fw) + np.outer(tri[:, 1] * k, sd)
g = _stitch([T3(.80, -.055), T3(1.0, .010), T3(.90, .020), T3(.55, .028), (p + n * .030)[None]], True, 180)
if np.sum(g.normals() @ n) < 0:
    g.f = [q[::-1] for q in g.f]
ang = np.arctan2((g.v - p) @ sd, (g.v - p) @ fw) / TAU + .5
rim_ = np.linalg.norm(g.v - p - np.outer((g.v - p) @ n, n), axis=1) / .076
hue = np.array([rgb(c) for c in SEVEN + SEVEN[:1]])
g.col[:, :3] = np.stack([np.interp(ang, np.linspace(0, 1, 8), hue[:, k]) for k in range(3)], 1)
g.tint('#ffffff', (1 - smoothstep(rim_, .15, .75)) * .85)
m.add(g.use('glow:#ffffff', 180).surface('smooth'), 'head')
lp = np.vstack([T3(1.06, .012), T3(1.06, .012)[:1]])
m.add(gold(tube(lp, .0115, sides=8, res=1, cap='none')), 'head')
# A gold line down the bridge of the nose.
pts = []
for y in np.linspace(-.175, -.335, 7):
    q, k_ = seat(H(0, y, -.02), (0, -.1, 1), HSK)
    pts.append(q + k_ * .001)
m.add(gold(tube(pts, np.linspace(.0085, .004, 7), sides=8, res=2)), 'head')

# ---------------------------------------------------------------- the windows
SC = .15                                    # how deep the free edge swings in between two fingers
arch = lambda t: 1 - np.abs(2 * np.asarray(t, float) - 1) ** 1.6
ARM = spline([ROOT, W_(.24, 1.27), ELB, W_(.50, 1.62), WRI], 8)
arm_at = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(ARM)), ARM[::-1][:, k]) for k in range(3)], -1)      # 0 wrist, 1 shoulder
FLANK = spline([ROOT, A(.125, .20, .855), A(.135, .38, .77), A(.155, .60, .67)], 8)
flank = lambda s: np.stack([np.interp(s, np.linspace(0, 1, len(FLANK)), FLANK[:, k]) for k in range(3)], -1)


def pane(k, s, t):
    """The glass between finger k and the next (3: between the last finger, the arm and his flank)."""
    s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float))
    e = s * (1 - SC * arch(t) * smoothstep(s, .3, 1))
    bulge = LEAN * (.045 * np.sin(np.pi * t) * np.sin(np.pi * np.clip(s, 0, 1) * .9))[..., None]
    T = t[..., None]
    if k < 3:
        return finger(k, e) * (1 - T) + finger(k + 1, e) * T + bulge
    return finger(3, e) * (1 - T) + flank(e) * T + (1 - e)[..., None] * (arm_at(t) - WRI * (1 - T) - ROOT * T) + bulge


def pane_w(k, s, t):
    """Bone weights on the glass."""
    s, t = np.asarray(s, float), np.asarray(t, float)
    e = s * (1 - SC * arch(t) * smoothstep(s, .3, 1))
    half = smoothstep(e, .38, .62)
    w = {}

    def on(b, x):
        w[b] = w.get(b, 0) + x
    if k < 3:
        for i, x in ((k, 1 - t), (k + 1, t)):
            on(f'f{i}a.L', x * (1 - half)), on(f'f{i}b.L', x * half)
        return w
    near = 1 - smoothstep(e, .0, .45)
    h = smoothstep(t, .40, .62)
    on('wing2.L', near * (1 - h)), on('wing1.L', near * h * (1 - smoothstep(t, .85, 1)))
    on('chest', near * h * smoothstep(t, .85, 1) + (1 - near) * t * (1 - half))
    on('hips', (1 - near) * t * half)
    on('f3a.L', (1 - near) * (1 - t) * (1 - half)), on('f3b.L', (1 - near) * (1 - t) * half)
    return w


GLASS = []                                  # (k, s grid, t grid, colour, alpha): also thrown on the floor and lit up in the attack
ROWS = [(.02, .40), (.40, .70), (.70, 1.0)]
row_s = lambda r, t: r + (.10 * (arch(t) - .5) if .1 < r < .9 else 0)
PAINT = [['#a80f24', '#c01428', '#a80f24', '#98102a'], ['#e01c2c', '#ff3a2c', '#d01430', '#f02a28'], ['#ff5228', '#ffae28', '#ff3a38', '#ff8420']]
for k in range(4):
    for r, (a, b) in enumerate(ROWS):
        cuts = [0, 1] if r == 0 and k < 3 else [0, .5, 1] if k < 3 else [0, .34, .67, 1]
        for c in range(len(cuts) - 1):
            S, T = np.meshgrid(np.linspace(0, 1, 6), np.linspace(cuts[c], cuts[c + 1], 7 if len(cuts) == 2 else 5), indexing='ij')
            sa, sb = row_s(a, T), row_s(b, T)
            GLASS.append((k, sa + (sb - sa) * S, T, PAINT[r][(k + c) % 4], S, (T - cuts[c]) / (cuts[c + 1] - cuts[c])))


def glass(items, lift=0.0, al=.88, glow=0.0):
    v, f, col, W, n = [], [], [], [], 0
    for k, S, T, c, u, w in items:
        a, b = S.shape
        P = pane(k, S, T)
        P = P + LEAN * lift
        mid = np.sin(np.pi * u) * np.sin(np.pi * w)
        q = mix(c, '#ffd9a0', (.12 + glow) * mid.ravel() + glow * .5)
        v.append(P.reshape(-1, 3)), W.append(pane_w(k, S.ravel(), T.ravel()))
        col.append(np.column_stack([q, al - .07 * mid.ravel()]))
        f += [(n + i * b + j, n + (i + 1) * b + j, n + (i + 1) * b + j + 1, n + i * b + j + 1) for i in range(a - 1) for j in range(b - 1)]
        n += a * b
    g = Geo(np.vstack(v), f, np.vstack(col), 'fx', 180)
    names = sorted({b for w in W for b in w})
    return g, {b: np.concatenate([np.broadcast_to(w.get(b, 0.0), len(p)) for w, p in zip(W, v)]) for b in names}


g, w = glass(GLASS)
mirror(put(g, w))


def strip(k, s, t, r, col, mat='metal', sides=6, lift=0.0, close=False):
    """A round bar on the glass along the (s, t) path, moving with it."""
    s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float))
    p = pane(k, s, t) + LEAN * lift
    g = tube(p, r, sides=sides, res=1, cap='none' if close else 'round', sharp=180)
    i = np.argmin(((g.v[:, None] - p[None]) ** 2).sum(-1), 1)
    g = gold(g).paint(col) if mat == 'gold' else g.paint(col).use(mat, 180).surface('smooth')
    mirror(put(g, {b: x[i] for b, x in pane_w(k, s, t).items()}))


tt = np.linspace(0, 1, 15)
for k in range(4):
    for a, _ in ROWS[1:]:                   # lead across, in pointed arches
        strip(k, row_s(a, tt), tt, .0095, LEAD)
    strip(k, 1 + 0 * tt, tt, .0105, GOLD1, 'gold')
    ss = np.linspace(.42 if k < 3 else .04, .985, 11)
    for t in ((.5,) if k < 3 else (.34, .67)):
        strip(k, np.where(ss < .5, ss + .02, ss), 0 * ss + t, .0085, LEAD)
    # a round rose where the leads cross
    c = np.linspace(0, TAU, 21)
    mid = .70 + .05
    for t0 in ((.5,) if k < 3 else (.34, .67)):
        o_, e_ = np.float64(t0), .02
        rs_ = .075 if k < 3 else .085
        rt = rs_ * np.linalg.norm(pane(k, mid + e_, o_) - pane(k, mid - e_, o_)) / np.linalg.norm(pane(k, mid, o_ + e_) - pane(k, mid, o_ - e_))
        S, T = np.meshgrid(np.linspace(0, 1, 3), c, indexing='ij')
        g, w = glass([(k, mid + rs_ * S * np.cos(T), t0 + rt * S * np.sin(T), '#ffce58', S * 0 + .5, S * 0 + .5)], .006, .92)
        mirror(put(g, w)), strip(k, mid + rs_ * np.cos(c), t0 + rt * np.sin(c), .0085, GOLD1, 'gold', lift=.004, close=True)
for i in range(4):                          # the fingers: wine-red, with a gold tip
    s_ = np.linspace(0, 1.04, 15)
    p = finger(i, s_)
    g = tube(p, np.interp(s_, [0, .5, 1, 1.04], [.030, .021, .014, .008]), sides=10, res=1, sharp=180)
    q = np.argmin(((g.v[:, None] - p[None]) ** 2).sum(-1), 1)
    g.paint(WINE1).tint(RUBY1, smoothstep(g.normals()[:, 2], 0, 1) * .6).tint(GOLD1, smoothstep(s_[q], .90, .92))
    h = smoothstep(s_[q], .38, .62)
    mirror(put(g.use('gem', 180).surface('smooth'), {f'f{i}a.L': 1 - h, f'f{i}b.L': h}))
g = tube(ARM, np.interp(np.linspace(0, 1, len(ARM)), [0, .5, 1], [.052, .043, .036]), sides=14, res=1, sharp=180)
g.paint(RUBY0).tint(RUBY2, smoothstep(g.normals()[:, 2], .2, 1) * .5)
i = np.argmin(((g.v[:, None] - ARM[None]) ** 2).sum(-1), 1) / (len(ARM) - 1)
h = smoothstep(i, .40, .60)
mirror(put(g.use('gem', 180).surface('smooth'), {'wing1.L': 1 - h, 'wing2.L': h}))
m.add(gold(ball(.050, 18, 12)).move(*WRI), 'wing2.L', mirror=True)
m.add(ball((.030, .030, .030), 16, 10).paint('#ffd070').use('glow:#ffc060').move(*(WRI + LEAN * .032)), 'wing2.L', mirror=True)
m.add(gold(ball(.047, 16, 10)).move(*ELB), 'wing2.L', mirror=True)
g = tube([WRI + A(-.01, 0, .03), WRI + A(-.05, -.05, .11), WRI + A(-.05, -.12, .17)], [.022, .017, .006], sides=10, res=4)       # thumb claw
m.add(gold(g), 'wing2.L', mirror=True)

# Small windows of the same glass: a fin at the end of the tail and one behind each cheek.
def fin(base, d, face, l, w, bone, both_=False):
    """A pointed window: glass, a gold frame, one lead line."""
    prof = lambda v: np.sin(np.clip(v / .45, 0, 1) * np.pi / 2) ** .7 * np.cos(np.clip((v - .45) / .56, 0, 1) * np.pi / 2) ** .75
    v = np.linspace(0, 1, 11)
    S, T = np.meshgrid(np.linspace(-1, 1, 5), v, indexing='ij')
    p = np.stack([S * prof(T) * w / 2, 0 * S, T * l], -1).reshape(-1, 3)
    g = Geo(p, [(i * 11 + j, i * 11 + 11 + j, i * 11 + 12 + j, i * 11 + 1 + j) for i in range(4) for j in range(10)], sharp=180).use('fx', 180)
    q = T.ravel()
    g.col[:, :3] = mix('#c01828', '#ffb040', smoothstep(q, .15, .95))
    g.col[:, 3] = .82
    m.add(g.aim(base, d, face), bone, mirror=both_)
    e = np.vstack([np.stack([-prof(v) * w / 2, 0 * v, v * l], 1), np.stack([prof(v) * w / 2, 0 * v, v * l], 1)[::-1][1:]])
    m.add(gold(tube(e, .0085, sides=6, res=1, cap='none')).paint(GOLD1).aim(base, d, face), bone, mirror=both_)
    m.add(tube([(0, 0, .02), (0, 0, l * .5), (0, 0, l * .94)], [.010, .008, .004], sides=6, res=2).paint(LEAD).use('metal', 180).surface('smooth').aim(base, d, face), bone, mirror=both_)


end, dr = A(*TAIL[-1]), unit(A(*TAIL[-1]) - A(*TAIL[-2]))
for a, l, w_ in ((0, .40, .17), (48, .28, .13), (-48, .28, .13)):
    a = math.radians(a)
    d = dr * math.cos(a) + A(1, 0, 0) * math.sin(a)
    fin(end - dr * .03 + A(0, 0, .002 * abs(math.degrees(a))) * .1, d, unit(np.cross(dr, A(1, 0, 0)) * 1.0), l, w_, 'tail7')
m.add(gold(ball((.030, .030, .030), 14, 10)).move(*end), 'tail7')
for d, l, w_ in ((A(.46, .84, .20), .27, .085), (A(.52, .84, -.10), .25, .080), (A(.46, .82, -.42), .19, .070)):       # swept back like a gill
    fin(H(.060, -.015, -.020), unit(d), unit(A(.86, -.5, .1)), l, w_, 'head', True)
SZ = A(1.06, 1.24, 1.12)                    # a longer, prouder head
for g in m.parts:
    if g.w[0] == 'rigid' and g.w[1][0].split('.')[0] in ('head', 'jaw'):
        g.v = HEAD0 + (g.v - HEAD0) * SZ

# ---------------------------------------------------------------- rig in the world
Q = lambda x=0, y=0, z=0: Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_quaternion()
rot = lambda q, v: A(*(q @ Vector(v)))
deg = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
ss_ = lambda f, a, b: float(smoothstep(f, a, b))
flipq = lambda q: Quaternion((q.w, q.x, -q.y, -q.z))


def pchip(keys, f):
    """keys {frame: value or vector}: smooth, without overshoot."""
    x = sorted(keys)
    y = np.array([np.atleast_1d(np.asarray(keys[q], float)) for q in x])
    one = np.ndim(keys[x[0]]) == 0
    if len(x) == 1 or f <= x[0] or f >= x[-1]:
        r = y[0] if f <= x[0] else y[-1]
        return float(r[0]) if one else r
    x = np.array(x, float)
    h, d = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = d[i - 1], d[i]
        ok = a * b > 0
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        g[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)), 0)
    i = int(np.searchsorted(x, f, 'right')) - 1
    t = (f - x[i]) / h[i]
    r = (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * g[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * g[i + 1]
    return float(r[0]) if one else r


def framed(d, n):
    d = unit(d)
    n = unit(np.asarray(n, float) - d * np.dot(n, d))
    return Matrix(np.stack([d, n, np.cross(d, n)], 1).tolist()).to_quaternion()


class Rig:
    def __init__(s):
        s.q, s.loc, s.sc, s._w = {}, {}, {}, {}

    def set(s, b, q=None, loc=None, scale=None):
        for d, x in ((s.q, q), (s.loc, None if loc is None else A(*loc)), (s.sc, scale)):
            if x is not None:
                d[b] = x
        s._w = {}

    def world(s, b):
        if b not in s._w:
            h, _, p = m.bones[b]
            W, P = s.world(p) if p else (Quaternion(), A(0, 0, 0))
            hp = m.bones[p][0] if p else A(0, 0, 0)
            s._w[b] = (W @ s.q.get(b, Quaternion()), P + rot(W, h - hp + s.loc.get(b, 0)))
        return s._w[b]

    def point(s, b, p):
        W, P = s.world(b)
        return P + rot(W, np.asarray(p, float) - m.bones[b][0])

    def leg(s, names, T, turn=Quaternion()):
        """Two-bone reach: the third bone's head goes to T and keeps its rest direction, turned by `turn`."""
        a, b, c = names
        ha, hb, hc = (m.bones[n][0] for n in names)
        W, _ = s.world(m.bones[a][2])
        s.q.pop(a, None)
        s._w = {}
        S = s.world(a)[1]
        la, lb = np.linalg.norm(hb - ha), np.linalg.norm(hc - hb)
        v = np.asarray(T, float) - S
        D = min(max(np.linalg.norm(v), .12), (la + lb) * .998)
        u = unit(v)
        pl = (hb - ha) - unit(hc - ha) * (hb - ha).dot(unit(hc - ha))
        pl = unit(pl - u * pl.dot(u))
        x = (la * la + D * D - lb * lb) / (2 * D)
        e, w = S + u * x + pl * math.sqrt(max(la * la - x * x, 0)), S + u * D
        n0, n1 = np.cross(hb - ha, hc - hb), np.cross(e - S, w - e)
        W1 = framed(e - S, n1) @ framed(hb - ha, n0).inverted()
        W2 = framed(w - e, n1) @ framed(hc - hb, n0).inverted()
        s.set(a, W.inverted() @ W1), s.set(b, W1.inverted() @ W2), s.set(c, W2.inverted() @ turn)

    def keys(s):
        out = {}
        for b in set(s.q) | set(s.loc) | set(s.sc):
            out[b] = dict(rot=deg(s.q.get(b, Quaternion())), loc=tuple(s.loc.get(b, A(0, 0, 0))))
            if b in s.sc:
                out[b]['scale'] = s.sc[b]
        return out


def wing(R, sd, sweep=0, lift=0, tilt=0, fold=0, curl=0):
    """sweep: + back, - forward. lift: + up. tilt: + the top leans forward. fold 0..1: fingers close and the arm draws in. curl: tips bend forward."""
    f = (lambda q: q) if sd > 0 else flipq
    e = '.L' if sd > 0 else '.R'
    R.set('wing1' + e, f(Q(tilt * .75, -lift + 10 * fold, sweep + 26 * fold)))
    R.set('wing2' + e, f(Q(tilt * .25, 22 * fold, 14 * fold)))
    for i in range(4):
        R.set(f'f{i}a{e}', f(Q(-curl * .3, (30 - 22 * i) * -fold * 1.15, -curl * .5)))
        R.set(f'f{i}b{e}', f(Q(-curl * .4, 0, -curl * .7)))


FEET = {'fl.L': (0, -.10, 0), 'fl.R': (0, .04, 0), 'hl.L': (.02, -.10, 0), 'hl.R': (.02, .07, 0)}


def stand(hips=(0, 0, 0), loc=(0, 0, 0), chest=(0, 0, 0), nk=(0, 0, 0), top=(0, 0, 0), head=(0, 0, 0), jaw=0, tl=(0, 0), phase=0.0, amp=1.0, feet=None, L=None, R_=None):
    """nk: turn shared by the lower half of the neck, top: by the upper half. tl: (up, sideways) bend of the tail."""
    R = Rig()
    R.set('hips', Q(*hips), loc)
    R.set('chest', Q(*chest))
    for i, b in enumerate(neck):
        x = nk if i < 2 else top
        R.set(b, Q(*[q / (2 if i < 2 else 3) for q in x]))
    R.set('head', Q(*head)), R.set('jaw', Q(jaw))
    for i, b in enumerate(tail):
        R.set(b, Q(-tl[0] / 7 + amp * 2.0 * math.sin(phase - i * .75 + 1), 0, tl[1] / 7 * (.6 + .15 * i) + amp * 4.2 * math.sin(phase - i * .75)))
    wing(R, 1, **(L or {})), wing(R, -1, **(R_ or L or {}))
    for k, d in {**FEET, **(feet or {})}.items():
        d = A(d[0] * (1 if k[-1] == 'L' else -1), *d[1:])
        a, e = k.split('.')
        names = ('fl1.', 'fl2.', 'ffoot.') if a == 'fl' else ('hl1.', 'hl2.', 'hmeta.')
        lift = float(np.clip(d[2] / .3, 0, 1))
        R.leg([n + e for n in names], m.bones[names[2] + e][0] + d, Q((-40 if a == 'fl' else 35) * lift))
    return R


# The easy stance: chest high, neck in an S, head a little turned, one foot forward.
BASE = dict(hips=(-6, 0, 0), loc=(0, .01, -.03), chest=(-6, 0, 0), nk=(-26, 0, 4), top=(34, 0, 8), head=(8, 0, 8), jaw=0, tl=(4, 62), L=dict(sweep=-10, lift=0, tilt=32, curl=8))


def blend(keys, f):
    """keys {frame: pose}: every number of a pose moves smoothly. A pose is BASE with changes."""
    P = {k: {**BASE, **v} for k, v in keys.items()}
    out = {}
    for n in ('hips', 'loc', 'chest', 'nk', 'top', 'head', 'jaw', 'tl'):
        out[n] = pchip({k: p[n] for k, p in P.items()}, f)
    for sd in ('L', 'R_'):
        w = {k: {**dict(sweep=0, lift=0, tilt=0, fold=0, curl=0), **p.get(sd, p['L'])} for k, p in P.items()}
        out[sd] = {n: pchip({k: q[n] for k, q in w.items()}, f) for n in ('sweep', 'lift', 'tilt', 'fold', 'curl')}
    out['feet'] = {q: pchip({k: p.get('feet', {}).get(q, FEET[q]) for k, p in P.items()}, f) for q in FEET}
    return out


# ---------------------------------------------------------------- effects
FXH = {}


def fxbone(name, head):
    """A bone for an effect. Its parts are given where they belong, but wait far behind him, so that they throw no shade while baking."""
    head, off = A(*head), A(0, 6 + 4.0 * len(FXH), 0)
    FXH[name] = (head, head + off)
    m.bone('fx_' + name, head + off, head + off + A(0, 0, .3), 'root')

    def add(*gs):
        for g in gs:
            m.add(g.move(*off), 'fx_' + name)
    return add


def fxkey(P, name, sc, to=None, q=None):
    """Show an effect: scale, the place its head goes to (None: where it belongs), its turn."""
    s = tuple(max(x, HIDDEN) for x in sc) if not np.isscalar(sc) else max(sc, HIDDEN)
    head, wait = FXH[name]
    P['fx_' + name] = dict(scale=s, loc=tuple((head if to is None else A(*to)) - wait), rot=deg(q) if q is not None else (0, 0, 0))


def flat(p, f, col, al):
    g = Geo(np.asarray(p, float), f, sharp=180).use('fx', 180)
    g.col[:, :3] = rgb(col) if isinstance(col, str) else col
    g.col[:, 3] = al
    return g


def disc_ring(rs_, cols, als, n=56):
    """Flat rings in the XZ plane, faded between radii."""
    a = np.linspace(0, TAU, n + 1)
    v = np.vstack([np.stack([np.sin(a) * r, 0 * a, np.cos(a) * r], 1) for r in rs_])
    return flat(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rs_) - 1) for i in range(n)],
                np.vstack([np.tile(rgb(c), (n + 1, 1)) for c in cols]), np.repeat(als, n + 1))


def petal(l, w, c, a0=.95, n=11):
    """A pointed window of light along +Z in the XZ plane, brighter in the middle."""
    v = np.linspace(0, 1, n)
    h = np.sin(np.clip(v / .5, 0, 1) * np.pi / 2) ** .8 * np.cos(np.clip((v - .5) / .5, 0, 1) * np.pi / 2) ** .8 * w / 2
    P = np.vstack([np.stack([x * h, 0 * v, v * l], 1) for x in (-1, -.45, .45, 1)])
    col = np.vstack([mix(c, '#ffffff', .0 * v), mix(c, '#ffffff', .28 + 0 * v), mix(c, '#ffffff', .28 + 0 * v), mix(c, '#ffffff', .0 * v)])
    return flat(P, [(i * n + j, i * n + n + j, i * n + n + 1 + j, i * n + j + 1) for i in range(3) for j in range(n - 1)], col, np.tile(a0 * (1 - .35 * v), 4))


# Light on the floor: each pane of both wings, thrown down and back.
add = fxbone('floor', (0, .30, .055))
FALL = A(.10, .62, -1.0)
v, f, col, n = [], [], [], 0
for k, S, T, c, u, w in GLASS:
    P = pane(k, S, T)
    P = P + FALL * ((P[..., 2:] - .055) / 1.0)
    P[..., 1] = .15 + (P[..., 1] - .30) * .82
    P[..., 0] = P[..., 0] * .92
    a, b = S.shape
    cc = c
    fade = .66 * smoothstep(P[..., 1], 2.75, 1.5) * (.75 + .25 * np.sin(np.pi * u) * np.sin(np.pi * w))
    mid = np.stack([S * 0 + P[..., 0].mean(), S * 0 + P[..., 1].mean(), S * 0 + .055], -1)
    P = mid + (P - mid) * .93              # the lead throws a line of shade
    for sg in (1, -1):
        q = P.reshape(-1, 3) * A(sg, 1, 1)
        v.append(q), col.append(np.column_stack([mix(cc, '#ffc070', .10 + .2 * np.sin(np.pi * u.ravel())), fade.ravel()]))
        f += [(n + i * b + j, n + (i + 1) * b + j, n + (i + 1) * b + j + 1, n + i * b + j + 1) for i in range(a - 1) for j in range(b - 1)]
        n += a * b
col = np.vstack(col)
add(flat(np.vstack(v), f, col[:, :3], col[:, 3]))

END = A(0, -7.4, 1.45)                      # the enemy, in script units (about 6.4 m after scaling)
AL, HIT = 72, 36
ATT = {0: {}, 10: dict(hips=(4, 0, -4), loc=(0, .10, -.10), chest=(6, 0, -4), nk=(-16, 0, -6), top=(-14, 0, -4), head=(16, 0, 0), tl=(10, 50),
                       L=dict(sweep=18, lift=-6, tilt=-14, curl=-6), R_=dict(sweep=20, lift=-8, tilt=-14, curl=-6)),
       23: dict(hips=(-10, 0, 6), loc=(0, .06, .05), chest=(-12, 0, 8), nk=(-14, 0, 6), top=(-6, 0, 8), head=(-14, 0, 4), jaw=4, tl=(-6, 40),
                L=dict(sweep=-12, lift=10, tilt=100, curl=8), R_=dict(sweep=24, lift=4, tilt=-10, curl=-4)),
       31: dict(hips=(-12, 0, 6), loc=(0, .08, .05), chest=(-13, 0, 8), nk=(-16, 0, 4), top=(-8, 0, 4), head=(-10, 0, 0), jaw=6, tl=(-8, 40),
                L=dict(sweep=-12, lift=11, tilt=106, curl=10), R_=dict(sweep=27, lift=5, tilt=-12, curl=-4)),
       36: dict(hips=(3, 0, 2), loc=(0, -.10, -.05), chest=(3, 0, 4), nk=(16, 0, 0), top=(4, 0, -4), head=(-14, 0, -4), jaw=26, tl=(12, 60),
                L=dict(sweep=-12, lift=8, tilt=92, curl=4), R_=dict(sweep=10, lift=8, tilt=34, curl=10)),
       50: dict(hips=(2, 0, 2), loc=(0, -.08, -.045), chest=(2, 0, 4), nk=(13, 0, 0), top=(4, 0, -4), head=(-12, 0, -4), jaw=20, tl=(10, 60),
                L=dict(sweep=-12, lift=8, tilt=90, curl=5), R_=dict(sweep=8, lift=7, tilt=33, curl=10)),
       72: {}}
rig_att = lambda f: stand(**blend(ATT, f), phase=TAU * f / AL, amp=1.0 + .6 * math.sin(np.pi * f / AL))


def on_glass(R, k, s, t):
    """Where a point of the left window is in a pose."""
    P = pane(k, s, t)
    w = pane_w(k, s, t)
    return sum(float(x) * R.point(b, P) for b, x in w.items())


RH = rig_att(34)
OUT = [on_glass(RH, k, s, t) for k, s, t in ((0, .82, .3), (0, .80, .75), (1, .78, .35), (1, .76, .75), (2, .74, .35), (2, .72, .72), (3, .70, .25))]
HEART = on_glass(RH, 1, .55, .5)
SKY_ = HEART + A(.25, 1.6, 4.4)
add = fxbone('white', SKY_)
d = unit(HEART - SKY_)
for r, c, al in ((.30, '#ffd9b0', .16), (.17, '#fff0d0', .34), (.085, '#ffffff', .95)):
    g = tube([SKY_, (SKY_ + HEART) / 2, SKY_ * .1 + HEART * .9, HEART], [r * .55, r * .85, r, r], sides=14, res=6, cap='none', sharp=180).paint(c).use('fx', 180)
    g.col[:, 3] = al * smoothstep(np.linalg.norm(g.v - SKY_, axis=1), 0, 1.6) * smoothstep(np.linalg.norm(g.v - SKY_, axis=1) / np.linalg.norm(HEART - SKY_), 1.02, .90)
    add(g)
for i, c in enumerate(SEVEN):               # the seven rays: each leaves the glass at its own place, swings out, and all meet again
    a = OUT[i]
    x = (i - 3) / 3
    pts = [a, a + A(x * .55, -1.3, .20 - .20 * abs(x)), A(x * 1.45, -4.0, 2.35 - .75 * abs(x)), END + A(x * .75, 1.5, .42 - .2 * abs(x)), END]
    add = fxbone(f'ray{i}', a)
    for r, q, al in ((.075, c, .42), (.040, c, 1), (.016, '#ffffff', .95)):
        g = tube(pts, [r * .6, r, r * 1.15, r, r * .7], sides=6, res=6, cap='none', sharp=180).paint(q).use('fx', 180)
        g.col[:, 3] = al
        add(g)
add = fxbone('flash', HEART)                # where the white light enters the glass
for j in range(4):
    add(petal(.62 if j % 2 == 0 else .36, .10, '#fff0c0').rot(0, 90 * j, 0).move(*HEART), petal(.34, .07, '#ffffff').rot(0, 90 * j + 45, 0).move(*HEART))
add = fxbone('burst', END)                  # at the enemy: a round window of seven colours opens
for j in range(14):
    add(petal(1.15 if j % 2 == 0 else .72, .30, SEVEN[(j // 2) % 7 if j % 2 == 0 else (j // 2 + 3) % 7]).move(0, 0, .16).rot(0, 360 * j / 14, 0).move(*END))
add(disc_ring([.0, .13, .20], ['#ffffff', '#ffffff', '#ffe0a0'], [1, 1, .4], 28).move(*(END - A(0, .02, 0))), disc_ring([1.25, 1.31, 1.36], ['#ffd070', '#fff4d0', '#ffd070'], [.2, 1, .2]).move(*END))
add = fxbone('rose', END * A(1, 1, 0) + A(0, 0, .055))      # and lies on the floor under it
for j in range(14):
    add(petal(1.45, .52, SEVEN[j % 7], .62).move(0, 0, .22).rot(-90, 0, 360 * j / 14).move(*FXH['rose'][0]))
add(disc_ring([1.72, 1.79], ['#ffc860', '#ffc860'], [.8, .8]).rot(90, 0, 0).move(*FXH['rose'][0]))

# Defence: half a rose window. Seven panes of coloured glass, all hinged at one point on the floor, open like a fan.
HUB = A(0, -1.30, .10)
Z0, ZC, Z1 = .26, 1.42, 1.98
hw_ = lambda z: np.where(z < ZC, z * .218, ZC * .218 * (1 - np.clip((z - ZC) / (Z1 + .004 - ZC), 0, 1) ** 1.55))


def window(c):
    """One pane that stands on the origin and faces -Y: a wedge with a pointed arch, gold frame, lead lines, a round eye."""
    gl = []
    rise = lambda z, s: z + .10 * (1 - np.abs(s) ** 1.4) * (z > Z0 + .01) * (z < Z1 - .01)
    for z0, z1, (dark, light) in ((Z0, .66, (.55, 0)), (.66, 1.10, (.25, 0)), (1.10, Z1, (0, .04))):
        base = tuple(mix(tuple(mix(c, '#5a0618', dark)), '#fff0c0', light))
        for s0, s1 in ((-1, 0), (0, 1)):
            S, T = np.meshgrid(np.linspace(s0, s1, 4), np.linspace(0, 1, 8 if z1 == Z1 else 4), indexing='ij')
            Z = rise(z0, S) + (rise(z1, S) - rise(z0, S)) * T
            P = np.stack([S * hw_(Z), -.05 * (1 - S ** 2), Z], -1).reshape(-1, 3)
            a, b = S.shape
            q = (np.sin(np.pi * (S - s0)) * np.sin(np.pi * T)).ravel()
            gl.append((P, [(i * b + j, i * b + b + j, i * b + b + 1 + j, i * b + j + 1) for i in range(a - 1) for j in range(b - 1)], np.column_stack([mix(base, '#fff6d8', .20 * q), .90 - .10 * q])))
    v = np.vstack([p for p, _, _ in gl])
    f, n = [], 0
    for p, q, _ in gl:
        f += [tuple(i + n for i in x) for x in q]
        n += len(p)
    col = np.vstack([q for _, _, q in gl])
    out = [flat(v, f, col[:, :3], col[:, 3])]
    e = np.r_[np.linspace(Z0, ZC, 4), 1.56, 1.70, 1.82, 1.91, 1.96]
    pth = np.vstack([np.stack([-hw_(e), 0 * e, e], 1), [(0, 0, Z1)], np.stack([hw_(e), 0 * e, e], 1)[::-1]])
    out.append(gold(tube(np.vstack([pth, pth[:1]]), .022, sides=7, res=1, cap='none')).paint(GOLD1))
    x = np.linspace(-1, 1, 9)
    bars = [tube(np.stack([x * hw_(rise(z, x)), -.05 * (1 - x ** 2) - .004, rise(z, x)], 1), .0115, sides=5, res=1, cap='flat') for z in (.66, 1.10)]
    bars.append(tube([(0, -.054, Z0), (0, -.054, .9), (0, -.054, 1.34)], .0115, sides=5, res=1, cap='flat'))
    bars.append(tube([(0, -.054, 1.62), (0, -.03, Z1 - .02)], .0100, sides=5, res=1, cap='flat'))
    out.append(join(bars).paint(LEAD).use('metal', 180).surface('smooth'))
    q = np.linspace(0, TAU, 21)
    E = np.stack([.14 * np.sin(q), 0 * q - .058, 1.48 + .14 * np.cos(q)], 1)
    out.append(gold(tube(E, .0145, sides=6, res=1, cap='none')).paint(GOLD1))
    out.append(flat(np.vstack([[(0, -.075, 1.48)], E[:-1]]), [(0, i + 1, (i + 1) % 20 + 1) for i in range(20)], np.vstack([[rgb('#fff4d0')], np.tile(rgb('#ff3a30'), (20, 1))]), .92))
    return out


FAN = [-78, -52, -26, 0, 26, 52, 78]
for i in range(7):
    add = fxbone(f'pane{i}', HUB)
    for g in window(SEVEN[i]):
        add(g.move(*(HUB + A(0, .010 * abs(i - 3), 0))))
add = fxbone('hub', HUB)
add(gold(ring(.22, .032, 32, 8).rot(90, 0, 0)).move(*HUB), ball((.20, .06, .20), 22, 12).grad(WINE1, RUBY1).use('gem', 180).surface('smooth').move(*HUB),
    gold(ring(.085, .014, 24, 7).rot(90, 0, 0)).move(*(HUB + A(0, -.055, 0))), ball((.07, .035, .07), 16, 10).paint('#ffd070').use('glow:#ffc060').move(*(HUB + A(0, -.052, 0))))
add = fxbone('ripple', HUB + A(0, -.12, .85))
add(disc_ring([.62, .70, .76], ['#ffd070', '#ffffff', '#ffd070'], [.1, 1, .1]).move(*FXH['ripple'][0]), disc_ring([.92, .97, 1.01], ['#ff7050', '#ffd0a0', '#ff7050'], [.1, .8, .1]).move(*FXH['ripple'][0]))

# Entrance: ruby shards lie in a heap, rise, and join to the dragon. Each group goes to one part of him.
HOME = [A(0, -.48, 1.55), A(0, .02, .92), A(0, .95, .52), A(.95, .30, 1.85), A(-.95, .30, 1.85), A(0, .1, .35)]
for i in range(6):
    gs = []
    for j in range(8):
        a, r = TAU * (j * .381966 + i * .17), .10 + .30 * ((j * .7549 + i * .31) % 1)
        l, w_ = rs.uniform(.22, .42), rs.uniform(.055, .090)
        o = [(0, -l / 2), (w_ * .75, -l * .28), (w_, l * .05), (w_ * .45, l / 2), (-w_ * .4, l * .42), (-w_, l * .02), (-w_ * .7, -l * .36)]
        g = extrude(o, .062, .016, sharp=28).rot(rs.uniform(-60, 60), rs.uniform(-70, 70), rs.uniform(0, 360)).move(math.sin(a) * r, math.cos(a) * r, .10 + .16 * rs.rand() * (1 - r))
        g.grad(rs.choice([WINE1, RUBY0]), rs.choice([RUBY1, RUBY2, '#ff8a50']))
        gs.append(g.use('gem', 28).surface('smooth'))
    a = TAU * i / 6
    fxbone(f'shard{i}', (0, 0, .02))(join(gs))
add = fxbone('star', (0, -.1, 1.1))         # the light in which he appears
for j in range(7):
    add(petal(1.5 if j % 2 == 0 else 1.0, .34, SEVEN[j], .85).move(0, 0, .12).rot(0, 360 * j / 7, 0).move(0, -.1, 1.1))
add(disc_ring([0, .35, .8], ['#ffffff', '#fff0d0', '#ff8050'], [.95, .6, 0], 32).move(0, -.12, 1.1))

# ---------------------------------------------------------------- motion
def done(R):
    P = R.keys()
    for n in FXH:
        P.setdefault('fx_' + n, dict(scale=HIDDEN, loc=tuple(FXH[n][0] - FXH[n][1])))
    return P


IL = 90


def idle(f):
    t = TAU * f / IL
    s, s1 = math.sin(t), math.sin(t - .7) + math.sin(.7)
    p = {**BASE, 'hips': (-6 + .8 * s, 0, 0), 'loc': (0, .01, -.03 + .012 * s), 'chest': (-6 + 1.2 * s, 0, 0), 'nk': (-26 - 1.5 * s, 0, 4 + 2.0 * s1), 'top': (34 + 2 * s, 0, 8 - 9 * (1 - math.cos(t))),
         'head': (8 - 2 * s1, 0, 8 - 6 * (1 - math.cos(t))), 'L': dict(sweep=-10 + 4 * s1, lift=2.0 * s, tilt=32 + 1.5 * s, curl=8 + 4 * s1)}
    P = done(stand(**p, phase=t))
    fxkey(P, 'floor', (1 + .015 * s1, 1 + .015 * s, 1))
    return P


def attack(f):
    R = rig_att(f)
    P = done(R)
    fl = max(1 - ss_(f, 4, 14), ss_(f, 60, 72))
    if fl > .01:
        fxkey(P, 'floor', (fl, fl, 1))
    if 19 <= f <= 48:                       # the white ray falls from the sky on his raised wing
        g = pchip({19: .02, 25: 1, 43: 1, 48: .02}, f)
        fxkey(P, 'white', g, SKY_ + on_glass(R, 1, .55, .5) - HEART)
    if 23 <= f <= 46:
        fxkey(P, 'flash', pchip({23: .2, 27: 1.0, 31: .8, 34: 1.7, 40: 1.1, 46: .02}, f), on_glass(R, 1, .55, .5), Q(25, 6 * (f - 23), 0))
    for i in range(7):
        a = 28.5 + .5 * abs(i - 3)
        if a <= f <= 53:
            if f <= 44:                      # they grow out of the glass ...
                fxkey(P, f'ray{i}', pchip({a: .03, 35: .97, 36: 1}, f))
            else:                            # ... and run out into the enemy
                k_ = pchip({44: 1, 53: .02}, f)
                fxkey(P, f'ray{i}', k_, END + (OUT[i] - END) * k_)
    if 34 <= f <= 62:
        fxkey(P, 'burst', pchip({34: .15, 36: 1.15, 39: 1.0, 50: 1.08, 62: .02}, f), None, Q(0, 5 * (f - 34), 0))
    if 36 <= f <= 66:
        fxkey(P, 'rose', pchip({36: .3, 41: 1.0, 56: 1.05, 66: .02}, f), None, Q(0, 0, -3 * (f - 36)))
    return P


DL, G0, G1 = 66, 13, 50
CROUCH = dict(hips=(3, 0, 0), loc=(0, .12, -.10), chest=(5, 0, 0), nk=(-20, 0, 0), top=(-6, 0, 0), head=(20, 0, 0), tl=(6, 70))
DEF = {0: {}, 5: dict(hips=(-6, 0, 0), loc=(0, .02, .02), chest=(-8, 0, 0), nk=(-8, 0, 0), top=(-4, 0, 0), head=(2, 0, 0), jaw=8, L=dict(sweep=2, lift=12, tilt=16, curl=0)),
       12: {**CROUCH, 'jaw': 10, 'L': dict(sweep=6, lift=4, tilt=18, curl=4)},
       30: {**CROUCH, 'L': dict(sweep=7, lift=4, tilt=18, curl=4)},
       32: {**CROUCH, 'loc': (0, .20, -.15), 'hips': (6, 0, 0), 'L': dict(sweep=14, lift=0, tilt=10, curl=-2)},
       41: {**CROUCH, 'L': dict(sweep=7, lift=4, tilt=18, curl=4)}, 51: {**CROUCH, 'L': dict(sweep=6, lift=4, tilt=18, curl=4)}, 66: {}}


def defend(f):
    P = done(stand(**blend(DEF, f), phase=TAU * f / DL, amp=.8))
    fl = max(1 - ss_(f, 3, 10), ss_(f, 56, 66))
    if fl > .01:
        fxkey(P, 'floor', (fl, fl, 1))
    hit = math.exp(-max(f - 31, 0) / 4.0) * (f >= 31)
    # The panes shoot up as one, then open to both sides like a fan; at the end they close again.
    if 3 <= f <= 60:
        z = pchip({3: .02, 7: 1.06, 9: 1, 54: 1, 60: .02}, f)
        wide = pchip({7: 0, 11.5: 1.05, 13: 1, 48: 1, 55: 0}, f)
        for i, a in enumerate(FAN):
            shake = 3.0 * hit * math.sin((f - 31) * 1.7 + i * 1.3)
            fxkey(P, f'pane{i}', z * (1 + .03 * hit), None, Q(0, 0, .30 * a * wide) @ Q(-4 * hit, a * wide + shake, 0))
        fxkey(P, 'hub', z)
    if 31 <= f <= 40:
        fxkey(P, 'ripple', pchip({31: .3, 35: 1.0, 40: .02}, f))
    return P


SL_ = 60
SUM = {0: dict(hips=(16, 0, 0), loc=(0, .05, -.20), chest=(20, 0, 0), nk=(20, 0, 0), top=(30, 0, 0), head=(20, 0, 0), tl=(-10, 90), L=dict(sweep=10, lift=-10, tilt=0, fold=1, curl=14)),
       22: dict(hips=(14, 0, 0), loc=(0, .05, -.18), chest=(18, 0, 0), nk=(18, 0, 0), top=(28, 0, 0), head=(20, 0, 0), tl=(-10, 90), L=dict(sweep=10, lift=-10, tilt=0, fold=1, curl=14)),
       32: dict(hips=(-12, 0, 0), loc=(0, .04, .05), chest=(-12, 0, 0), nk=(-14, 0, 0), top=(-10, 0, 0), head=(-4, 0, 0), jaw=8, tl=(4, 50), L=dict(sweep=6, lift=10, tilt=-10, fold=.15, curl=-4)),
       38: dict(hips=(-10, 0, 0), loc=(0, .02, .0), chest=(-10, 0, 0), nk=(-26, 0, 2), top=(26, 0, 6), head=(-2, 0, 6), jaw=28, tl=(8, 50), L=dict(sweep=-2, lift=10, tilt=22, fold=0, curl=10)),
       46: dict(hips=(-8, 0, 0), loc=(0, .01, -.01), chest=(-8, 0, 0), nk=(-26, 0, 3), top=(30, 0, 8), head=(2, 0, 8), jaw=20, tl=(6, 56), L=dict(sweep=-6, lift=5, tilt=28, fold=0, curl=9)),
       60: {}}


def summon(f):
    if f == SL_:
        return idle(0)
    R = stand(**blend(SUM, f), phase=TAU * f / SL_, amp=math.sin(np.pi * f / SL_))
    k = pchip({0: HIDDEN, 16: HIDDEN, 25: 1.0, 60: 1}, f)
    if k < .999:                             # he grows out of the light, standing on the ground
        h = m.bones['hips'][0]
        P0 = R.loc['hips'] + h
        R.set('hips', loc=P0 * A(k, k, k) - h, scale=max(k, HIDDEN))
    P = done(R)
    for i in range(6):                       # the heap stirs, whirls up and flies together
        if f <= 25:
            u = ss_(f, 7 + .6 * i, 21)
            a = TAU * i / 6 + 5.2 * u * u
            r0 = .30 if i else 0
            lo = A(math.sin(TAU * i / 6) * r0, math.cos(TAU * i / 6) * r0, .02 + (.14 if i == 0 else 0))
            up = A(math.sin(a) * .75 * math.sin(np.pi * u), math.cos(a) * .75 * math.sin(np.pi * u), .35 * math.sin(np.pi * u))
            stir = .03 * math.sin(f * 1.9 + i) * ss_(f, 2, 7) * (1 - u)
            k = pchip({0: 1.0, 20: 1.05, 25: .02}, f)
            fxkey(P, f'shard{i}', k, lo * (1 - u) + HOME[i] * u + up + A(0, 0, max(stir, 0)), Q(140 * u * (1 if i % 2 else -1), 60 * u, 300 * u))
    if 17 <= f <= 33:
        fxkey(P, 'star', pchip({17: .1, 23: 1.25, 27: 1.0, 33: .02}, f), None, Q(0, 5 * (f - 17), 0))
    fl = ss_(f, 28, 42)
    if fl > .01:
        fxkey(P, 'floor', (fl, fl, 1))
    return P


every = lambda fn, L: {f: fn(f) for f in range(0, L + 1)}
m.clip('idle', IL, every(idle, IL), loop=True)
m.clip('summon', SL_, every(summon, SL_))
m.clip('attack', AL, every(attack, AL), hit=HIT)
m.clip('defend', DL, every(defend, DL), guard=(G0, G1))

if __name__ == '__main__':
    if os.environ.get('TRIS'):
        tally = {}
        for g in m.parts:
            k = (list(g.w[1])[0] if g.w[0] != 'rigid' else g.w[1][0], g.mat.split(':')[0])
            tally[k] = tally.get(k, 0) + sum(len(q) - 2 for q in g.f)
            if np.isnan(g.v).any():
                print('NAN', k, len(g.v))
        print(sum(tally.values()), sorted(((n, *k) for k, n in tally.items()), reverse=True)[:26])
        sys.exit()
    m.finish(ao=0 if os.environ.get('FAST') else .4, ao_tint='#7a2030', ao_dist=.3, soft=1, card=dict(clip='summon', frame=47, yaw=30, pitch=5, zoom=1.34, shift=(.02, .02)))

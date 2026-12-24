"""Maelstra, Abyssal Leviathan: a rearing, coiled sea serpent.

The whole body hangs on one long spine curve that runs from the tail tip, round the ground coil and up to the skull.
Everything on the body (hide, scales, belly scutes, sail, light organs) is placed by its distance `s` along that curve,
and skinned by the same distance, so neighbouring loops of the coil can never pull on each other.
The head is two sculpted skins (skull and jaw), each a table of cross-sections plus a relief function; everything that
sits on them (scales, teeth, lids) asks the same skins for its place.

Written in handy units: the finished monster is K times this size.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

K = .82


class Serpent(Monster):
    """Monster with one more kind of skinning: ('custom', names, matrix of vertices x names)."""

    def _weights(s, g):
        if g.w[0] == 'custom':
            w = g.w[2]
            if w.shape[1] > 4:                      # game engines read four bones a vertex: keep the strongest
                w = np.where(w >= np.sort(w, axis=1)[:, -4:-3], w, 0)
            w = np.where(w < .01, 0, w)
            w = w / w.sum(1, keepdims=True)
            return {n: w[:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)

    def finish(s, **kw):
        for g in s.parts:
            g.v = g.v * K
        s.bones = {n: (h * K, t * K, p) for n, (h, t, p) in s.bones.items()}
        bake = forge._bake_ao

        def kinder(ob, *a):
            """Baked shade, but thin fins keep most of their own colour: light shines through them."""
            c = ob.data.color_attributes['Color']
            old, new, thin = np.empty(len(c.data) * 4, np.float32), np.empty(len(c.data) * 4, np.float32), np.zeros(len(c.data), bool)
            c.data.foreach_get('color', old)
            bake(ob, *a)
            c.data.foreach_get('color', new)
            for p in ob.data.polygons:
                if ob.data.materials[p.material_index].name.startswith(('skin|membrane', 'skin|smooth')):
                    thin[list(p.vertices)] = True
            old, new = old.reshape(-1, 4), new.reshape(-1, 4)
            new[thin] = new[thin] * .25 + old[thin] * .75
            c.data.foreach_set('color', new.ravel())
        forge._bake_ao = kinder
        super().finish(**kw)


m = Serpent('maelstra', 'Maelstra, Abyssal Leviathan', attribute='WATER', type='Sea Serpent', level=7, deck='Fish', range='ranged',
            atk=2500, defense=2400, accent='#2fe6e0',
            lore='The tide does not turn by the moon, sailors say, but by the slow breathing of Maelstra. '
                 'She opens her crown of fins only twice for any ship: first as a sunrise, then as a grave.')

NAVY, DEEP, TEAL, AQUA, PALE = '#12295e', '#0a1536', '#138a9c', '#3fd0c4', '#d9f7ec'
CORAL, PINK, VIOLET, PLUM = '#ff5f7c', '#ff9fb0', '#6b34c4', '#33145f'
NACRE_D, IVORY, GOLD, FLESH = '#a78fcb', '#fff4dc', '#ffcf6b', '#b3264f'
GLOW, CORE = '#22e9f2', '#c4ffff'
rs_ = np.random.RandomState(7)
col3 = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)


def mix(a, b, t):
    """Like the kit's mix, but either colour may also be an array with one colour per vertex."""
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return col3(a) * (1 - t) + col3(b) * t


unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
bell = lambda x, c, w: np.exp(-((np.asarray(x, float) - c) / w) ** 2)
band = lambda x, a, b, soft: smoothstep(x, a - soft, a) * (1 - smoothstep(x, b, b + soft))


# ---------------------------------------------------------------- the spine curve
# x, y, z, radius sideways, radius up, dorsal hint. From the tail tip to the skull.
def _o(x, y, k=.28):  # on the ground: back up, tipped a little inwards so that the pale belly edge shows outside
    r = math.hypot(x, y)
    return (-k * x / r, -k * y / r, 1)


CTRL = [
    (1.50, 1.22, 1.72, .045, .05, (.35, 1, .1)),
    (1.64, 1.16, 1.32, .075, .08, (.4, 1, .1)),
    (1.66, 1.00, .90, .105, .11, (.6, .9, .3)),
    (1.55, .74, .50, .135, .14, (.5, .5, .8)),
    (1.38, .36, .22, .165, .17, _o(1.3, .4)),
    (1.16, -.12, .18, .195, .195, _o(1.1, -.1)),
    (.85, -.60, .21, .225, .22, _o(.85, -.6)),
    (.36, -.95, .245, .255, .245, _o(.36, -.95)),
    (-.24, -1.02, .27, .28, .27, _o(-.24, -1)),
    (-.76, -.74, .295, .305, .295, _o(-.76, -.74)),
    (-1.03, -.22, .315, .325, .315, _o(-1, -.2)),
    (-.98, .36, .33, .335, .325, _o(-.95, .35)),
    (-.62, .82, .36, .34, .33, _o(-.6, .8, .2)),
    (-.05, .98, .46, .34, .325, (0, 0, 1)),
    (.42, .74, .63, .33, .315, (0, .1, 1)),
    (.52, .28, .87, .32, .30, (.1, .4, 1)),
    (.33, -.08, 1.15, .325, .29, (.1, .8, .6)),
    (.08, -.24, 1.44, .375, .30, (0, 1, .2)),
    (.0, -.05, 1.78, .345, .275, (0, 1, 0)),
    (.0, .17, 2.08, .260, .24, (0, 1, .15)),
    (.0, .20, 2.40, .220, .22, (0, 1, .3)),
    (.0, .00, 2.64, .20, .20, (0, .7, .8)),
]


def _smooth(a, sig):
    k = np.arange(-4 * sig, 4 * sig + 1)
    w = np.exp(-.5 * (k / sig) ** 2)
    n = len(k) // 2
    pad = np.vstack([2 * a[0] - a[n:0:-1], a, 2 * a[-1] - a[-2:-n - 2:-1]])
    return np.stack([np.convolve(pad[:, i], w / w.sum(), 'valid') for i in range(a.shape[1])], 1)


class Curve:
    """The spine as arrays over arc length s, with frames: T towards the head, N the back, B the creature's left."""

    def __init__(c, ctrl, ds=.02):
        raw = spline(np.array([(*q[:5], *q[5]) for q in ctrl], float), 24)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(raw[:, :3], axis=0), axis=1))])
        g = np.linspace(0, d[-1], int(d[-1] / ds) + 1)
        a = _smooth(np.stack([np.interp(g, d, raw[:, i]) for i in range(8)], 1), 6)
        c.P = a[:, :3]
        c.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c.P, axis=0), axis=1))])
        c.L = c.s[-1]
        c.R = a[:, 3:5]
        c.T = unit(np.gradient(c.P, axis=0))
        c.N = unit(a[:, 5:] - c.T * np.sum(a[:, 5:] * c.T, 1, keepdims=True))
        c.B = np.cross(c.N, c.T)

    def at(c, name, s):
        a = getattr(c, name)
        v = np.stack([np.interp(s, c.s, a[:, i]) for i in range(a.shape[1])], -1)
        return unit(v) if name in 'TNB' else v

    def skin(c, s, a, off=0.0):
        """Points on the hide at arc s and angle a (degrees, 90 = back, -90 = belly) and their outward normals."""
        s, a = np.broadcast_arrays(np.asarray(s, float), np.radians(np.asarray(a, float)))
        ca, sa = np.cos(a), np.sin(a)
        r, P, N, B = c.at('R', s), c.at('P', s), c.at('N', s), c.at('B', s)
        k = 1 + .07 * np.maximum(sa, 0) ** 6 - .09 * np.maximum(-sa, 0) ** 4 + .05 * np.abs(np.sin(2 * a)) ** 2
        n = unit(B * (ca / r[..., 0])[..., None] + N * (sa / r[..., 1])[..., None])
        p = P + B * (ca * r[..., 0] * k)[..., None] + N * (sa * r[..., 1] * k)[..., None]
        return p + n * np.asarray(off)[..., None], n


C = Curve(CTRL)
near = lambda x, y, z: C.s[np.argmin(np.linalg.norm(C.P - (x, y, z), axis=1))]
S_TAIL = near(1.38, .36, .22)       # where the tail leaves the ground
S_RISE = near(-.05, .98, .46)       # where the body starts to climb
S_ARM = near(.03, -.15, 1.62)       # the shoulders

# ---------------------------------------------------------------- skeleton
NT, NC, NN = 6, 11, 11
m.bone('root', (0, 0, 0), (0, 0, .25))
EDGE = np.concatenate([np.linspace(0, S_TAIL, NT + 1)[:-1], np.linspace(S_TAIL, S_RISE, NC + 1)[:-1],
                       np.linspace(S_RISE, C.L, NN + 1)])
J = C.at('P', EDGE)
SPINE = [f'tail{i}' for i in range(NT, 0, -1)] + [f'coil{i + 1}' for i in range(NC)] + [f'neck{i + 1}' for i in range(NN)]
# Coil bones all hang on the root: the ground loop stays put whatever the rest does.
for i in range(NC):
    m.bone(f'coil{i + 1}', J[NT + i], J[NT + i + 1], 'root')
# Tail bones run outwards from the coil to the fluke; neck bones run up to the skull.
for i in range(NT):
    m.bone(f'tail{i + 1}', J[NT - i], J[NT - i - 1], f'tail{i}' if i else 'coil1')
for i in range(NN):
    m.bone(f'neck{i + 1}', J[NT + NC + i], J[NT + NC + i + 1], f'neck{i}' if i else 'root')
NECK = [f'neck{i + 1}' for i in range(NN)]
CHAIN = SPINE + ['head']
SHOULDER = NECK[np.searchsorted(EDGE, S_ARM) - NT - NC - 1]


def spine_w(s):
    """Quadratic B-spline weights along the chain: three neighbouring bones at most, never another loop."""
    s = np.asarray(s, float).ravel()
    k = np.interp(s, EDGE, np.arange(len(EDGE))) - .5   # bone i is centred on k = i
    w = np.zeros((len(s), len(CHAIN)))
    for i in range(len(CHAIN)):
        d = np.abs(k - i)
        w[:, i] = np.where(d < .5, .75 - d * d, np.where(d < 1.5, .5 * (1.5 - d) ** 2, 0))
    w[:, 0] += np.maximum(1 - w.sum(1), 0) * (k < 1)
    return w / w.sum(1, keepdims=True)


def on_spine(g, s):
    w = spine_w(np.broadcast_to(s, (len(g.v),)))
    use = np.nonzero(w.max(0) > 0)[0]
    g.w = ('custom', [CHAIN[i] for i in use], w[:, use])
    return g


# Head space: skull joint at the origin, facing -Y, level; hs() and hp() put it on the end of the neck.
HS, PITCH, HEAD = 1.2, 16, C.P[-1] + np.array([0, .02, .0])
_hr = np.array(Euler((math.radians(PITCH), 0, 0)).to_matrix())
hp = lambda p: (np.asarray(p, float) * HS) @ _hr.T + HEAD
hs = lambda g: g.scale(HS).rot(PITCH).move(*HEAD)

m.bone('head', hp((0, 0, 0)), hp((0, -.5, .05)), NECK[-1])
HINGE = np.array((0, .05, -.09))
JAW0 = 15   # the jaw is modelled shut and hangs this far open at rest
_jr = np.array(Euler((math.radians(JAW0), 0, 0)).to_matrix())
jp = lambda p: (np.asarray(p, float) - HINGE) @ _jr.T + HINGE
jaw_g = lambda g: g.warp(jp)
m.bone('jaw', hp(HINGE), hp(jp((0, -.78, -.12))), 'head')
TONG = [(0, .02, -.14), (0, -.18, -.112), (0, -.36, -.115), (0, -.54, -.090)]
m.chain('tongue', [hp(jp(q)) for q in TONG], 'jaw')

# Frill: one centre rib and five a side, two bones each; in between them ribs that share two neighbours.
FC = np.array((0, .13, -.01))
RIBS = [(90, .74), (66, .80), (40, .93), (14, .97), (-12, .90), (-38, .74)]     # angle above the horizontal, length
BACK = 34


def rib_path(ang, length, back=BACK, n=15):
    a, b = math.radians(ang), math.radians(back)
    rad = np.array((math.cos(a), 0, math.sin(a)))
    t = np.linspace(0, 1, n)[:, None]
    hook = np.maximum(t - .90, 0) ** 1.5 * 2.2      # the tip hooks forwards
    return FC + rad * (.17, 0, .17) + length * (rad * (math.cos(b) * t + .10 * t ** 2 - hook * .15)
                                                + np.array((0, 1, 0)) * (math.sin(b) * t - .22 * t ** 2 - hook))


FRILL = []
for i, (a, l) in enumerate(RIBS):
    p = hp(rib_path(a, l))
    FRILL.append(m.chain(f'frill{i}_', [p[0], p[6], p[-1]], 'head', '.L' if i else ''))

# Fore-fins
ARM = [np.array(q, float) for q in ((.28, -.15, 1.66), (.68, -.04, 1.40), (1.04, -.36, 1.50))]
m.chain('arm', ARM, SHOULDER, '.L')
W = ARM[2]
m.bone('hand.L', W, W + (.1, -.06, .12), 'arm2.L')
FING = [np.array(q, float) for q in ((.02, -.10, .92), (.44, -.02, .94), (.82, .06, .60), (.92, .12, .10), (.66, .14, -.38))]


def finger(q, n=15):
    """Bent at the knuckle, straight to the tip, with the last bit hooked forwards."""
    t = np.linspace(0, 1, n)[:, None]
    return W + q * t + np.array((.05, .13, 0)) * np.minimum(t / .4, (1 - t) / .6) + np.array((0, -.55, 0)) * np.maximum(t - .8, 0) ** 1.4


FJ = 6   # sample of the finger path that is the knuckle
for i, q in enumerate(FING):
    p = finger(q)
    m.chain(f'fin{i + 1}_', [p[0], p[FJ], p[-1]], 'hand.L', '.L')

# Barbels: a long pair from the snout, a short pair from the corners of the mouth
BARB = spline([(.09, -.75, -.03), (.19, -.87, .00), (.33, -.86, -.11), (.45, -.70, -.27), (.55, -.45, -.40), (.68, -.21, -.44), (.84, -.05, -.34), (.95, .02, -.18)], 3)
BARB2 = jp(spline([(.105, -.70, -.13), (.17, -.74, -.22), (.23, -.68, -.33), (.28, -.55, -.42), (.36, -.42, -.44)], 3))
m.chain('barb', hp(BARB[[0, 4, 9, 14, 21]]), 'head', '.L')
m.chain('whisk', hp(BARB2[[0, 5, 12]]), 'jaw', '.L')

# Fluke at the tail tip
TIP, TD = C.P[0], -C.T[0]
TS = unit(np.cross(TD, (.25, -1, 0)))
for n, q in (('flukeA', TS), ('flukeB', -TS)):
    d = unit(TD + q * 1.1)
    m.chain(n, [TIP, TIP + d * .38, TIP + d * .8], f'tail{NT}')

# The sail leans on its own bones, one for each neck bone it stands on
SAILB = range(2, 10)
for i in SAILB:
    q, nr = C.skin((EDGE[NT + NC + i] + EDGE[NT + NC + i + 1]) / 2, 90)
    m.bone(f'sail{i + 1}', q, q + nr * .4, f'neck{i + 1}')

# ---------------------------------------------------------------- the head as two sculpted skins
#        y     top   roof          brow          socket       cheek         lip            gum           palate
SKULL = [(.34, .02, (.05, .015), (.09, -.01), (.11, -.04), (.11, -.08), (.09, -.13), (.06, -.14), -.14),
         (.30, .09, (.07, .085), (.12, .05), (.145, .00), (.155, -.05), (.13, -.13), (.09, -.14), -.14),
         (.24, .14, (.08, .135), (.14, .09), (.17, .03), (.185, -.03), (.15, -.12), (.10, -.13), -.13),
         (.08, .21, (.10, .20), (.18, .15), (.21, .08), (.255, .00), (.215, -.10), (.16, -.10), -.10),
         (-.08, .235, (.10, .23), (.20, .175), (.20, .10), (.262, .01), (.23, -.085), (.18, -.07), -.05),
         (-.225, .200, (.095, .195), (.200, .155), (.172, .09), (.240, .012), (.215, -.068), (.17, -.050), -.03),
         (-.335, .145, (.068, .143), (.122, .112), (.100, .068), (.158, .010), (.168, -.055), (.137, -.035), -.02),
         (-.46, .100, (.046, .098), (.082, .072), (.088, .042), (.122, -.002), (.130, -.045), (.105, -.030), -.015),
         (-.60, .078, (.038, .076), (.068, .055), (.076, .028), (.098, -.006), (.106, -.046), (.082, -.034), -.018),
         (-.73, .098, (.040, .092), (.078, .062), (.080, .022), (.094, -.016), (.098, -.058), (.07, -.046), -.03),
         (-.83, .070, (.030, .062), (.056, .036), (.062, .00), (.068, -.035), (.064, -.086), (.045, -.07), -.055),
         (-.91, -.035, (.012, -.040), (.020, -.050), (.024, -.065), (.024, -.085), (.022, -.125), (.012, -.12), -.12)]
#        y    floor  rim in          rim out         side          corner       bottom
JAW = [(.12, -.15, (.15, -.13), (.19, -.13), (.20, -.17), (.12, -.235), -.245),
       (-.08, -.16, (.17, -.10), (.215, -.10), (.215, -.165), (.12, -.225), -.235),
       (-.25, -.14, (.15, -.085), (.19, -.085), (.19, -.145), (.10, -.195), -.205),
       (-.42, -.12, (.105, -.070), (.140, -.070), (.143, -.120), (.075, -.160), -.172),
       (-.58, -.11, (.080, -.062), (.110, -.062), (.115, -.107), (.065, -.145), -.158),
       (-.74, -.11, (.070, -.062), (.100, -.062), (.108, -.118), (.070, -.175), -.200),
       (-.86, -.10, (.052, -.050), (.078, -.045), (.084, -.105), (.054, -.170), -.190),
       (-.93, -.07, (.016, -.045), (.028, -.040), (.032, -.075), (.020, -.115), -.125)]


class Skin:
    """A left-right symmetric solid lofted through half outlines, with sculpted relief.
    Places on it are (y, u): u counts along the half outline from the top (0) to the bottom, negative on the right."""

    def __init__(s, tab, relief):
        rows = [[(0, p) if np.isscalar(p) else p for p in q[1:]] for q in tab]
        s.n, s.relief = len(rows[0]) - 1, relief
        A = np.array([[(x, q[0], z) for x, z in h] + [(-x, q[0], z) for x, z in h[-2:0:-1]] for q, h in zip(tab, rows)])
        s.S, s.P = A.shape[:2]
        s.A = np.concatenate([2 * A[:1] - A[1:2], A, 2 * A[-1:] - A[-2:-1]])
        s.vs = np.linspace(0, s.S - 1, 3000)
        s.ys = np.minimum.accumulate(s._raw(s.vs, np.zeros(3000))[:, 1])

    def _raw(s, v, u):
        cr = lambda t: np.stack([-t + 2 * t ** 2 - t ** 3, 2 - 5 * t ** 2 + 3 * t ** 3, t + 4 * t ** 2 - 3 * t ** 3, -t ** 2 + t ** 3], -1) * .5
        i = np.clip(np.floor(v), 0, s.S - 2).astype(int)
        j = np.floor(u).astype(int)
        a, b, p = cr(v - i), cr(u - j), 0
        for x in range(4):
            for y in range(4):
                p = p + (a[..., x] * b[..., y])[..., None] * s.A[i + x, (j + y - 1) % s.P]
        return p

    def _v(s, y):
        return np.interp(-np.asarray(y, float), -s.ys, s.vs)

    def _normal(s, fn, y, u):
        dv, du = .02, .04
        v = s._v(y)
        n = np.cross(fn(v, u + du) - fn(v, u - du), fn(np.minimum(v + dv, s.S - 1), u) - fn(np.maximum(v - dv, 0), u))
        return unit(-n)

    def at(s, y, u, off=0.0):
        """Relief included. -> points, normals."""
        y, u = np.broadcast_arrays(np.asarray(y, float), np.asarray(u, float))

        def full(v, u):
            p = s._raw(v, u)
            yy = p[..., 1]
            return p + s._normal(s._raw, yy, u) * s.relief(yy, np.abs(u))[..., None]
        p, n = full(s._v(y), u), s._normal(full, y, u)
        return p + n * np.asarray(off, float)[..., None], n

    def mesh(s, ys, us):
        U = np.concatenate([us, -us[-2:0:-1]])
        Y, UU = np.meshgrid(ys, U, indexing='ij')
        p, _ = s.at(Y, UU)
        g = forge._stitch(list(p), True, 180)
        y = np.concatenate([Y.ravel(), [ys[0], ys[-1]]])
        u = np.concatenate([UU.ravel(), [0, 0]])
        return g, y, np.abs(u)

    def parts(s, g, inside):
        """Split by a vertex mask into the outer hide and the wet lining of the mouth, each with its own surface."""
        inside = np.append(inside, False)
        a, b = g.copy(), g.copy()
        a.f = [q for q in g.f if not inside[list(q)].all()]
        b.f = [q for q in g.f if inside[list(q)].all()]
        return a.surface('scales', .42, .8), b.surface('hide', .55, .7)


EYE = (-.288, 3.02)         # where the eye sits on the skull
NOSTRIL = (-.815, 3.0)


def skull_relief(y, u):
    r = np.hypot((y - EYE[0]) / .088, (u - EYE[1]) / .62)
    d = -.030 * np.exp(-r ** 2 * .9) + .009 * bell(r, 1.45, .28)
    d += .0030 * np.cos((r - 1.35) * 2 * math.pi / .36) * band(r, 1.55, 2.5, .3)                    # creases round the eye
    d += .015 * bell(u, 1.9, .42) * band(y, -.20, .04, .10)                                          # brow
    d += .019 * bell(u, 4.05, .40) * band(y, -.34, .08, .10)                                          # cheekbone
    d -= .014 * bell(u, 4.62, .20) * band(y, -.30, .04, .08)
    d += .012 * bell(y, -.03, .10) * bell(u, 2.8, .5)                                                # temple
    n = np.hypot((y - NOSTRIL[0]) / .032, (u - NOSTRIL[1]) / .60)
    d += .013 * bell(n, 1.15, .38) - .022 * np.exp(-n ** 2 * 1.5)
    d -= .007 * bell(u, 3.0, .28) * band(y, -.72, -.42, .06)                                         # trough from eye to nostril
    d += .012 * bell(u, 5.0, .28) * band(y, -.86, .04, .05) - .008 * bell(u, 4.50, .14) * band(y, -.84, .02, .05)   # lip
    d += .0042 * np.sin((y + .035 * u) * 2 * math.pi / .046) * band(u, 3.3, 4.3, .4) * band(y, -.70, -.38, .06)     # snarl
    d += .008 * np.abs(np.sin(y * math.pi / .056)) * bell(u, 5.75, .35) * band(y, -.84, .0, .04)      # gums
    d += .007 * np.sin(y * 2 * math.pi / .060) * band(u, 6.25, 8, .2) * band(y, -.80, .0, .04)        # palate
    return d


def jaw_relief(y, u):
    d = .010 * bell(u, 2.05, .30) * band(y, -.90, .06, .05) - .008 * bell(u, 2.55, .15) * band(y, -.88, .04, .05)
    d += .008 * np.abs(np.sin(y * math.pi / .056)) * bell(u, 1.35, .35) * band(y, -.88, .0, .04)
    d += .010 * bell(u, 4.0, .30) * band(y, -.80, .06, .08)
    d += .0040 * np.sin((y - .03 * u) * 2 * math.pi / .050) * band(u, 2.8, 3.6, .3) * band(y, -.74, -.50, .05)
    d += .0045 * np.sin(y * 2 * math.pi / .062) * band(u, 4.4, 6, .3) * band(y, -.70, .10, .05)
    return d


SK, JW = Skin(SKULL, skull_relief), Skin(JAW, jaw_relief)

# Eye frame, in head space: centre, look direction, A along the eye (towards the back), B up
_p, _n = SK.at(np.array(EYE[0]), np.array(EYE[1]))
EL = unit(_n * .65 + np.array((.04, -.80, .12)))
EA = unit(np.array((.30, 1, .34)) - EL * EL.dot((.30, 1, .34)))
EB = np.cross(EL, EA) * (1 if np.cross(EL, EA)[2] > 0 else -1)
ER = np.array((.084, .068, .060))        # half length, half height, depth of the eyeball
EC = _p + _n * .026 - EL * .014
m.bone('lid.L', hp(EC), hp(EC + EL * .08), 'head')
m.mirror_bones()

# ---------------------------------------------------------------- small makers


def merge(items, mat='skin', sharp=40):
    """Many small (verts, faces, colours) pieces -> one Geo."""
    v, f, c, n = [], [], [], 0
    for a, q, k in items:
        v.append(a)
        f += [tuple(i + n for i in x) for x in q]
        c.append(k)
        n += len(a)
    c = np.vstack(c)
    return Geo(np.vstack(v), f, np.hstack([np.clip(c, 0, 1), np.ones((len(c), 1))]), mat, sharp)


def count(items):
    return np.concatenate([np.full(len(a), i) for i, (a, _, _) in enumerate(items)])


def flake(q, d, nr, w, l, c0, c1, lift=.28):
    """Small scale: an open, ridged diamond, so it gets facets but no ink outline of its own."""
    d = unit(d - nr * nr.dot(d))
    e = np.cross(d, nr)
    v = np.array([q, q - e * w + d * l * .45 + nr * lift * .3 * l, q + e * w + d * l * .45 + nr * lift * .3 * l,
                  q + d * l + nr * lift * l, q + d * l * .5 + nr * (lift * .5 * l + .13 * w)])
    a, b = col3(c0), col3(c1)
    return v, [(0, 2, 4), (2, 3, 4), (3, 1, 4), (1, 0, 4)], np.array([a * .35, a * .6, a * .6, a * .3 + b * .7, b])


def kite(q, d, nr, w, l, c0, c1, tilt=.2, wear=0.0, broken=0.0, lite=False):
    """Large scale: closed, ridged, with a shoulder; wear pales its edges, broken takes the tip off."""
    d = unit(d - nr * nr.dot(d))
    e = np.cross(d, nr)
    P = lambda x, t, h: q + e * x * w + d * t * l + nr * (.004 + tilt * t * l + h)
    r = .16 * w + .008
    v = np.array([P(-.62, 0, 0), P(.62, 0, 0), P(-1, .42, 0), P(1, .42, 0), P(-.70, .74, 0), P(.70, .74, 0),
                  P(.35 * (broken > 0), 1 - broken, 0), P(0, 0, r * .8), P(0, .45, r * 1.15), P(0, .78, r * .8)])
    f = [(0, 7, 8, 2), (7, 1, 3, 8), (2, 8, 9, 4), (8, 3, 5, 9), (4, 9, 6), (9, 5, 6), (1, 0, 2, 3), (3, 2, 4, 5), (5, 4, 6)]
    a, b = col3(c0), col3(c1)
    if lite:                                    # fewer faces, for places that are never seen up close
        v = v[[0, 1, 2, 3, 6, 7, 8]]
        return v, [(0, 5, 6, 2), (5, 1, 3, 6), (2, 6, 4), (6, 3, 4), (1, 0, 2, 3), (3, 2, 4)], np.array([a * .45, a * .45, a * .8, a * .8, b, a * .6, a * .4 + b * .6])
    ed = lambda c: c * (1 - wear) + rgb('#cfe6ea') * wear
    c = np.array([a * .45, a * .45, ed(a * .8), ed(a * .8), ed(a * .6 + b * .3), ed(a * .6 + b * .3), ed(b), a * .6, a * .5 + b * .5, a * .15 + b * .9])
    return v, f, c


def cone(b, p1, p2, r, c0='#d9a871', c1=IVORY, sides=5):
    """Curved tooth or small claw through three points."""
    t = unit(p2 - b)
    x = unit(np.cross(t, (0, 1, .01)))
    y = np.cross(t, x)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rg = lambda c, q: c + np.outer(np.cos(a) * q, x) + np.outer(np.sin(a) * q, y)
    mid = b * .45 + p1 * .55
    v = np.vstack([rg(b, r), rg(mid, r * .85), rg(p1 * .7 + p2 * .3, r * .50), [p2]])
    f = [(k * sides + q, k * sides + (q + 1) % sides, (k + 1) * sides + (q + 1) % sides, (k + 1) * sides + q) for k in range(2) for q in range(sides)]
    f += [(2 * sides + q, 2 * sides + (q + 1) % sides, 3 * sides) for q in range(sides)]
    return v, f, np.vstack([np.tile(rgb(c0), (sides, 1)), np.tile(rgb(c1), (2 * sides, 1)), [rgb('#ffffff')]])


def sheet(P, thick=.012):
    """Thin closed skin over a grid of points [n, k, 3]. Vertices: the front grid, then the back grid."""
    n, k = P.shape[:2]
    g = Geo(P.reshape(-1, 3), [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)
                               for i in range(n - 1) for j in range(k - 1)])
    nn = g.normals() * thick / 2
    q, f = n * k, list(g.f)
    f += [tuple(i + q for i in x[::-1]) for x in g.f]
    rim = [j for j in range(k)] + [i * k + k - 1 for i in range(1, n)] + [(n - 1) * k + j for j in range(k - 2, -1, -1)] \
        + [i * k for i in range(n - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        f.append((b, a, a + q, b + q))
    return Geo(np.vstack([g.v + nn, g.v - nn]), f, sharp=180)


def shell(outline, thick=.02, bulge=.04, rings=6, res=1, hot='#ffffff', cold=NACRE_D, spike=0.0, seed=0):
    """Nacre armour plate: raised rim, engraved groove inside it, growth lines, chips. Outline as for plate()."""
    o = np.asarray(outline, float)
    o = spline(np.vstack([o, o[:1]]), res)[:-1] if res > 1 else o
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)
    rr = np.random.RandomState(seed + 11)
    chip = 1 - .10 * (rr.rand(k) < .16)
    lay, cc = [], []
    pearl = mix(mix('#cfe9f2', '#f7d5e4', .5 + .5 * np.sin(np.arange(k) * 2 * math.pi / k * 2 + seed)), hot, .45)

    def add(t, y, col):
        q = c + (o - c) * (t * (chip if t > .8 else np.ones(k)))[:, None]
        lay.append(np.stack([q[:, 0], np.full(k, y), q[:, 1]], 1))
        cc.append(col)
    add(.92, thick / 2, mix(cold, PLUM, np.full(k, .5)))
    add(1.0, 0, mix(cold, PLUM, np.full(k, .35)))
    add(.96, -thick * .75, pearl)
    add(.86, -thick * .85, pearl)
    add(.81, -thick * .30, mix(cold, PLUM, np.full(k, .45)))
    for i in range(rings - 4):
        t = .74 * (1 - i / (rings - 3.6))
        add(t, -thick * .5 - bulge * (1 - t ** 2), mix(pearl, cold, np.full(k, .28 * (i % 2) + .25 * t)))
    top = np.array([[c[0], -thick * .5 - bulge * (1 + spike), c[1]]])
    g = forge._stitch([*lay, top], False, 40)
    g.col[:, :3] = np.vstack([*cc, [rgb(hot)]])
    return g.use('bone').surface('smooth', 1, .5)


def dense(tag, pts, r, n, sides, bumps=0, bump=.08, c0=NACRE_D, c1=IVORY, dark=PLUM, chips=0, cap='flat', seed=0, sharp=50, up=(0, 0, 1)):
    """A long horn, ray or spine with growth rings: smooth path, n samples, `bumps` saw-tooth rings that fade to the tip.
    -> Geo, and u = 0..1 along the length for every vertex."""
    p = spline(pts, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.linspace(0, 1, n)
    p = np.stack([np.interp(t * d[-1], d, p[:, k]) for k in range(3)], 1)
    rad = np.interp(t, np.linspace(0, 1, len(r)), r)
    saw = (t * bumps) % 1.0 if bumps else 0 * t
    q = rad * (1 + bump * (saw - .5) * (1 - t) ** .5 if bumps else 1)
    q[-1] = 0 if r[-1] == 0 else q[-1]
    g = tube(p, q, sides=sides, res=1, cap=cap, sharp=sharp, up=up)
    m_ = sides * (n - 1) + (1 if q[-1] == 0 else sides)
    u = np.concatenate([np.repeat(t[:-1], sides), np.full(m_ - sides * (n - 1), 1.0), np.zeros(max(len(g.v) - m_, 0))])[:len(g.v)]
    sw = np.interp(u, t, saw)
    c = mix(c0, c1, smoothstep(u, .05, .75))
    if bumps:
        c = mix(c, dark, bell(sw, 0, .22) * .65 * (1 - .6 * u))
    rr = np.random.RandomState(seed)
    if chips:
        nn = g.normals()
        for _ in range(chips):
            k = rr.randint(sides * 2, max(sides * (n - 3), sides * 2 + 1))
            w = np.exp(-(np.linalg.norm(g.v - g.v[k], axis=1) / (rad[0] * .55)) ** 2)
            g.v -= nn * (w * rad[0] * .30)[:, None]
            c = mix(c, '#6d5a86', w * .8)
    g.col[:, :3] = c
    return g.use('bone'), u


def goldband(o, d, r, gems=5, sq=(1, 1), w=.020, gem=GLOW):
    """Engraved gold ring with set stones, around direction d at o."""
    sec = [(-.008, -w), (.004, -w), (.012, -w * .72), (.004, -w * .5), (.006, 0), (.004, w * .5), (.012, w * .72), (.004, w), (-.008, w)]
    g = ring(r, 0, 13, section=sec, sharp=35).scale(sq[0], sq[1], 1)
    h = np.abs(g.v[:, 2]) / w
    g.col[:, :3] = mix(mix('#ffe08a', '#b8742a', bell(h, .5, .16)), '#fff3c4', bell(h, .72, .1))
    out = [g.use('metal').surface('engraved', .22, .5)]
    for i in range(gems):
        a = 2 * math.pi * i / gems + .3
        n = np.array((math.cos(a), math.sin(a), 0))
        s = ball((w * .62, w * .55, w * .62), 5, 3, sharp=20).move(0, 0, 0)
        s.aim(np.array((n[0] * r * sq[0], n[1] * r * sq[1], 0)) + n * .008, (0, 0, 1), n)
        s.grad(CORE, gem, 'z').use('glow:' + gem)
        out.append(s)
    return [q.aim(o, d, (0, 1, .1)) for q in out]


def barnacle(r=.03, seed=0):
    """Little volcano with a dark mouth, growing along +Z."""
    rr = np.random.RandomState(seed)
    a = np.linspace(0, 2 * np.pi, 7, endpoint=False)
    k = 1 + rr.uniform(-.16, .16, 7)
    lay = [np.stack([np.cos(a) * r * q * k, np.sin(a) * r * q * k, np.full(7, z * r)], 1) for q, z in ((1.25, -.3), (.95, .45), (.58, .95), (.32, .55))]
    g = forge._stitch([*lay, np.array([[0, 0, .3 * r]])], False, 30)
    g.col[:, :3] = np.repeat(np.array([rgb('#5d5470'), rgb('#cfc3b4'), rgb('#fff6e2'), rgb('#2a2038'), rgb('#1c1430')]), [7, 7, 7, 7, 1], 0)
    return g.use('bone').surface('rock', .25, .4)


class Fan:
    """Skin stretched over ribs. Anything on it (veins, eye spots, light rim) asks pt/w for a place and its weights.
    paths: per rib a dense point list; ws: per rib fn(u) -> {bone: weight}; reach(i, x): how far the skin goes."""

    def __init__(s, paths, ws, reach, sag=None):
        s.ws, s.reach, s.n, s.sag = ws, reach, len(paths), sag
        s.c = []
        for p in paths:
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            s.c.append((d / d[-1], np.asarray(p)))
        s.names = sorted({b for w in ws for u in np.linspace(0, 1, 9) for b in w(u)})

    def rib(s, i, u):
        d, p = s.c[i]
        return np.stack([np.interp(u, d, p[:, k]) for k in range(3)], -1)

    def pt(s, i, x, u):
        """Gap i, x = 0..1 across it, u = 0..1 along the ribs (times reach). -> point, weight row"""
        v = u * s.reach(i, x)
        p = s.rib(i, v) * (1 - x) + s.rib(i + 1, v) * x
        if s.sag is not None:
            p = p + s.sag * math.sin(math.pi * x) * u
        a, b = s.ws[i](v), s.ws[i + 1](v)
        return p, np.array([a.get(k, 0) * (1 - x) + b.get(k, 0) * x for k in s.names])

    def grid(s, cross=6, res=7, thick=.012):
        rows, W_, uu, tt = [], [], [], []
        for i in range(s.n - 1):
            for x in np.linspace(0, 1, cross + 1)[: None if i == s.n - 2 else -1]:
                r = [s.pt(i, x, u) for u in np.linspace(0, 1, res + 1)]
                rows.append([p for p, _ in r])
                W_ += [w for _, w in r]
                uu += list(np.linspace(0, 1, res + 1))
                tt += [i + x] * (res + 1)
        g = sheet(np.array(rows), thick)
        g.w = ('custom', s.names, np.tile(np.array(W_), (2, 1)))
        g.surface('membrane', .9, .8)
        return g, np.tile(uu, 2), np.tile(tt, 2)

    def _n(s, i, x, u):
        a, b = s.pt(i, min(x + .05, 1), u)[0] - s.pt(i, max(x - .05, 0), u)[0], s.pt(i, x, min(u + .03, 1))[0] - s.pt(i, x, max(u - .03, 0))[0]
        return unit(np.cross(a, b))

    def strips(s, lines, off=.010):
        """Flat lines drawn on both faces. lines: (gap, [(x, u), ...], width0, width1, colour0, colour1)."""
        V, F, Cc, Ww = [], [], [], []
        for i, pts, w0, w1, c0, c1 in lines:
            P = [s.pt(i, x, u) for x, u in pts]
            q = np.array([p for p, _ in P])
            t = unit(np.gradient(q, axis=0))
            nn = np.array([s._n(i, x, u) for x, u in pts])
            sd = unit(np.cross(nn, t))
            wd = np.linspace(w0, w1, len(q))[:, None]
            for sg in (1, -1):
                k = len(V)
                for j in range(len(q)):
                    V += [q[j] - sd[j] * wd[j] + nn[j] * off * sg, q[j] + sd[j] * wd[j] + nn[j] * off * sg]
                    Ww += [P[j][1]] * 2
                    Cc += [mix(c0, c1, j / (len(q) - 1))] * 2
                for j in range(len(q) - 1):
                    f = (k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2)
                    F.append(f if sg < 0 else f[::-1])
        # Outward on both faces, or the ink shell would cover them.
        g = Geo(np.array(V), F, np.hstack([np.array(Cc), np.ones((len(V), 1))]), sharp=180)
        g.w = ('custom', s.names, np.array(Ww))
        return g.surface('smooth')

    def discs(s, spots, off=.013):
        """Eye spots on both faces. spots: (gap, x, u, [(radius, colour), ...] from outside in)."""
        V, F, Cc, Ww = [], [], [], []
        for i, x, u, rs in spots:
            n = 14 if len(rs) > 2 else 6
            a = np.linspace(0, 2 * np.pi, n, endpoint=False)
            p, w = s.pt(i, x, u)
            nn = s._n(i, x, u)
            ax = unit(s.pt(i, x, min(u + .05, 1))[0] - p)
            ay = np.cross(nn, ax)
            for sg in (1, -1):
                for lv, (r, c) in enumerate(rs):
                    k = len(V)
                    V += list(p + np.outer(np.cos(a) * r * 1.35, ax) + np.outer(np.sin(a) * r, ay) + nn * sg * (off + .003 * lv))
                    Ww += [w] * n
                    Cc += [rgb(c)] * n
                    f = tuple(range(k, k + n))
                    F.append(f if sg > 0 else f[::-1])
        g = Geo(np.array(V), F, np.hstack([np.array(Cc), np.ones((len(V), 1))]), sharp=180)
        g.w = ('custom', s.names, np.array(Ww))
        return g.surface('smooth')

    def rim(s, width=.05, segs=6, colour=GLOW):
        """Thin line of light just inside the free edge, on both faces."""
        L = [(i, [(x, 1 - width) for x in np.linspace(0, 1, segs + 1)], .0055, .0055, colour, colour) for i in range(s.n - 1)]
        return s.strips(L, .011).use('glow:' + colour)


def ray(path, r, weight, sides=7, c0=PLUM, c1=IVORY, joints=5, hookc=None):
    """A fin ray: knuckled, dark at the root, coral in the middle, a pale hook at the end."""
    g, u = dense('ray', path, [r, r * .86, r * .70, r * .52, r * .34, 0], int(2.5 * joints) + 2, sides, joints, .34, c0, c1, PLUM, sharp=70)
    c = mix(mix(c0, CORAL, smoothstep(u, 0, .55)), c1, smoothstep(u, .80, .93))
    g.col[:, :3] = mix(c, PLUM, bell((u * joints) % 1.0, 0, .16) * .45 * (u < .85) * (u > .02))
    names = sorted({b for x in np.linspace(0, 1, 9) for b in weight(x)})
    g.w = ('custom', names, np.array([[weight(x).get(k, 0) for k in names] for x in u]))
    return g

# ---------------------------------------------------------------- body


def hide():
    """Dark skin under the scales; it only shows in the gaps."""
    n = 10
    sg = np.concatenate([np.arange(0, S_TAIL, .10), np.arange(S_TAIL, S_RISE, .15), np.arange(S_RISE, C.L, .10), [C.L]])
    an = np.linspace(-180, 180, n, endpoint=False)
    g = forge._stitch([C.P[:1] + C.T[0] * -.03, *[C.skin(np.full(n, s), an)[0] for s in sg]], True, 180)
    s = np.concatenate([[0], np.repeat(sg, n), [C.L]])
    b = -np.sin(np.radians(np.concatenate([[0], np.tile(an, len(sg)), [0]])))
    g.paint(DEEP).tint(TEAL, smoothstep(b, -.35, .35) * .55)
    m.add(on_spine(g.surface('scales'), s))


GILL = (C.L - .70, C.L - .33)       # the stretch of neck that carries the gill slits


def scales():
    """Rows of ridged scales over back and flanks: big on the back, small by the belly, no two quite alike."""
    out, sv = [], []
    row, s = 0, .10
    while s < C.L - .01:
        r = C.at('R', s).mean()
        w = min(.040 + .240 * r, .116)
        half = 106                                          # degrees of hide covered either side of the back
        n = max(4, int(round(2 * math.radians(half) * r * 1.02 / w)))
        ln = w * 1.62
        for j in range(n):
            a = 90 + (j + .5 * (row % 2) - (n - 1) / 2 - .25) * 2 * half / n
            back = math.sin(math.radians(a))
            if GILL[0] < s < GILL[1] and -.15 < back < .72:
                continue
            q, nr = C.skin(s + rs_.uniform(-.006, .006), a)
            big = (1 + .16 * back) * rs_.uniform(.88, 1.14)
            wi, l = .62 * big * 2 * math.radians(half) * r / n, ln * big
            stripe = .5 + .5 * math.sin(s * 2 * math.pi / .92 + .55 * abs(j - (n - 1) / 2))
            dark = float(np.clip(smoothstep(back, -.1, .75) * .78 + .26 * stripe, 0, 1))
            tone = rs_.uniform(.80, 1.18)
            base = mix(TEAL, NAVY, dark) * tone
            tip = mix(AQUA, '#2f6fc0', min(dark * 1.05, 1)) * tone
            x = rs_.rand()
            if x < .035:                                    # a healed one
                base, tip = mix(base, VIOLET, .7), mix(tip, PINK, .55)
            d = -C.at('T', s) + np.cross(nr, C.at('T', s)) * rs_.uniform(-.08, .08)
            out.append(kite(q, d, nr, wi, l, base, tip, rs_.uniform(.18, .27),
                            wear=.42 if .035 < x < .20 else .06, broken=rs_.uniform(.12, .28) if .93 < x else 0,
                            lite=s < S_RISE - .3))
            sv.append(s)
        s += ln * .60
        row += 1
    g = merge(out, 'skin', 28).surface('hide', .8)
    m.add(on_spine(g, np.array(sv)[count(out).astype(int)]))
    print('scales', len(out), 'tris', len(out) * 15)


def scutes():
    """Overlapping belly plates, each a shallow V with a raised rim, a groove behind it and old scratches."""
    out, sv, k = [], [], 0
    s = .30
    scr = []
    while s < C.L + .01:
        up = s > S_RISE - .2
        r = C.at('R', s).mean()
        ln = .06 + .30 * r
        A = np.linspace(-62, 62, 9 if up else 7)
        x = np.abs(A) / 62
        prof = ((-.75, .010, .30), (-.20, .030, .74), (.50, .045, .98), (.62, .036, .42), (.74, .048, 1.0), (1.0, .046, .96), (.97, .004, .35)) if up \
            else ((-.75, .012, .35), (.0, .032, .75), (.60, .046, 1), (1.0, .046, .95), (.97, .006, .4))
        rows, tone = [], rs_.uniform(.90, 1.04)
        for t, off, sh in prof:
            st = s - ln * .5 * t - ln * .42 * (1 - x ** 1.5) * max(t, 0)
            p, _ = C.skin(np.clip(st, 0, C.L), -90 + A * (1 - .05 * (t > .9)), off * (r / .25 * .5 + .5) * (1 - .55 * x ** 3))
            rows.append((p, st, t, sh))
        n = len(A)
        v = np.vstack([q[0] for q in rows])
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)]
        c = [mix(mix(TEAL, PALE, np.full(n, sh)), TEAL, smoothstep(x, .72, 1.0) * .75) * tone for _, _, _, sh in rows]
        out.append((v, f, np.vstack(c)))
        sv.append(np.concatenate([q[1] for q in rows]))
        if up and rs_.rand() < .55:                         # scratches: thin dark slivers with a pale lip
            for _ in range(rs_.randint(1, 4)):
                a0, s0 = rs_.uniform(-44, 44), s - ln * rs_.uniform(-.1, .35)
                da, ds, w_ = rs_.uniform(8, 18), rs_.uniform(-.03, .03), rs_.uniform(.0025, .005)
                P = [C.skin(s0 + ds * q, -90 + a0 + da * q, .0535 * (r / .25 * .5 + .5) * (1 - .55 * abs(a0 / 62) ** 3))[0] for q in (0, .5, 1)]
                T = C.at('T', s0) * w_
                scr.append((np.array([P[0], P[1] - T, P[2], P[1] + T]), [(0, 1, 2, 3)], np.tile(rgb('#3f8f97'), (4, 1)), s0))
        s += ln * .98
        k += 1
    g = merge(out, 'skin', 50)
    i = np.argmin(g.v[:, 1])
    if g.normals()[i, 1] > 0:
        g.f = [q[::-1] for q in g.f]
    m.add(on_spine(g, np.concatenate(sv)))
    m.add(on_spine(merge([q[:3] for q in scr]), np.repeat([q[3] for q in scr], 4)))
    print('scutes', k)


def organs():
    """Lights along both flanks, one large and two small, each a lens in a ribbed socket."""
    out, sv, rim, rv = [], [], [], []
    s, k, N = 1.0, 0, 7
    a = np.linspace(0, 2 * np.pi, N, endpoint=False)
    while s < C.L - .75:
        r = C.at('R', s).mean()
        rad = (.050 if k % 3 == 0 else .030) * (r / .3) ** .6
        for side in (1, -1):
            q, nr = C.skin(s, -21 if side > 0 else -159, .034)
            d = C.at('T', s)
            e = np.cross(nr, d)
            circ = lambda k_, h, z=1.0: q + (np.outer(np.cos(a), d) * 1.55 + np.outer(np.sin(a), e)) * rad * (k_ * z)[:, None] + nr * h
            one = np.ones(N)
            rg = lambda i: [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for j in range(N)]
            v = np.vstack([circ(one, .002), circ(one * .62, .020), [q + nr * .028]])
            out.append((v, rg(0) + [(N + j, N + (j + 1) % N, 2 * N) for j in range(N)],
                        np.vstack([np.tile(rgb('#0e93bd'), (N, 1)), np.tile(rgb(GLOW), (N, 1)), [rgb(CORE)]])))
            sv.append(s)
            z = 1 + .10 * (np.arange(N) % 2)
            v = np.vstack([circ(one * 2.0, -.050), circ(one * 1.62, .012, z), circ(one * 1.32, .026, z), circ(one * .98, .004)])
            rim.append((v, rg(0) + rg(1) + rg(2), np.vstack([np.tile(rgb(q_), (N, 1)) for q_ in (DEEP, NAVY, '#3a7fc4', '#0a5f86')])))
            rv.append(s)
        s += .215
        k += 1
    for o, v, mat in ((out, sv, 'glow:' + GLOW), (rim, rv, 'skin')):
        m.add(on_spine(merge(o, mat, 60), np.array(v)[count(o)]))


def gills():
    """Four slits a side: a raised flap over a line of inner light."""
    fl, fs, gl, gs = [], [], [], []
    for side in (1, -1):
        for k in range(4):
            s0 = GILL[1] - .045 - .088 * k
            a = np.linspace(-6, 46, 9)
            bow = -.040 * np.sin(np.linspace(0, math.pi, 9)) - .05 * np.linspace(0, 1, 9) ** 2
            ang = a if side > 0 else 180 - a
            prof = ((.052, .004, NAVY), (.020, .026, TEAL), (-.018, .046, AQUA), (-.034, .044, PINK), (-.028, .012, PLUM))
            v = np.vstack([C.skin(s0 + bow + ds * np.sin(np.linspace(.25, math.pi - .25, 9)), ang, off)[0] for ds, off, _ in prof])
            f = [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(4) for j in range(8)]
            fl.append((v, f if side < 0 else [q[::-1] for q in f], np.vstack([np.tile(rgb(c), (9, 1)) for _, _, c in prof])))
            fs.append(s0)
            v = np.vstack([C.skin(s0 + bow + ds * np.sin(np.linspace(.2, math.pi - .2, 9)), ang, .010)[0] for ds in (-.020, -.040, -.060)])
            f = [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(2) for j in range(8)]
            gl.append((v, f if side < 0 else [q[::-1] for q in f], np.vstack([np.tile(rgb(c), (9, 1)) for c in (CORE, GLOW, '#0b5a86')])))
            gs.append(s0)
    m.add(on_spine(merge(fl, 'skin', 60), np.array(fs)[count(fl)]))
    m.add(on_spine(merge(gl, 'glow:' + GLOW, 60), np.array(gs)[count(gl)]))


# ---------------------------------------------------------------- dorsal sail
def sail_h(s):
    """Height of the sail along the body: tall on the raised back, low on the ground loop, up again on the tail."""
    pts = [(.25, .10), (.9, .20), (S_TAIL, .17), (S_TAIL + 1.5, .13), (S_RISE - 1.2, .15), (S_RISE, .24),
           (S_RISE + .5, .20), (S_RISE + 1.0, .26), (S_ARM, .52), (C.L - .85, .40), (C.L - .68, .22)]
    return np.interp(s, [p[0] for p in pts], [p[1] for p in pts])


def two(s):
    """Linear two-bone weights on the spine, for parts that add a bone of their own."""
    k = float(np.interp(s, EDGE, np.arange(len(EDGE))) - .5)
    i = int(np.clip(math.floor(k), 0, len(SPINE) - 2))
    f = float(np.clip(k - i, 0, 1))
    return {SPINE[i]: 1 - f, SPINE[i + 1]: f}


def sail_w(s, u):
    """Rooted in the back, but the upper part leans with the sail bones."""
    w, h = {}, .85 * float(smoothstep(u, .1, 1))
    for b, x in two(s).items():
        t = 'sail' + b[4:]
        if b.startswith('neck') and t in m.bones:
            w[b] = w.get(b, 0) + x * (1 - h)
            w[t] = x * h
        else:
            w[b] = w.get(b, 0) + x
    return w


def sail():
    st = [.25]
    while st[-1] < C.L - .72:
        st.append(st[-1] + .10 + .15 * sail_h(st[-1]) / .4)
    paths, ws = [], []
    for s in st:
        q, nr = C.skin(s, 90)
        T, h = C.at('T', s), sail_h(s)
        d = unit(C.at('N', s) * .80 - T * .60)
        u = np.linspace(0, 1, 9)[:, None]
        paths.append(q - nr * .03 + d * (h + .03) * u - T * .26 * h * u ** 2 + nr * .10 * h * np.maximum(u - .75, 0))
        ws.append(lambda u, s=s: sail_w(s, u))
    notch = {i: rs_.uniform(.2, .8) for i in range(len(st)) if rs_.rand() < .22}
    fan = Fan(paths, ws, lambda i, x: .88 * (1 - .24 * math.sin(math.pi * x)) - (.20 * float(bell(x, notch[i], .14)) if i in notch else 0))
    big = [i for i, s in enumerate(st[:-1]) if s > S_RISE - .3]
    g, u, t = fan.grid(2, 4)
    g.col[:, :3] = mix(mix(VIOLET, CORAL, smoothstep(u, .1, .75)), '#ffc2b0', smoothstep(u, .75, 1) * .8) * (.80 + .20 * np.cos(2 * np.pi * t))[:, None]
    m.add(g)
    veins = [(i, [(x0, u0), ((x0 + .5) / 2, u0 + .13), (.5, u0 + .2)], .0065, .003, PLUM, '#c23a86') for i in big for u0 in (.12, .34, .56) for x0 in (.02, .98)]
    m.add(fan.strips(veins))
    m.add(fan.rim(segs=3))
    m.add(fan.discs([(i, .5, .66, [(.036, PLUM), (.027, '#ffd27a'), (.018, CORAL), (.010, PLUM)]) for i in big[1::2]]))
    for i, (p, w) in enumerate(zip(paths, ws)):
        m.add(ray(p, .013 + .022 * sail_h(st[i]), w, sides=6 if i in big else 3, joints=3 if i in big else 1))
    print('sail spines', len(st))


# ---------------------------------------------------------------- tail fluke
def fluke():
    ang = [-84, -64, -46, -28, -10, 10, 28, 46, 64, 84]
    ln = [.90, .84, .72, .58, .46, .46, .58, .72, .84, .90]
    paths, ws = [], []
    for a, l in zip(ang, ln):
        t = np.linspace(0, 1, 13)[:, None]
        r = math.radians(a)
        d = TD * math.cos(r) + TS * math.sin(r)
        paths.append(TIP - TD * .06 + l * (d * t + TD * (.42 * abs(math.sin(r))) * t ** 2) - np.array((0, 1, 0)) * .14 * t ** 2 * l)
        f = float(smoothstep(math.sin(r), -.45, .45))

        def w(u, f=f):
            a_, b_ = min(u * 2.4, 1), float(smoothstep(u, .35, .7))
            o = {f'tail{NT}': 1 - a_, 'flukeA1': a_ * f * (1 - b_), 'flukeB1': a_ * (1 - f) * (1 - b_), 'flukeA2': a_ * f * b_, 'flukeB2': a_ * (1 - f) * b_}
            k = sorted(o, key=o.get)[-4:]
            z = sum(o[q] for q in k)
            return {q: o[q] / z for q in k}
        ws.append(w)
    fan = Fan(paths, ws, lambda i, x: .90 * (1 - .20 * math.sin(math.pi * x)) - (.16 * float(bell(x, .62, .16)) if i in (1, 6) else 0))
    g, u, t = fan.grid(4, 6, .014)
    g.col[:, :3] = mix(mix(TEAL, VIOLET, smoothstep(u, .05, .4)), CORAL, smoothstep(u, .45, .95)) * (.8 + .2 * np.cos(2 * np.pi * t))[:, None]
    m.add(g)
    m.add(fan.strips([(i, [(x0, u0), ((x0 + .5) / 2, u0 + .12), (.5, u0 + .18)], .007, .003, PLUM, '#c23a86') for i in range(9) for u0 in (.16, .36, .56, .74) for x0 in (.02, .98)]))
    m.add(fan.rim())
    m.add(fan.discs([(i, .5, .62, [(.044, PLUM), (.034, '#ffd27a'), (.024, CORAL), (.013, PLUM)]) for i in (0, 2, 6, 8)]))
    for p, w in zip(paths, ws):
        m.add(ray(p, .028, w))
    # Overlapping scales where the rays leave the tail
    out = []
    for sg in (1, -1):
        nn = np.cross(TD, TS) * sg
        for k in range(3):
            for j in range(-k - 1, k + 2):
                out.append(kite(TIP - TD * (.10 - .05 * k) + TS * j * .032 + nn * (.045 - .008 * k), TD + TS * j * .22, nn, .032, .10, NAVY, '#2f6fc0', .12))
    m.add(merge(out, 'skin', 28), f'tail{NT}')


# ---------------------------------------------------------------- frill
def frill():
    def wt(i, side):
        a, b = FRILL[i]
        if side < 0 and i:
            a, b = forge._flip(a), forge._flip(b)
        return lambda u: {a: float(1 - smoothstep(u, .25, .7)), b: float(smoothstep(u, .25, .7))}

    def half(w1, w2):
        def f(u):
            x, y = w1(u), w2(u)
            return {k: .5 * (x.get(k, 0) + y.get(k, 0)) for k in set(x) | set(y)}
        return f
    # Ribs from the bottom right, over the crown, to the bottom left, with a shorter one between each pair.
    seq = [(i, -1) for i in range(len(RIBS) - 1, 0, -1)] + [(0, 1)] + [(i, 1) for i in range(1, len(RIBS))]
    paths, ws, main = [], [], []
    for k, (i, sd) in enumerate(seq):
        a, l = RIBS[i]
        ang = a if sd > 0 else 180 - a
        paths.append(hp(rib_path(ang, l)))
        ws.append(wt(i, sd))
        main.append(True)
        if k < len(seq) - 1:
            j, s2 = seq[k + 1]
            a2 = RIBS[j][0] if s2 > 0 else 180 - RIBS[j][0]
            paths.append(hp(rib_path((ang + a2) / 2, (l + RIBS[j][1]) / 2 * .90)))
            ws.append(half(wt(i, sd), wt(j, s2)))
            main.append(False)
    torn = {1: (.35, .20), 4: (.6, .10), 8: (.55, .16), 13: (.45, .22), 16: (.6, .13), 18: (.3, .15)}
    fan = Fan(paths, ws, lambda i, x: .905 * (1 - .15 * math.sin(math.pi * x))
              - (torn[i][1] * float(bell(x, torn[i][0], .13)) if i in torn else 0) + .012 * math.sin(9 * x + i))
    g, u, t = fan.grid(4, 7)
    c = mix(mix(PLUM, VIOLET, smoothstep(u, .05, .35)), CORAL, smoothstep(u, .35, .75))
    c = mix(c, '#ffc2b0', smoothstep(u, .80, 1) * .75)
    c = mix(c, '#ff9a6b', bell(u, .55, .07) * .35)
    g.col[:, :3] = c * (.78 + .22 * np.cos(2 * np.pi * t))[:, None]
    m.add(g)
    n = len(paths) - 1
    veins, twigs = [], []
    for i in range(n):
        for k, u0 in enumerate((.22, .42, .62)):
            j = rs_.uniform(-.03, .03)
            for x0 in (.02, .98):
                veins.append((i, [(x0, u0 + j), ((x0 * 2 + .5) / 3, u0 + j + .07), ((x0 + 1) / 3, u0 + j + .12), (.5, u0 + j + .19)], .0085 - .001 * k, .0035, PLUM, '#b12a7c'))
                xm = (x0 * 2 + .5) / 3
                twigs.append((i, [(xm, u0 + j + .07), (xm + (.04 if x0 < .5 else -.04), u0 + j + .15), (xm + (.03 if x0 < .5 else -.03), u0 + j + .21)], .0045, .0015, '#8a1f78', '#ff86a0'))
        veins.append((i, [(.5, .30), (.5, .55), (.5, .80), (.5, .93)], .0045, .002, '#5a1f8c', '#ff86a0'))
    m.add(fan.strips(veins + twigs))
    # Eye markings, bold on the long ribs' gaps, small dots between
    eyes = [(i, .5, .73, [(.062, PLUM), (.050, '#ffd27a'), (.040, '#1fb7c9'), (.026, '#12295e'), (.012, '#eafff9')]) for i in (1, 3, 5, 14, 16, 18)]
    dots = [(i, x, u_, [(.013, '#ffd27a')]) for i in range(n) for x, u_ in ((.28, .42), (.72, .50), (.5, .36))]
    m.add(fan.discs(eyes + dots))
    m.add(fan.rim(.055, 6))
    for p, w, big in zip(paths, ws, main):
        m.add(ray(p, .036 if big else .024, w, sides=6 if big else 5, joints=6 if big else 4))
    # Barbs along the long ribs
    out, bn = [], []
    for p, w, big in zip(paths, ws, main):
        if not big:
            continue
        for k in (5, 8, 11):
            q = p[k]
            d = unit(p[k + 1] - p[k])
            f = unit(np.array((0, -1, 0)) - d * d.dot((0, -1, 0)))
            r = .030 * (1 - .06 * k)
            out.append(cone(q + f * r * .3, q + f * .045 + d * .02, q + f * .060 + d * .065, r * .55, CORAL))
            bn.append(w(k / 14))
    g = merge(out, 'bone', 60)
    names = sorted({b for w in bn for b in w})
    k = count(out)
    g.w = ('custom', names, np.array([[bn[i].get(b, 0) for b in names] for i in k]))
    m.add(g)


hide()
scales()
scutes()
organs()
gills()
sail()
fluke()
frill()

# ---------------------------------------------------------------- head


def pearly(g, k0=.35):
    """Mother of pearl: lilac in the hollows and towards the back, white on the crests, a breath of aqua and pink."""
    w = .5 + .5 * np.sin(g.v @ np.array([17, 23, 19]))
    g.col[:, :3] = mix(mix('#cfe9f2', '#f7d5e4', w), '#ffffff', k0)
    lo, hi = g.v[:, 1].min(), g.v[:, 1].max()
    g.tint(NACRE_D, smoothstep(g.v[:, 1], lo + (hi - lo) * .35, hi) * .75)
    return g.use('bone').surface('smooth', 1, .5)


def skins():
    ys = np.concatenate([np.linspace(.34, .10, 6)[:-1], np.linspace(.10, -.38, 25)[:-1], np.linspace(-.38, -.91, 31)])
    g, y, u = SK.mesh(ys, np.concatenate([np.linspace(0, 2.2, 6)[:-1], np.linspace(2.2, 3.8, 9)[:-1], np.linspace(3.8, 6.0, 12)[:-1], [6.0, 6.5, 7]]))
    r = SK.relief(y, u)
    c = mix(NAVY, TEAL, smoothstep(u, 2.0, 4.2) * .9)
    c = mix(c, '#2b62b4', bell(u, 0, 1.3) * .5)
    c = mix(c, AQUA, bell(u, 4.05, .5) * band(y, -.36, .08, .1) * .45)
    c = mix(c, '#0d6f86', bell(u, 5.0, .35) * .8)
    c = c * (1 + np.clip(r * 30, -.62, .30))[:, None]
    e = np.hypot((y - EYE[0]) / .080, (u - EYE[1]) / .60)
    c = mix(c, '#040a1c', np.exp(-(e / 1.05) ** 4) * .9)
    c = mix(c, VIOLET, bell(e, 1.7, .35) * .35)
    n = np.hypot((y - NOSTRIL[0]) / .032, (u - NOSTRIL[1]) / .60)
    c = mix(c, '#030715', np.exp(-(n / .85) ** 4))
    inner = band(u, 5.28, 9, .12) * band(y, -.835, .3, .02)
    gum = mix('#e8788c', FLESH, smoothstep(u, 5.4, 6.2)) * (1 + np.clip((r - .003) * 60, -.5, .35))[:, None]
    c = mix(c, gum, inner)
    c = mix(c, '#4a0c34', inner * smoothstep(y, -.18, .02))
    g.col[:, :3] = np.clip(c, 0, 1)
    for q in SK.parts(g, (inner > .5)[:-1]):
        m.add(hs(q), 'head')

    ys = np.concatenate([np.linspace(.12, -.10, 9)[:-1], np.linspace(-.10, -.93, 35)])
    g, y, u = JW.mesh(ys, np.concatenate([np.linspace(0, 1, 3)[:-1], np.linspace(1, 3, 12)[:-1], np.linspace(3, 5, 6)]))
    r = JW.relief(y, u)
    c = mix(mix('#0d6f86', TEAL, smoothstep(u, 2, 2.8)), PALE, smoothstep(u, 3.9, 4.8) * .85) * (1 + np.clip(r * 32, -.55, .30))[:, None]
    inner = 1 - smoothstep(u, 1.62, 1.80)
    gum = mix(FLESH, '#e8788c', smoothstep(u, .8, 1.4)) * (1 + np.clip((r - .003) * 60, -.5, .35))[:, None]
    c = mix(mix(c, gum, inner), '#4a0c34', inner * smoothstep(y, -.18, .02))
    g.col[:, :3] = np.clip(c, 0, 1)
    for q in JW.parts(g, (inner > .5)[:-1]):
        m.add(hs(jaw_g(q)), 'jaw')
    # Throat: a dark lining behind the tongue so that an open mouth is never hollow, ridged like a fish's gullet.
    t = ball((.18, .10, .115), 18, 10).move(0, .06, -.10)
    t.col[:, :3] = mix('#2a0620', '#8e1746', .5 + .5 * np.sin(t.v[:, 2] * 180))
    m.add(hs(t), 'head')

    # Forked tongue with a groove down the middle
    body = tube([TONG[0], TONG[1], TONG[2], (0, -.50, -.104)], [(.078, .030), (.074, .026), (.054, .020), (.036, .015)], sides=14, res=6)
    x = body.v[:, 0]
    body.v[:, 2] -= .012 * np.exp(-(x / .012) ** 2) * (body.normals()[:, 2] > .2)
    body.grad('#8e1746', '#ff7d92', 'y', -.05, -.45).tint('#7a1140', np.exp(-(x / .012) ** 2) * .7)
    tines = [tube([(q * .014, -.47, -.106), (q * .024, -.56, -.095), (q * .055, -.64, -.075), (q * .095, -.70, -.030)], [(.022, .014), (.018, .012), (.012, .009), (0, 0)], sides=8, res=4)
             .grad('#ff7d92', '#ffc0c4', 'y', -.5, -.7) for q in (1, -1)]
    for g in (body, *tines):
        m.add(hs(jaw_g(g)), bones=['tongue1', 'tongue2', 'tongue3'], power=4)


def teeth():
    up, lo = [], []
    for skin, u0, bag, sg in ((SK, 5.80, up, -1), (JW, 1.30, lo, 1)):
        fang = ({1: 2.0, 4: 2.6, 8: 1.8, 12: 1.4} if sg < 0 else {0: 2.4, 2: 3.4, 6: 2.3, 10: 1.7})
        n = 24
        for i in range(n):
            for sd in (1, -1):
                y = -.845 + .775 * (i / (n - 1)) ** 1.05 + rs_.uniform(-.004, .004) - (.03 if sg > 0 else 0)
                h = .046 * fang.get(i, rs_.uniform(.50, 1.15)) * (1 - .35 * i / n)
                b, _ = skin.at(np.array(y), np.array(u0 * sd))
                out = np.array((sd, 0, 0)) * (.020 if h > .085 and sg > 0 else .007)
                r = .0085 + .085 * h
                z = np.array((0, 0, sg))
                b = b - z * .012
                j = np.array((rs_.uniform(-.004, .004), rs_.uniform(-.006, .006), 0))
                bag.append(cone(b, b + out * 1.2 + z * h * .55 + (0, -.014 * (h > .07), 0) + j, b + out * .9 + z * (h + .012) + (0, .018, 0) + j, r,
                                rs_.choice(['#d9a871', '#c98f5a', '#e6c08e']), IVORY))
    m.add(hs(merge(up, 'bone', 50).surface('growth', .5, .5)), 'head')
    m.add(hs(jaw_g(merge(lo, 'bone', 50).surface('growth', .5, .5))), 'jaw')


def eyes():
    """A lit iris with a slit, on an eyeball in a deep socket between two folded lids."""
    def on(a, b, lift=0.0):
        a, b = np.asarray(a, float), np.asarray(b, float)
        c = np.sqrt(np.maximum(1.02 - (a * .90) ** 2 - b ** 2, 0))
        return EC + np.multiply.outer(a * ER[0], EA) + np.multiply.outer(b * ER[1], EB) + np.multiply.outer(c * ER[2] + lift, EL)
    ns, nr = 26, 12
    th = np.linspace(0, 2 * np.pi, ns, endpoint=False)
    a, b = [np.zeros(1)], [np.zeros(1)]
    for q in np.linspace(0, 1, nr + 1)[1:]:
        a.append(q * np.cos(th))
        b.append(q * np.sin(th))
    a, b = np.concatenate(a), np.concatenate(b)
    f = [(0, 1 + j, 1 + (j + 1) % ns) for j in range(ns)]
    f += [(1 + i * ns + j, 1 + (i + 1) * ns + j, 1 + (i + 1) * ns + (j + 1) % ns, 1 + i * ns + (j + 1) % ns) for i in range(nr - 1) for j in range(ns)]
    v = on(a, b)
    x, y = (a + .12) * 1.42, b - .02
    d = np.hypot(x, y)
    ang = np.arctan2(y, x)
    c = mix('#0c5f7e', '#03142a', smoothstep(d, .7, 1.2))
    iris = mix('#075a94', GLOW, smoothstep(d, .12, .58)) * (1 + .22 * np.sin(ang * 13) * smoothstep(d, .15, .4))[:, None]
    c = mix(c, iris, 1 - smoothstep(d, .66, .74))
    c = mix(c, '#d6ffff', bell(d, .68, .065) * .95)
    c = mix(c, '#01040c', smoothstep(.17 * np.sqrt(np.maximum(1 - (y / .66) ** 2, 0)) + .012 - np.abs(x), 0, .05))
    c = mix(c, '#ffffff', 1 - smoothstep(np.hypot(x + .28, y - .26), .08, .15))
    g = Geo(v, f, np.hstack([np.clip(c, 0, 1), np.ones((len(v), 1))]), 'glow:' + GLOW, 180)
    if (g.normals()[0] @ EL) < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(hs(g), 'head', mirror=True)
    t = np.linspace(0, 1, 13)
    s = np.sin(math.pi * t)
    edge = {1: -.04 + .50 * s ** .70 + .24 * t, -1: -.04 - .52 * s ** .85 + .24 * t}
    prof = ((-.03, .000, '#02060f'), (.03, .010, '#ff8fa0'), (.16, .017, NAVY), (.30, .013, TEAL), (.40, .003, DEEP), (.54, .013, TEAL), (.70, .002, DEEP), (.95, -.016, NAVY))
    for sg, bn in ((1, 'lid.L'), (-1, 'head')):
        rows, cc = [], []
        for q, lift, c in prof:
            k = 1 if sg > 0 else .8
            bb = edge[sg] + sg * q * k * (.55 + .45 * s)
            aa = (-1.04 + 2.12 * t) * (1 + .16 * q)
            rows.append(on(np.clip(aa, -1.25, 1.25), bb, lift))
            cc.append(np.tile(rgb(c), (13, 1)))
        v = np.vstack(rows)
        f = [(i * 13 + j, i * 13 + j + 1, (i + 1) * 13 + j + 1, (i + 1) * 13 + j) for i in range(len(prof) - 1) for j in range(12)]
        g = Geo(v, f, np.hstack([np.vstack(cc), np.ones((len(v), 1))]), 'skin', 180).surface('hide', .5, .6)
        if np.mean(g.normals() @ EL) < 0:
            g.f = [q[::-1] for q in g.f]
        m.add(hs(g), bn, mirror=True)


def head_scales():
    """Graded scales: tiny round the eye and on the snout, large on cheeks and nape."""
    eye = SK.at(np.array(EYE[0]), np.array(EYE[1]))[0]
    for skin, y0, y1, ua, ub, bone in ((SK, -.865, .37, .55, 4.42, 'head'), (JW, -.88, .08, 2.72, 4.35, 'jaw')):
        out, y, row = [], y0, 0
        while y < y1:
            U = np.linspace(ua, ub, 90)
            P, N = skin.at(np.full(90, y), U)
            arc_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            de = np.linalg.norm(P - eye, axis=1)
            sz = .0145 + .017 * smoothstep(y, -.50, .12) + .009 * smoothstep(de, .10, .24) * smoothstep(y, -.42, -.05)
            if bone == 'jaw':
                sz = np.full(90, .013 + .022 * smoothstep(y, -.70, .0))
            pos, step = sz[0] * (.5 * (row % 2) + .2), []
            while pos < arc_[-1]:
                k = int(np.searchsorted(arc_, pos))
                k = min(k, 89)
                step.append(k)
                pos += 1.55 * sz[k]
            for k in step:
                u = U[k]
                if bone == 'head':
                    if np.hypot((y - EYE[0]) / .080, (u - EYE[1]) / .60) < 1.75 or np.hypot((y - NOSTRIL[0]) / .032, (u - NOSTRIL[1]) / .60) < 1.9:
                        continue
                    dark = 1 - smoothstep(u, 1.6, 4.0)
                else:
                    dark = .35 * (1 - smoothstep(u, 2.7, 4.2))
                w, tone = sz[k] * .92 * rs_.uniform(.85, 1.12), rs_.uniform(.80, 1.2)
                c0, c1 = mix(TEAL, NAVY, float(dark)) * tone, mix(AQUA, '#2f6fc0', float(dark)) * tone
                if rs_.rand() < .05:
                    c1 = mix(c1, PINK, .5)
                for sd in (1, -1):
                    f = np.array((sd, 1, 1))
                    out.append(flake((P[k] + N[k] * .001) * f, np.array((0, 1, -.10)), N[k] * f, w, w * 2.0, np.clip(c0, 0, 1), np.clip(c1, 0, 1), rs_.uniform(.12, .20)))
            y += 1.25 * float(np.mean(sz))
            row += 1
        g = merge(out, 'skin', 20)
        m.add(hs(g if bone == 'head' else jaw_g(g)), bone)
        print('head scales', bone, len(out))
    # Pale plates under the jaw
    out = []
    for i, y in enumerate(np.linspace(-.80, .02, 14)):
        for u in ((5, 4.55, -4.55) if i % 2 else (4.78, -4.78)):
            p, n = JW.at(np.array(y), np.array(float(u)))
            out.append(kite(p, (0, 1, 0), n, .036, .085, TEAL, PALE, .10))
    m.add(hs(jaw_g(merge(out, 'skin', 28))), 'jaw')


def blade(l, w, back=.12):
    return [(-w * .5, l * .12), (-w * .46, l * .36), (-w * .24, l * .70), (0, l), (w * .24, l * .70), (w * .46, l * .36), (w * .5, l * .12), (0, -l * back)]


def armour():
    # Brow blades, from beside the snout, over the eye, to a spike behind the skull: engraved along the crest
    sec = [(1, 0), (.62, .52), (.30, .74), (.12, .46), (-.06, .74), (-.62, .66), (-1, 0), (-.5, -.6), (.6, -.55)]
    pts = [(.038, -.50, .116), (.080, -.385, .166), (.136, -.265, .222), (.208, -.10, .250), (.30, .08, .295), (.42, .26, .40)]
    b = tube(pts, [(.010, .010), (.032, .026), (.045, .032), (.052, .036), (.040, .028), (0, 0)], section=sec, res=6, sharp=35)
    i = np.arange(len(b.v))
    n = len(sec)
    pearly(b)
    ring_ = i // n
    b.tint(PLUM, (i % n == 3) * .80)
    chip = np.isin(ring_, [5, 11, 12, 19, 23]) & ((i % n == 0) | (i % n == 6)) & (i < n * 30)
    cen = np.repeat(b.v[:n * 30].reshape(30, n, 3).mean(1), n, 0)
    b.v[:n * 30] += (cen - b.v[:n * 30]) * (chip[:n * 30] * .38)[:, None]
    b.tint(NACRE_D, chip * .7)
    m.add(hs(b), 'head', mirror=True)
    # A second, smaller blade under its tail
    b = tube([(.215, -.13, .165), (.262, .0, .19), (.33, .13, .235), (.43, .24, .27)], [(.016, .012), (.030, .020), (.022, .016), (0, 0)], section=sec, res=5, sharp=35)
    i = np.arange(len(b.v))
    m.add(hs(pearly(b).tint(PLUM, (i % n == 3) * .8)), 'head', mirror=True)
    # Studs along the brow blade
    for q in (.28, .42, .56, .70):
        p = spline(pts, 12)
        k = int(q * (len(p) - 1))
        m.add(hs(ball((.0095, .0095, .008), 8, 4).move(*(p[k] + (.026, -.006, .026))).paint(GOLD).use('metal')), 'head', mirror=True)
    # Nasal ridge: overlapping plates with a ringed horn on the nose
    for k, (y, w, l) in enumerate(((-.78, .066, .13), (-.68, .076, .16), (-.565, .082, .17), (-.45, .098, .18), (-.33, .122, .20), (-.20, .140, .21), (-.06, .150, .22))):
        p, nr = SK.at(np.array(y), np.array(0.0))
        d = unit(np.array((0, 1, .0)) - nr * nr[1])
        s = shell([(-w * .5, -l * .08), (-w * .36, l * .30), (0, l * .55), (w * .36, l * .30), (w * .5, -l * .08), (0, -l * .55)], .014, .022, rings=6, seed=k)
        m.add(hs(s.aim(p + nr * .012, unit(d - nr * .10), nr)), 'head')
    h, _ = dense('nose', [(0, -.755, .10), (0, -.735, .150), (0, -.675, .200), (0, -.585, .225)], [.028, .022, .013, 0], 13, 8, 5, .30, NACRE_D, IVORY, PLUM, 2, seed=3)
    m.add(hs(h.warp(lambda v: v * (.62, 1, 1))), 'head')
    # Pearl on the brow in a gold claw setting
    p, nr = SK.at(np.array(-.235), np.array(0.0))
    q = p + nr * .036
    m.add(hs(ball((.032, .046, .026), 14, 8).aim(q, nr, (0, -1, 0)).paint(GLOW).tint(CORE, lambda v, n: smoothstep(n[:, 2] - .3 * n[:, 1], .5, .95)).use('glow:' + GLOW)), 'head')
    m.add(hs(ring(.040, .0085, 16, 6).scale(.92, 1.22, 1).aim(q - nr * .002, nr, (0, -1, 0)).paint(GOLD).use('metal')), 'head')
    # Gill covers: four nacre blades fanning back from the hinge of the jaw
    for k, (o, d, l, w) in enumerate((((.222, -.13, .050), (.60, .80, .42), .30, .12), ((.236, -.13, -.005), (.70, .84, .12), .35, .14),
                                      ((.236, -.11, -.060), (.70, .84, -.20), .34, .13), ((.212, -.07, -.115), (.58, .80, -.52), .28, .11))):
        m.add(hs(shell(blade(l, w), .018, .030, rings=6, res=2, seed=20 + k).aim(o, d, (.8, -.75, .2))), 'head', mirror=True)
    m.add(hs(ball((.018, .026, .026), 10, 6).move(.262, -.115, -.025).paint(GOLD).use('metal')), 'head', mirror=True)
    # Chin spikes, ringed
    for k, (y, l) in enumerate(((-.82, .20), (-.70, .16), (-.58, .13), (-.46, .11), (-.34, .09))):
        p, nr = JW.at(np.array(y), np.array(5.0))
        d = unit((0, .85, -1))
        g, u = dense('chin', [p + (0, 0, .02), p + d * l * .5, p + d * l + (0, .03, .02)], [.026, .017, 0], 10, 7, 4, .25, TEAL, CORAL, PLUM)
        m.add(hs(jaw_g(g)), 'jaw')


def horns():
    A, D = np.array((.125, .00, .20)), unit((.44, .36, .82))
    E_ = np.array((.8, -.1, -.45))
    E_ = unit(E_ - D * D.dot(E_))
    F = np.array((.385, .235, .60))
    up = np.array((-.03, .06, .06))
    stem = [A, A + (.10, .10, .13), F - D * .16, F]
    g, _ = dense('stem', stem, [.070, .058, .047, .043], 42, 11, 14, .26, '#4a3a86', '#efe4ef', PLUM, chips=5, seed=1, sharp=70)
    m.add(hs(g), 'head', mirror=True)
    g, _ = dense('mid', [F - D * .06, F + D * .22, F + D * .44 + up * .5, F + D * .64 + up * 1.4], [.043, .038, .027, 0], 28, 8, 9, .22, '#d9cbe4', '#ffffff', NACRE_D, chips=3, seed=2, sharp=70)
    m.add(hs(g), 'head', mirror=True)
    for sg in (1, -1):
        e = E_ * sg
        g, _ = dense('side', [F - D * .05, F + e * .10 + D * .01, F + e * .160 + D * .13, F + e * .155 + D * .29 + up * .4, F + e * .125 + D * .46 + up],
                     [.036, .036, .033, .024, 0], 28, 8, 9, .22, '#d9cbe4', '#ffffff', NACRE_D, chips=2, seed=5 + sg, sharp=70)
        m.add(hs(g), 'head', mirror=True)
    for o, d, r, n, w in ((F - D * .085, D, .055, 5, .026), (A + (.058, .058, .078), (.55, .5, .7), .070, 6, .024), (A + (.088, .088, .116), (.50, .48, .72), .064, 0, .010)):
        for g in goldband(o, d, r, n, w=w):
            m.add(hs(g), 'head', mirror=True)
    # Barnacles that have settled on the horns: more on one side than the other
    p = spline(stem, 10)
    for k, (q, a, r) in enumerate(((.42, 20, .024), (.47, 70, .018), (.52, 35, .015), (.60, -50, .020), (.66, -20, .014))):
        i = int(q * (len(p) - 1))
        x = unit(np.cross(D, (0, 1, 0)))
        n = x * math.cos(math.radians(a)) + np.cross(D, x) * math.sin(math.radians(a))
        n = n if n[1] < .4 else -n
        b = barnacle(r, k).aim(p[i] + n * .050, n)
        m.add(hs(b), 'head', mirror=k in (0, 3))


def whips():
    """Barbels: long tapering whips with a lure of light at the tip, and a short pair at the mouth."""
    for path, r0, r1, bones, base in ((BARB, .0105, .0040, [f'barb{i}.L' for i in range(1, 5)], 'head'), (BARB2, .0080, .0032, ['whisk1.L', 'whisk2.L'], 'jaw')):
        n = 34 if base == 'head' else 20
        g, u = dense('barb', path, [r0 * (1 - x) ** 1.3 + r1 for x in np.linspace(0, 1, 8)], n, 6, n // 3, .20, VIOLET, PINK, PLUM, sharp=180)
        g.v = hp(g.v)
        g.col[:, :3] = mix(mix(VIOLET, CORAL, smoothstep(u, .1, .6)), PINK, smoothstep(u, .6, 1)) * (.82 + .18 * np.cos(u * n * 2.1))[:, None]
        m.add(g.use('skin'), bones=[base, *bones], power=5, mirror=True)
        tip = hp(path[-1])
        k = 1.0 if base == 'head' else .62
        m.add(ball(np.array((.021, .028, .021)) * HS * k, 10, 7).move(*tip).paint(GLOW).tint(CORE, lambda v, n: smoothstep(n[:, 2], .3, .9)).use('glow:' + GLOW), bones[-1], mirror=True)
        c = unit(hp(path[-1]) - hp(path[-3]))
        for a in range(4):                                  # a little calyx that holds the lure
            x = unit(np.cross(c, (0, .3, 1)))
            q = x * math.cos(a * math.pi / 2) + np.cross(c, x) * math.sin(a * math.pi / 2)
            m.add(leaf(.050 * k, .020 * k, .004, .003, seg=3).aim(tip - c * .028 * k + q * .010 * k, c + q * .45, q).grad(VIOLET, CORAL).use('skin'), bones[-1], mirror=True)


TAU_ = 2 * math.pi


def nape():
    """Back of the head and neck: a spine of crested plates, side plates under them, a collar round the frill roots."""
    rows = []
    # Two plates close the back of the skull and bridge to the first plate of the neck.
    for p, nr, w in (((0, .225, .165), (0, .55, 1), .36), ((0, .375, .010), (0, 1, .22), .40)):
        nr = unit(nr)
        rows.append((hp(p), nr, np.array((0, nr[2], -nr[1])), w, .42, 'head', None))
    for k in range(6):
        s = C.L - .02 - .140 * k
        q, nr = C.skin(s, 90, .050)
        rows.append((q, nr, -C.at('T', s), .31 - .012 * k, .27, None, s))
    for k, (o, nr, d, w, l, bn, s) in enumerate(rows):
        put = (lambda g: m.add(g, 'head')) if bn else (lambda g, s=s: m.add(on_spine(g, s)))
        up = unit(d + nr * .14)
        g = shell(blade(l * .62, w, .75), .020, .030, rings=6, res=2, seed=30 + k, cold='#7a5fd6', hot='#dff8ff').bend_z(.26)
        n = (len(g.v) - 1) // 7                             # lacquered panel inside a gilded edge: it faces the players from above
        z = np.linspace(0, 1, len(g.v) - 5 * n)
        an = np.sin(np.arange(len(g.v) - 5 * n) * TAU_ / n * 2)
        g.col[2 * n:4 * n, :3] = mix('#fff1c0', '#f0b64a', .5 + .5 * np.sin(np.arange(2 * n) * TAU_ / n * 3))
        g.col[5 * n:, :3] = mix(mix('#3b2fb0', '#1f9fc4', .5 + .4 * an), '#7ff0ea', z ** 2 * .8)
        put(g.aim(o, up, nr))
        x = unit(np.cross(up, nr))
        if k < 4:                                           # set with a lit pearl in gold and studs: this is what shows from above
            e = o + up * l * .20 + nr * .046
            put(ring(.034 - .004 * k, .010, 10, 4).rot(90).aim(e, up, nr).paint(GOLD).use('metal'))
            g = ball((.031 - .004 * k, .020, .031 - .004 * k), 8, 4).aim(e, up, nr)
            put(g.paint(GLOW).tint(CORE, smoothstep(g.v @ nr, float(e @ nr) + .004, float(e @ nr) + .018)).use('glow:' + GLOW))
        for sg in (1, -1):
            put(ball(.014, 5, 3).aim(o + x * sg * w * .31 + nr * .018 - up * l * .02, up, nr).paint(GOLD).use('metal'))
        h = .26 - .018 * k
        c = o + nr * .035
        g, _ = dense('spine', [c - nr * .03, c + nr * h * .45 + d * h * .25, c + nr * h * .62 + d * h * .85], [.034, .024, 0], 11, 7, 5, .26, '#4a3a86', IVORY, PLUM, chips=1, seed=k)
        put(g)
        if s is not None:
            for sd in (1, -1):
                q, n2 = C.skin(s - .05, 90 - 46 * sd, .034)
                if k > 4:
                    g = shell(blade(.17, .16, .5), .016, .022, rings=6, seed=50 + 2 * k + sd, cold='#6f58d8', hot='#e4f4ff').bend_z(.22)
                    put(g.aim(q, unit(d + n2 * .16), n2))
                g, _ = dense('spine', [q, q + n2 * .05 + d * .04, q + n2 * .07 + d * .12], [.018, .013, 0], 6, 5, 2, .25, NACRE_D, IVORY, PLUM)
                put(g)
    for u, w, l in ((1.2, .11, .20), (2.0, .12, .22), (2.9, .12, .22), (3.8, .12, .21), (4.6, .10, .18)):
        for sd in (1, -1):
            p, nr = SK.at(np.array(.235), np.array(u * sd))
            g = shell(blade(l, w, .5), .016, .024, rings=6, seed=int(70 + u * 10 + sd), cold='#6f58d8', hot='#e4f4ff')
            m.add(hs(g.aim(p + nr * .012, unit(nr * .62 + np.array((0, 1, -.1))), unit(nr + np.array((0, .3, 0))))), 'head')


skins()
teeth()
eyes()
head_scales()
armour()
horns()
whips()
nape()

# ---------------------------------------------------------------- fore-fins


def forefin():
    a, b, w = ARM
    path = [a - (.10, -.04, -.01), a + (.06, .0, -.03), a * .5 + b * .5, b, b * .62 + w * .38 + (0, 0, .015), w * .86 + b * .14, w + (.05, -.03, .06)]
    rad = [(.15, .14), (.170, .155), (.128, .120), (.090, .088), (.112, .104), (.070, .070), (.050, .055)]
    arm = tube(path, rad, sides=10, res=4)
    d = np.linalg.norm(arm.v - b, axis=1)
    arm.v += arm.normals() * (.006 * np.sin(d * 2 * math.pi / .040) * np.exp(-(d / .13) ** 2))[:, None]      # wrinkles at the elbow
    arm.paint(DEEP).tint(TEAL, lambda v, n: smoothstep(-n[:, 2] - n[:, 1] * .5, -.3, .5)).tint(PALE, lambda v, n: smoothstep(-n[:, 2] - n[:, 1] * .4, .55, .95) * .75)
    m.add(arm.surface('scales', .8), bones=[SHOULDER, 'arm1.L', 'arm2.L', 'hand.L'], power=5, mirror=True)
    # Scales on the outside
    p, r = spline(path, 7), spline(rad, 7)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    sb = cum[np.argmin(np.linalg.norm(p - b, axis=1))]
    out = {'arm1.L': [], 'arm2.L': []}
    s, row = .14, 0
    on = lambda s: np.array([np.interp(s, cum, p[:, k]) for k in range(3)])
    while s < cum[-1] - .06:
        q, rr = on(s), np.interp(s, cum, r.mean(1))
        t = unit(on(s + .02) - on(s - .02))
        o = unit(np.array((.15, .55, .8)) - t * t.dot((.15, .55, .8)))
        x = np.cross(t, o)
        wd = .046 + .115 * rr
        n = int(2 * math.radians(112) * rr / wd)
        for j in range(n + 1):
            an = math.radians(-112 + 224 * (j + .5 * (row % 2)) / n)
            nn = o * math.cos(an) + x * math.sin(an)
            tone = rs_.uniform(.8, 1.2)
            dk = float(smoothstep(math.cos(an), -.2, .8))
            out['arm1.L' if s < sb else 'arm2.L'].append(kite(q + nn * rr * .96, t, nn, wd * .60, wd * 1.7, np.clip(mix(TEAL, NAVY, dk) * tone, 0, 1),
                                                              np.clip(mix(AQUA, '#2f6fc0', dk) * tone, 0, 1), .16, wear=.35 * (rs_.rand() < .15), lite=s >= sb or math.cos(an) < .1))
        s += wd * 1.05
        row += 1
    for bn, o in out.items():
        m.add(merge(o, 'skin', 28).surface('hide', .8), bn, mirror=True)
    # Shoulder armour: three overlapping nacre plates, each with a ringed spike
    for i, (o, l, wd) in enumerate((((.30, -.10, 1.875), .40, .38), ((.40, -.08, 1.795), .37, .34), ((.51, -.06, 1.695), .32, .28))):
        d, nn = np.array((.75, .12, -.42 - .12 * i)), np.array((.45, -.25, .85))
        g = shell([(-wd * .5, 0), (-wd * .46, l * .30), (-wd * .22, l * .70), (0, l), (wd * .22, l * .70), (wd * .46, l * .30), (wd * .5, 0), (0, -l * .22)], .024, .058, rings=6, res=2, seed=80 + i)
        m.add(g.aim(o, d, nn), 'arm1.L', mirror=True)
        c = np.array(o) + unit(d) * l * .40 + unit(nn) * .058
        g, _ = dense('spike', [c, c + unit(nn) * .07 + unit(d) * .02, c + unit(nn) * .13 + unit(d) * .10], [.034 - .005 * i, .024, 0], 10, 7, 4, .26, '#4a3a86', IVORY, PLUM, chips=1, seed=i)
        m.add(g, 'arm1.L', mirror=True)
    # Forearm: a gold armlet, vambrace plates, an elbow spike
    t = unit(w - b)
    for g in goldband(b * .84 + w * .16, t, .112, 6, w=.026):
        m.add(g, 'arm2.L', mirror=True)
    nn = unit(np.array((.10, .35, 1)) - t * t.dot((.10, .35, 1)))
    for i in range(3):
        o = b + (w - b) * (.30 + .19 * i) + nn * (.105 - .012 * i)
        g = shell(blade(.24 - .02 * i, .17 - .02 * i, .35), .018, .032, rings=6, seed=90 + i).bend_z(.13)
        m.add(g.aim(o, t + nn * .10, nn), 'arm2.L', mirror=True)
    g, _ = dense('elbow', [b - t * .02 + (0, .03, 0), b + (.03, .14, -.02), b + (.10, .30, -.10)], [.062, .040, 0], 14, 8, 6, .24, '#4a3a86', IVORY, PLUM, chips=2, seed=9)
    m.add(g, 'arm2.L', mirror=True)

    # Hand: a scaled palm, five knuckled rays with claws, the web between them, two hooked thumbs
    paths = [finger(q) for q in FING]
    ws = []
    for i in range(5):
        def wf(u, k=i + 1):
            a_, b_ = float(smoothstep(u, .0, .16)), float(smoothstep(u, .28, .52))
            return {'hand.L': 1 - a_, f'fin{k}_1.L': a_ * (1 - b_), f'fin{k}_2.L': a_ * b_}
        ws.append(wf)
    tt = np.linspace(0, 1, 15)[:, None]
    e = b + (.02, .04, -.03)
    paths.append(W + (e - W) * tt + np.array((.10, .02, -.18)) * (tt - tt * tt) * 1.6)
    ws.append(lambda u: {'hand.L': float(1 - smoothstep(u, .0, .3)), 'arm2.L': float(smoothstep(u, .0, .3))})
    torn = {1: (.55, .18), 3: (.4, .14)}
    fan = Fan(paths, ws, lambda i, x: (.905 if i < 4 else .905 - .02 * x) * (1 - .19 * math.sin(math.pi * x)) - (torn[i][1] * float(bell(x, torn[i][0], .13)) if i in torn else 0),
              sag=np.array((0, .06, 0)))
    g, u, t_ = fan.grid(4, 6)
    c = mix(mix(PLUM, VIOLET, smoothstep(u, 0, .3)), CORAL, smoothstep(u, .35, .8))
    g.col[:, :3] = mix(c, '#ffc2b0', smoothstep(u, .82, 1) * .75) * (.78 + .22 * np.cos(2 * np.pi * t_))[:, None]
    m.add(g, mirror=True)
    veins = []
    for i in range(5):
        for k, u0 in enumerate((.20, .40, .60)):
            j = rs_.uniform(-.03, .03)
            for x0 in (.02, .98):
                xm = (x0 * 2 + .5) / 3
                veins.append((i, [(x0, u0 + j), (xm, u0 + j + .07), ((x0 + 1) / 3, u0 + j + .12), (.5, u0 + j + .19)], .009 - .001 * k, .0035, PLUM, '#b12a7c'))
                veins.append((i, [(xm, u0 + j + .07), (xm + (.05 if x0 < .5 else -.05), u0 + j + .15), (xm, u0 + j + .21)], .0045, .0015, '#8a1f78', '#ff86a0'))
        veins.append((i, [(.5, .26), (.5, .55), (.5, .80), (.5, .94)], .0045, .002, '#5a1f8c', '#ff86a0'))
    m.add(fan.strips(veins), mirror=True)
    m.add(fan.rim(.05, 6), mirror=True)
    m.add(fan.discs([(i, .5, .66, [(.060, PLUM), (.048, '#ffd27a'), (.038, '#1fb7c9'), (.025, '#12295e'), (.011, '#eafff9')]) for i in (0, 1, 2)]
                    + [(i, x, u_, [(.013, '#ffd27a')]) for i in range(5) for x, u_ in ((.28, .40), (.72, .48))]), mirror=True)
    for i, (p, w_) in enumerate(zip(paths[:-1], ws)):
        m.add(ray(p, .036, w_, sides=6, joints=5), mirror=True)
        # knuckle caps and a claw with a cuticle at the end of every ray
        dd = unit(p[FJ + 1] - p[FJ - 1])
        nn = unit(np.array((0, .6, .5)) - dd * dd.dot((0, .6, .5)))
        g = shell(blade(.10, .072, .5), .012, .018, rings=5, res=1, seed=100 + i).aim(p[FJ] + nn * .026 - dd * .03, dd, nn)
        m.add(g, f'fin{i + 1}_2.L', mirror=True)
        d2 = unit(p[-1] - p[-4])
        o = p[-3]
        m.add(merge([cone(o, o + d2 * .06 + (0, -.012, 0), o + d2 * .15 + (0, -.060, 0), .021, '#8a5a7a', IVORY, 7)], 'bone', 60), f'fin{i + 1}_2.L', mirror=True)
        m.add(ring(.021, .0075, 7, 4).aim(o, d2).paint(CORAL), f'fin{i + 1}_2.L', mirror=True)
    ax = unit(w - b)
    palm = tube([W - ax * .06, W + ax * .01, W + ax * .07], [(.062, .056), (.070, .060), (.040, .036)], sides=8, res=2)
    m.add(palm.paint(NAVY).surface('scales', .5), 'hand.L', mirror=True)
    out = []
    for i in range(3):                                      # scales run over the wrist on to the rays
        for j in range(9 - i):
            an = 2 * math.pi * (j + .5 * (i % 2)) / (9 - i)
            x = unit(np.cross(ax, (0, 0, 1)))
            nn = x * math.cos(an) + np.cross(ax, x) * math.sin(an)
            up_ = float(smoothstep(nn[1] + nn[2] * .6, -.8, .8))
            out.append(kite(W + ax * (-.045 + .040 * i) + nn * (.064 - .006 * i), ax, nn, .028, .068, mix(TEAL, NAVY, up_), mix(AQUA, '#2f6fc0', up_), .16, lite=True))
    m.add(merge(out, 'skin', 28), 'hand.L', mirror=True)
    for d, l in (((-.35, -1, .12), .23), ((.02, -1, -.45), .20)):
        d = unit(d)
        o = W + d * .035
        g, _ = dense('claw', [o, o + d * l * .5 + (0, 0, .020), o + d * l + (0, 0, -.06)], [.036, .027, 0], 10, 7, 4, .16, '#7a4a78', IVORY, PLUM, seed=4)
        m.add(g, 'hand.L', mirror=True)
        m.add(ring(.037, .011, 10, 5).aim(o + d * .012, d).paint(CORAL), 'hand.L', mirror=True)


def gorget():
    """Nacre breastplate with the second pearl, on the scutes between the fore-fins."""
    s0 = S_ARM + .10
    T, B = C.at('T', s0), C.at('B', s0)
    put = lambda g: m.add(on_spine(g, s0))
    for k, (side, tilt, w, l, ds, da) in enumerate(((1, 62, .15, .36, .10, 34), (-1, 62, .15, .36, .10, -34), (1, 38, .19, .42, .05, 25), (-1, 38, .19, .42, .05, -25), (0, 0, .26, .50, 0, 0))):
        q, nr = C.skin(s0 + ds, -90 + da, .070 - .014 * abs(side))
        d = unit(T * math.cos(math.radians(tilt)) + B * side * math.sin(math.radians(tilt)))
        p = shell([(-w * .5, l * .10), (-w * .30, l * .30), (0, l * .52), (w * .30, l * .30), (w * .5, l * .10), (w * .22, -l * .24), (0, -l * .5), (-w * .22, -l * .24)],
                  .022, .036, rings=6, res=2 if side == 0 else 1, seed=110 + k)
        put(p.bend_z(.34).aim(q, d if side else T, nr))
    q, nr = C.skin(s0 + .015, -90, .128)
    g = ball((.064, .036, .078), 16, 10).aim(q, T, nr)
    g.paint(GLOW).tint(CORE, smoothstep((g.v - q) @ unit(T + nr), .02, .06))
    put(g.use('glow:' + GLOW))
    put(ring(.084, .015, 20, 7).scale(.86, 1, 1).rot(90).aim(q - nr * .010, T, nr).paint(GOLD).use('metal').surface('engraved', .2, .5))
    for a in np.arange(0, 360, 45):                         # beads round the setting
        a = math.radians(a)
        put(ball(.0125, 7, 4).move(*(q - nr * .006 + B * math.cos(a) * .088 + T * math.sin(a) * .104)).paint('#fff3c4').use('metal'))
    # Rune strokes cut into the breastplate, lit from inside
    for sd in (1, -1):
        for k in range(3):
            o = q - T * (.115 + .038 * k) - nr * (.030 + .006 * k)
            g = leaf(.050 - .008 * k, .012, .006, .004, tip=.5, seg=3).aim(o, B * sd + T * .7, nr)
            put(g.paint(GLOW).use('glow:' + GLOW))


# ---------------------------------------------------------------- the sea's leavings: barnacles, coral, a harpoon and its chain
def relics():
    groups = [(near(-.76, -.74, .29), 48, 9), (near(-1.03, -.22, .31), 118, 6), (near(.36, -.95, .24), 60, 5), (near(.52, .28, .87), 150, 7), (near(.0, .9, .46), 60, 6),
              (S_ARM - .25, 160, 6), (near(1.55, .74, .5), 60, 4)]
    for k, (s0, a0, n) in enumerate(groups):
        for i in range(n):
            q = rs_.normal(0, 1, 2)
            r = rs_.uniform(.020, .046) * (1.25 if i == 0 else .85)
            p, nr = C.skin(s0 + q[0] * .075, a0 + math.degrees(q[1] * .060 / C.at('R', s0).mean()), .042)
            m.add(on_spine(barnacle(r, 10 * k + i).aim(p, unit(nr + rs_.normal(0, .18, 3))), s0))
    # Coral: small antlers of pink and orange rooted between the scales
    for k, (s0, a0, h) in enumerate(((near(-.95, -.45, .31), 62, .22), (near(-.62, .82, .36), 120, .26), (near(.6, -.8, .22), 95, .15), (near(.48, .4, .8), 40, .17))):
        q, nr = C.skin(s0, a0, .0)
        rr = np.random.RandomState(40 + k)
        T = C.at('T', s0)
        c0, c1 = ('#c2305f', '#ff9a7a') if k % 2 == 0 else ('#7a2fb0', '#ff9fd0')

        def grow(o, d, l, r, lvl):
            e = o + d * l
            g = tube([o, o + d * l * .5 + rr.normal(0, .010, 3), e], [r, r * .82, r * .70], sides=5, res=1, cap='flat', sharp=180)
            t = smoothstep((g.v - o) @ d, 0, l)
            g.col[:, :3] = mix(c0, c1, .30 * lvl + .35 * t)
            m.add(on_spine(g.surface('leather', .3), s0))
            if lvl == 2:
                m.add(on_spine(ball(r * 1.15, 5, 3).move(*e).paint('#ffe9d0'), s0))
                return
            for j in range(2 + (lvl == 0)):
                grow(e, unit(d + rr.normal(0, .55, 3) + nr * .25), l * rr.uniform(.55, .75), r * .70, lvl + 1)
        grow(q, unit(nr + T * .2), h * .42, .020, 0)
    # A whaler's harpoon, snapped off, with its chain trailing down over the coil
    s0 = near(-.40, -.98, .27)
    q, nr = C.skin(s0, 74, .0)
    T, B = C.at('T', s0), C.at('B', s0)
    d = unit(nr * .80 + T * .42 - B * .30)
    put = lambda g, s=s0: m.add(on_spine(g, s))
    g = tube([q - d * .05, q + d * .16, q + d * .30], [.024, .021, .022], sides=10, res=3, sharp=60)
    put(g.grad('#3a4356', '#8fa3b8', tuple(d)).mottle('#a5512c', 14, .8).use('metal'))
    g = tube([q + d * .28, q + d * .50, q + d * .66], [.030, .031, .029], sides=9, res=5, sharp=60).paint('#7a4e2c')
    x = unit(np.cross(d, (0, 0, 1)))
    top = (g.v - q) @ d > .655
    g.v[top] += d * (rs_.uniform(-.04, .09, top.sum()))[:, None]       # the broken end, in splinters
    g.tint('#d9a871', top * .8)
    put(g.use('cloth').surface('growth', 1.2))
    for t in (.30, .335, .37, .56):
        put(ring(.033, .008, 12, 5).aim(q + d * t, unit(d + x * .12)).paint('#c9b48a' if t < .5 else '#59657a').use('cloth' if t < .5 else 'metal'))
    put(ring(.040, .010, 14, 6).aim(q + d * .24 + x * .045, x).paint('#6f8096').use('metal'))
    # Its links lie on the hide, from the harpoon over the outer flank to the floor; the last one is broken
    n = 13
    for i in range(n):
        t = i / (n - 1)
        a, s = 74 - 122 * t ** .9, s0 - .10 - .16 * t + .02 * math.sin(i * 1.7)
        p, n1 = C.skin(s, a, .072 if i % 2 else .060)
        dr = unit(C.skin(s - .012, a - 9, .066)[0] - p)
        g = ring(.030, .0095, 10, 5)
        g.v[:, 0] *= 1.55
        if i == n - 1:
            g.f = [f for f in g.f if g.v[list(f)].mean(0)[0] < .022]
        # a link lies along the chain: its long axis (x) runs down the flank
        nn = n1 if i % 2 else np.cross(n1, dr)
        g.aim(p, nn, np.cross(nn, dr))
        put(g.paint('#7f90a6').mottle('#a5512c', 18, .85, seed=i).use('metal'), s)
    # An old scar where the iron went in
    out = []
    for k in range(9):
        an = 2 * math.pi * k / 9
        u_ = T * math.cos(an) + np.cross(nr, T) * math.sin(an)
        out.append(flake(q + u_ * .030 + nr * .035, u_, nr, .016, .050, '#7a1f4a', PINK, .1))
    put(merge(out, 'skin', 40))


forefin()
gorget()
relics()

# ---------------------------------------------------------------- motion
# Every clip is a function of the frame that fills in one set of controls; pose() turns them into bone rotations.
# The raised body is steered by six stations along it: the bones follow the curve through them, so the base never slips.
_I = np.eye(3)


def turn(axis, deg):
    """Rotation matrix about any axis."""
    return np.array(Matrix.Rotation(math.radians(deg), 3, Vector(tuple(axis))))


def swing(a, b):
    a, b = unit(a), unit(b)
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


eul = lambda R: tuple(math.degrees(x) for x in Matrix(np.asarray(R).tolist()).to_euler('XYZ'))
about = lambda axis, deg: eul(turn(axis, deg))


def track(f, keys):
    """Value at frame f through {frame: number or tuple}: smooth, never overshoots, rests at the extremes."""
    fr = sorted(keys)
    v = np.array([np.atleast_1d(np.asarray(keys[k], float)).ravel() for k in fr])
    shape = np.shape(keys[fr[0]])
    f = min(max(f, fr[0]), fr[-1])
    if len(fr) == 1:
        return v[0].reshape(shape) if shape else float(v[0, 0])
    x = np.array(fr, float)
    h = np.diff(x)
    d = np.diff(v, axis=0) / h[:, None]
    s = np.zeros_like(v)
    for i in range(1, len(fr) - 1):
        a, b = d[i - 1], d[i]
        s[i] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(fr) - 2)
    t = (f - x[i]) / h[i]
    o = (2 * t ** 3 - 3 * t ** 2 + 1) * v[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * s[i] + (3 * t ** 2 - 2 * t ** 3) * v[i + 1] + (t ** 3 - t ** 2) * h[i] * s[i + 1]
    return o.reshape(shape) if shape else float(o[0])


UD = np.linspace(0, 1, 121)
SD = S_RISE + UD * (C.L - S_RISE)
REST = C.at('P', SD)                                        # the raised body at rest
US = np.linspace(0, 1, 6)
ST0 = np.stack([np.interp(US, UD, REST[:, k]) for k in range(3)], 1)     # its six stations
NJ = J[NT + NC:]                                            # neck joints
NL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(NJ, axis=0), axis=1))])
ND = unit(np.diff(NJ, axis=0))
HEAD0 = hp((0, 0, 0))
MOUTH0 = hp((0, -.80, -.13))
sin = lambda x: math.sin(2 * math.pi * x)


def raised(st):
    """Stations -> world turn of every neck bone, and the place of the skull joint."""
    off = np.asarray(st, float) - ST0
    q = REST + np.stack([np.interp(UD, np.linspace(0, 1, 51), o) for o in spline(off, 10).T], 1)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])

    def on(a):
        if a <= d[-1]:
            return np.array([np.interp(a, d, q[:, k]) for k in range(3)])
        return q[-1] + unit(q[-1] - q[-4]) * (a - d[-1])
    D, p, base = [], NJ[0].copy(), []
    for i in range(NN):
        base.append(p)
        D.append(swing(ND[i], on(NL[i + 1]) - on(NL[i])))
        p = p + D[-1] @ (NJ[i + 1] - NJ[i])
    return D, p + D[-1] @ (HEAD0 - NJ[-1]), base


def reach(at, goal, side):
    """World turns of the two arm bones that bring the wrist to a point, elbow out and down."""
    A = [np.array((side, 1, 1)) * q for q in ARM]
    a, b = np.linalg.norm(A[1] - A[0]), np.linalg.norm(A[2] - A[1])
    d = np.asarray(goal, float) - at
    r = min(np.linalg.norm(d), (a + b) * .995)
    d = unit(d)
    x = (a * a - b * b + r * r) / (2 * r)
    out = np.array((side * 1.0, .35, -.75))
    e = at + d * x + unit(out - d * out.dot(d)) * math.sqrt(max(a * a - x * x, 0))
    return swing(A[1] - A[0], e - at), swing(A[2] - A[1], at + d * r - e)


def blend(A, B, w):
    qa, qb = Matrix(np.asarray(A).tolist()).to_quaternion(), Matrix(np.asarray(B).tolist()).to_quaternion()
    return np.array(qa.slerp(qb, w).to_matrix())


mat = lambda r: np.array(Euler([math.radians(a) for a in r], 'XYZ').to_matrix())


def pose(st=ST0, head=(0, 0, 0), jaw=0., flare=0., cup=0., ripple=1., ph=0., tight=0., arms=((0,) * 8, (0,) * 8), tail=0., flick=0.,
         drag=0., lid=0., lick=0., sway=1., shake=0., brace=None):
    """One frame. ph: phase of the slow idle cycle (0..1). Angles in degrees.
    arms: left and right (raise, forward, twist, elbow up, elbow in, wrist forward, spread, curl).
    brace: (0..1, left and right wrist in the air, left and right turn of the hand) - fins held out as a shield."""
    P = {}
    st = np.array(st, float)
    # Hypnotic sway: a wave that climbs the raised body, wider towards the head
    for i, u in enumerate(US):
        a = sway * min(u * 1.6, 1) * u
        st[i] += (a * .23 * sin(ph - .55 * u), a * .07 * sin(2 * ph - .3 * u), -a * .05 * (.5 - .5 * math.cos(4 * math.pi * (ph - .2 * u))))
    D, top, base = raised(st)
    prev = _I
    for i in range(NN):
        P[NECK[i]] = dict(rot=eul(prev.T @ D[i]))
        prev = D[i]
    yaw = head[1] - 7 * sway * sin(ph - .62)
    H = turn((0, 0, 1), yaw) @ turn((0, 1, 0), head[2] + 5 * sway * sin(ph - .75)) @ turn((1, 0, 0), head[0] + 2.5 * sway * sin(2 * ph - .4))
    P['head'] = dict(rot=eul(prev.T @ H))
    P['jaw'] = (jaw + 2.5 * sway * sin(2 * ph - .5), 0, 0)
    for i in (1, 2, 3):
        P[f'tongue{i}'] = (-lick * (.3 + .35 * i) + 3 * ripple * sin(2 * ph - .15 * i), 0, 5 * ripple * sin(ph - .2 * i))
    for q in '.L', '.R':
        P['lid' + q] = dict(rot=eul(_mir(turn(hv(EA), lid), q)))
    # Frill: every rib swings about its own hinge; light and quick at the tip, a beat behind at the root
    for i, (ang, _) in enumerate(RIBS):
        k = (.30, .25, .62, 1, 1, .9)[i]
        kc = (.20, .15, .50, 1, 1.05, 1)[i]
        for q in ('',) if i == 0 else ('.L', '.R'):
            a = math.radians(ang)
            ax = hv(np.cross((math.cos(a), 0, math.sin(a)), (0, -1, 0)))
            w = ripple * (sin(2 * ph - .13 * i - (.1 if q == '.R' else 0)))
            w2 = ripple * (sin(2 * ph - .13 * i - .16 - (.1 if q == '.R' else 0)))
            P[f'frill{i}_1{q}'] = dict(rot=eul(_mir(turn(ax, flare * k + cup * kc + 4.5 * w * k + shake * (1 if i % 2 else -1)), q)))
            P[f'frill{i}_2{q}'] = dict(rot=eul(_mir(turn(ax, .55 * flare * k + .75 * cup * kc + 8 * w2 * max(k, .5) - drag * .35), q)))
    # Barbels trail behind the head
    for q, s in (('.L', 1), ('.R', -1)):
        for i in range(1, 5):
            P[f'barb{i}{q}'] = (drag * .04 + 6 * ripple * sin(ph - .12 * i), 0, s * (drag * .45 + 7 * ripple * sin(ph - .15 * i + .1 * s)))
        for i in (1, 2):
            P[f'whisk{i}{q}'] = (drag * .4 + 8 * ripple * sin(ph - .2 * i), 0, s * 6 * ripple * sin(ph - .2 * i + .2))
    # Sail leans against the sway
    for i in SAILB:
        P[f'sail{i + 1}'] = dict(rot=about(ND[i], 11 * ripple * sin(2 * ph - .13 * i) * (1 if sway else .6)))
    # Fore-fins
    for (up, fw, tw, eu, ei, wr, sp, cu), q, s in zip(arms, ('.L', '.R'), (0, .12)):
        w = ripple * sin(ph - .15 - s)
        w2 = ripple * sin(ph - .3 - s)
        P['arm1' + q] = _m((tw, -up - 5 * w, -fw + 3 * w2), q)
        P['arm2' + q] = _m((0, -eu - 5 * w2, -ei), q)
        P['hand' + q] = _m((0, 4 * w2, -wr - 7 * w2), q)
        if brace and brace[0] > 0:
            k, sg = int(q == '.R'), 1 if q == '.L' else -1
            si = NECK.index(SHOULDER)
            sh = base[si] + D[si] @ (np.array((sg, 1, 1)) * ARM[0] - NJ[si])
            r1, r2 = reach(sh, brace[1][k], sg)
            rh = mat(brace[2][k]) @ turn((0, 0, 1), sg * 3 * w2)
            for n, R in (('arm1', D[si].T @ r1), ('arm2', r1.T @ r2), ('hand', r2.T @ rh)):
                P[n + q] = dict(rot=eul(blend(mat(P[n + q]), R, brace[0])))
        for i, v in enumerate(FING):
            d = unit(v)
            a1 = (i - 2) * sp                               # closes or opens the fan, in its own plane
            ax = unit(np.cross(d, (0, -1, 0)))
            r = ripple * sin(ph * 2 - .11 * i - s)
            r2 = ripple * sin(ph * 2 - .11 * i - .18 - s)
            P[f'fin{i + 1}_1{q}'] = dict(rot=eul(_mir(turn(ax, cu * .5 + 3.5 * r) @ turn((0, 1, 0), a1), q)))
            P[f'fin{i + 1}_2{q}'] = dict(rot=eul(_mir(turn(ax, cu * .8 + 7 * r2 - drag * .25), q)))
    # Ground coil: breathing that travels along it; tight pulls it in and up
    for i in range(NC):
        p = (J[NT + i] + J[NT + i + 1]) / 2
        rad = unit(np.array((p[0], p[1], 0)))
        e = min((i + .5) / 2, (NC - i - .5) / 2.5, 1)
        b = sin(ph - .09 * i)
        grow = 1 + .022 * sway * b * e + .035 * tight * e
        P[f'coil{i + 1}'] = dict(loc=tuple((-rad * (.075 * tight + .010 * sway * b) * e + (0, 0, max(grow - 1, 0) * .30)) * K), scale=(grow, 1, grow))
    # Tail: a slow whip with a flick at the tip
    for i in range(1, NT + 1):
        a = (1.5 + 1.1 * i)
        P[f'tail{i}'] = (a * ripple * sin(ph - .10 * i - .1) * .7 - tail * .8, a * ripple * sin(ph - .10 * i) + flick * (i / NT) ** 2, a * ripple * .5 * sin(ph - .1 * i + .2))
    nn = np.cross(TD, TS)
    for n, sg in (('flukeA', 1), ('flukeB', -1)):
        ax = unit(np.cross(unit(TD + TS * sg * 1.1), nn))
        w = 9 * ripple * sin(2 * ph - .3) + flick * .7
        P[n + '1'] = dict(rot=about(ax, w))
        P[n + '2'] = dict(rot=about(ax, 12 * ripple * sin(2 * ph - .48) + flick * .9))
    return P, top + H @ (MOUTH0 - HEAD0), H


hv = lambda v: np.asarray(v, float) @ _hr.T
_F = np.diag([-1., 1, 1])
_mir = lambda R, q: _F @ R @ _F if q == '.R' else R
_m = lambda r, q: (r[0], -r[1], -r[2]) if q == '.R' else r

# raise, forward, twist, elbow up, elbow in, wrist, spread, curl
READY = ((-14, 30, 10, 26, 22, 10, 0, 6), (26, 12, 0, 30, 26, 14, 3, 6))


# ---------------------------------------------------------------- poses of the two actions
# Six stations along the raised body: draw back, strike, recoil, guard, and the guard struck.
BACKED = np.array([(-.05, .97, .46), (.47, .72, .70), (.60, .40, 1.06), (.22, .02, 1.50), (.0, .80, 1.84), (.0, .58, 2.48)])
STRUCK = np.array([(-.05, .97, .46), (.44, .56, .70), (.36, -.08, 1.00), (.05, -.58, 1.32), (.0, -1.00, 1.66), (.0, -1.42, 2.02)])
RECOIL = np.array([(-.05, .97, .46), (.46, .66, .69), (.50, .16, 1.04), (.10, -.18, 1.49), (.0, .34, 1.98), (.0, .24, 2.58)])
GUARDED = np.array([(-.05, .97, .46), (.48, .66, .68), (.60, .16, .96), (.16, -.36, 1.28), (.0, .30, 1.56), (.0, .10, 2.06)])
JOLTED = GUARDED + np.array([(0, 0, 0), (0, .02, 0), (.02, .06, -.02), (.0, .14, -.05), (0, .22, -.10), (0, .26, -.12)])
HEAD_HIT = (-32, 0, 0)

# ---------------------------------------------------------------- water
FOAM, SEA, INK = '#f4ffff', '#1f8be6', '#0f3fae'


def paint4(c, a):
    c = col3(c)
    a = np.asarray(a, float)
    n = max(len(c) if c.ndim > 1 else 1, a.size)
    return np.concatenate([np.broadcast_to(c, (n, 3)), np.broadcast_to(a.reshape(-1, 1), (n, 1))], 1)


def water(items):
    """Join (vertices, faces, rgba) pieces into one effect part."""
    v, f, c, k = [], [], [], 0
    for a, b, q in items:
        v.append(a), c.append(np.broadcast_to(q, (len(a), 4)))
        f += [tuple(int(i) + k for i in p) for p in b]
        k += len(a)
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx')


def brush(P, side, w, edge=FOAM, body=GLOW, tail=SEA, a=(1, .8, 0), closed=False):
    """A brush stroke of water: a ribbon along P, w wide at each point, white on one edge and thinning out at the other."""
    P, side = np.asarray(P, float), np.asarray(side, float)
    n = len(P)
    w = np.broadcast_to(np.asarray(w, float), (n,))[:, None]
    t = np.linspace(0, 1, n)
    fade = np.ones(n) if closed else np.minimum(1, np.minimum(t, 1 - t) * 9 + .02)
    v = np.stack([P + side * w, P + side * w * .45, P - side * w], 1).reshape(-1, 3)
    c = np.stack([paint4(q, np.full(n, al) * fade) for q, al in zip((edge, body, tail), a)], 1).reshape(-1, 4)
    f = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        f += [(3 * i + k, 3 * j + k, 3 * j + k + 1, 3 * i + k + 1) for k in (0, 1)]
    return v, f, c


def hose(n, sides, L, r, col, alpha):
    """A see-through skin round the -Y axis. r, col and alpha are functions of (0..1 along, angle)."""
    t, an = [q.ravel() for q in np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 2 * np.pi, sides, endpoint=False), indexing='ij')]
    q = r(t, an)
    v = np.stack([q * np.cos(an), -L * t, q * np.sin(an)], 1)
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
    return v, f, paint4(col(t, an), alpha(t, an))


def drop(p, d, r, long=2.2, c=AQUA, a=1.0):
    """A teardrop flying along d: bright round nose, drawn-out tail."""
    d = unit(d)
    x = unit(np.cross(d, (.31, .2, .93)))
    y = np.cross(d, x)
    p = np.asarray(p, float)
    v = np.array([p + d * r] + [p + (x * math.cos(q) + y * math.sin(q)) * r * .8 for q in np.arange(4) * math.pi / 2] + [p - d * r * long])
    f = [(0, 1 + i, 1 + (i + 1) % 4) for i in range(4)] + [(5, 1 + (i + 1) % 4, 1 + i) for i in range(4)]
    return v, f, np.vstack([paint4(FOAM, a), paint4(np.array([col3(FOAM), col3(c), col3(c), col3(mix(c, SEA, .5))]), a), paint4(SEA, a * .15)])


def puff(p, r, nr=(0, 0, 1), c=FOAM, a=.5, n=8):
    """A soft round of mist."""
    x = unit(np.cross(nr, (.2, .35, .9)))
    y = np.cross(unit(nr), x)
    q = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = np.vstack([p, np.asarray(p) + r * (np.cos(q)[:, None] * x + np.sin(q)[:, None] * y)])
    return v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], paint4(c, np.r_[a, np.zeros(n)])


def blob(p, r, c=FOAM, shade='#9fe9f2', a=.95):
    """A lump of foam: white above, aqua below."""
    g = ball(r, 5, 3)
    q = g.v / r
    return g.v + p, g.f, paint4(mix(shade, c, smoothstep(q[:, 2], -.7, .4)), a)


def petal(o, d, up, l, w, curl, c0=SEA, c1=FOAM, a0=.25, a1=1.0, n=6):
    """One tongue of a splash: springs from o along d, bends towards up, ends in a point."""
    d, up = unit(d), unit(up)
    t = np.linspace(0, 1, n)[:, None]
    P = np.asarray(o, float) + d * l * (t - .22 * curl * t ** 2) + up * l * curl * t ** 2
    side = unit(np.cross(d, up))
    ww = w * (np.sin(np.pi * (.18 + .82 * t[:, 0]) ** .9) ** .8 + .02)
    v = np.stack([P - side * ww[:, None], P + (d - up * .4) * ww[:, None] * .35, P + side * ww[:, None]], 1).reshape(-1, 3)
    al = a0 + (a1 - a0) * t[:, 0]
    c = np.stack([paint4(mix(c0, c1, np.clip(t[:, 0] * 1.5, 0, 1)), al), paint4(mix(mix(c0, INK, .25), mix(c1, GLOW, .6), t[:, 0]), al * .85), paint4(mix(c0, c1, np.clip(t[:, 0] * 1.5, 0, 1)), al)], 1).reshape(-1, 4)
    f = [(3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k) for i in range(n - 1) for k in (0, 1)]
    return v, f, c


def fxbone(name, at, d=(0, -1, 0), l=.4):
    m.bone(name, at, np.asarray(at, float) + np.asarray(d, float) * l, 'root')
    return name


rw = np.random.RandomState(31)
TAU = 2 * math.pi
_, _top, _H = pose(STRUCK, HEAD_HIT, sway=0, ripple=0)
MUZZLE = np.array((0, -.42, -.15))                          # in the throat, in head space
throat = lambda top, H: top + H @ (hp(MUZZLE) - HEAD0)
_, HEADP, _ = pose(STRUCK, HEAD_HIT, sway=0, ripple=0)


def skull_at(**kw):
    """Pose, and where the throat is, for fx that must stay with the mouth."""
    P, mouth, H = pose(**kw)
    return P, mouth + H @ (hp(MUZZLE) - MOUTH0), H


M0 = skull_at(st=STRUCK, head=HEAD_HIT, sway=0, ripple=0)[1]
AIM = np.array((0, -6.35 / K, 1.50 / K))                    # where the jet lands: 6.35 m in front, 1.5 m up
JL = float(np.linalg.norm(AIM - M0))
JD = unit(AIM - M0)
JR = swing((0, -1, 0), JD)

place = lambda p, at=M0: np.asarray(p) @ JR.T + at


def jetpart(bone, items, at=M0):
    g = water(items)
    g.v = place(g.v, at)
    m.add(g, fxbone(bone, at, JD))


def jet_fx():
    # Drawn in this order, one over the other: dark outside first, white core last
    wide = lambda t: .13 + .34 * t ** .8
    end = lambda t: np.minimum(1, (1 - t) * 6) * np.minimum(1, t * 14 + .25)
    flute = lambda t, a, k, turns: .5 + .5 * np.cos(k * a - TAU * turns * t)
    jetpart('fx_outer', [hose(24, 12, JL * 1.02, lambda t, a: wide(t) * (1 + .30 * flute(t, a, 3, 5)),
                              lambda t, a: mix(INK, SEA, flute(t, a, 3, 5) ** 2), lambda t, a: (.22 + .50 * flute(t, a, 3, 5)) * end(t))])
    jetpart('fx_sheath', [hose(22, 10, JL, lambda t, a: wide(t) * (.62 + .20 * flute(t, a, 2, -6)),
                               lambda t, a: mix(SEA, AQUA, flute(t, a, 2, -6)), lambda t, a: (.40 + .45 * flute(t, a, 2, -6)) * end(t))])
    # Corkscrew: three ribbons wound round the jet, widening towards the target
    cork = []
    for k in range(3):
        t = np.linspace(.03, .97, 40)
        a = TAU * (2.6 * t ** .85 + k / 3)
        rad = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
        q = wide(t) * 1.22 + .07 + .05 * np.sin(2.3 * a + k) + .03 * np.sin(5 * a)
        cork.append(brush(rad * q[:, None] - np.outer(t * JL, (0, 1, 0)), unit(np.array((0, 1.0, 0)) + rad * .30), (.035 + .085 * t) * (1 + .45 * np.sin(3 * a + k)), a=(1, .85, .05)))
    jetpart('fx_cork', cork)
    jetpart('fx_core', [hose(20, 8, JL * .985, lambda t, a: wide(t) * (.30 + .06 * np.cos(2 * a + TAU * 7 * t)) * np.minimum(1, (1 - t) * 9 + .1),
                             lambda t, a: mix('#ffffff', CORE, t), lambda t, a: np.minimum(1, (1 - t) * 12) * .97)])
    # Foam edge: collars of torn foam that race down the jet, and lumps that ride on its crests
    foam = []
    for u in (.10, .32, .56, .80):
        n = 9
        for i in range(n):
            a = TAU * (i + rw.uniform(-.25, .25)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            foam.append(petal(d * wide(u) * 1.05 + (0, -JL * u, 0), d * .55 + (0, .8, 0), d, wide(u) * rw.uniform(.6, 1.15), .030 + .05 * u, .5, AQUA, FOAM, .1, .95, n=4))
    for i in range(20):
        u, a = rw.uniform(.08, .97), rw.uniform(0, TAU)
        d = np.array((math.cos(a), 0, math.sin(a)))
        foam.append(drop(d * wide(u) * rw.uniform(1.0, 1.35) + (0, -JL * u, 0), d * .25 + (0, -1, 0), rw.uniform(.014, .026) * (1 + 1.6 * u), 3.5, AQUA))
    jetpart('fx_foam', foam)
    drops = []
    for i in range(46):
        u, a = rw.uniform(.05, 1.0), rw.uniform(0, TAU)
        d = np.array((math.cos(a), 0, math.sin(a)))
        drops.append(drop(d * (wide(u) * rw.uniform(1.4, 2.5) + .05) + (0, -JL * u, 0), d * rw.uniform(.1, .5) + (0, -1, 0), rw.uniform(.014, .036), rw.uniform(2, 4.5), rw.choice([AQUA, GLOW, SEA])))
    jetpart('fx_drops', drops)
    # Muzzle burst
    burst = []
    for lay, (n, l, c) in enumerate(((9, .55, SEA), (7, .42, GLOW), (8, .26, FOAM))):
        for i in range(n):
            a = TAU * (i + .3 * lay + rw.uniform(-.2, .2)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            burst.append(petal(d * .06 + (0, -.30, 0), d * (1 - .2 * lay) + (0, -.7 - .3 * lay, 0), (0, 1, 0), l * rw.uniform(.8, 1.3), .055, .35, c, FOAM, .3, .95, n=4))
    jetpart('fx_burst', burst)
    # Charge: a bead of light in the throat with currents round it, and water drawn in from the air
    ch = [puff((0, -.12, 0), .42, (0, 1, 0), GLOW, .55, 12)]
    g = ball(.105, 10, 6)
    ch.append((g.v + (0, -.12, 0), g.f, paint4(mix(GLOW, '#ffffff', smoothstep(-g.v[:, 1], -.10, .06)), .95)))
    for k in range(4):
        t = np.linspace(0, 1, 14)
        a = TAU * (.62 * t + k / 4)
        q = .15 + .20 * t
        ch.append(brush(np.stack([q * np.cos(a), -.12 - .10 * np.sin(a * 2 + k), q * np.sin(a)], 1), np.stack([np.cos(a), .3 + 0 * a, np.sin(a)], 1), .035 * np.sin(np.pi * t) + .004, a=(1, .8, .2)))
    jetpart('fx_charge', ch)
    ga = []
    for i in range(26):
        d = unit(rw.normal(size=3) * (1, .8, 1) + (0, -.5, 0))
        ga.append(drop(d * rw.uniform(.55, 1.15), -d, rw.uniform(.014, .030), rw.uniform(3, 6), rw.choice([AQUA, GLOW]), .95))
    jetpart('fx_gather', ga)
    # Splash crown where it lands, thrown out sideways and back; its drops and its mist move on their own
    mist = [puff(np.array((math.cos(a) * q, rw.uniform(-.1, .25), math.sin(a) * q)), rw.uniform(.34, .60), unit((math.cos(a) * .9, rw.uniform(.5, 1.2), math.sin(a) * .9)), mix(FOAM, AQUA, rw.uniform(0, .5)), .45, 9)
            for a, q in ((TAU * (i + rw.uniform(-.3, .3)) / 14, rw.uniform(.55, .85)) for i in range(14))]
    a = np.linspace(0, TAU, 28, endpoint=False)
    rad = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    mist.append(brush(rad * (1.0 + .05 * np.sin(5 * a))[:, None], rad, .10 + .04 * np.sin(3 * a + 1), a=(.9, .5, 0), closed=True))
    jetpart('fx_mist', mist, AIM)
    crown = []
    for lay, (n, l, w, back, c) in enumerate(((15, 1.15, .115, .45, INK), (13, .86, .10, .85, SEA), (9, .52, .080, 1.4, GLOW))):
        for i in range(n):
            a = TAU * (i + .5 * lay + rw.uniform(-.25, .25)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            up = 1.18 if math.sin(a) > 0 else .88
            crown.append(petal(d * .10, d + (0, back * .35, 0), (0, 1, 0), l * up * rw.uniform(.75, 1.25), w, .50 + .1 * lay, c, FOAM, .80, 1, n=6))
    for i in range(12):                                     # white heart, spiky rather than round
        a = TAU * (i + rw.uniform(-.25, .25)) / 12
        d = np.array((math.cos(a), 0, math.sin(a)))
        crown.append(petal(d * -.06, d + (0, rw.uniform(-.5, .3), 0), (0, 1, 0), rw.uniform(.26, .52), .085, .2, '#ffffff', '#ffffff', 1, .9, n=4))
    jetpart('fx_crown', crown, AIM)
    sp = []
    for i in range(42):
        a = rw.uniform(0, TAU)
        d = np.array((math.cos(a), rw.uniform(.15, .8), math.sin(a)))
        sp.append(drop(d * rw.uniform(.8, 1.45), d, rw.uniform(.020, .050), rw.uniform(1.6, 3), rw.choice([AQUA, GLOW, SEA])))
    jetpart('fx_spray', sp, AIM)


# The whirlpool stands round the whole coil
WC = np.array((.20, .10, 0))
wall_r = lambda z: 2.12 + .10 * z + .16 * (np.asarray(z) - 1.0) ** 2


def whirl_fx():
    def rnd(a, z, r=None):
        r = wall_r(z) if r is None else r
        return np.stack([np.cos(a) * r, np.sin(a) * r, np.broadcast_to(z, np.shape(a))], -1)

    def put(bone, items):
        g = water(items)
        g.v = g.v + WC
        m.add(g, fxbone(bone, WC, (0, 0, 1)))

    def strokes(levels, sgn, seed):
        """Rings of brush strokes that climb a little as they run round, each tapering to a point."""
        out = []
        for z, w, n, c in levels:
            for k in range(n):
                t = np.linspace(0, 1, 26 if n < 3 else 18)
                a = sgn * TAU * (t * (.90 / n) + k / n + seed * z)
                zz = z + .26 * (t - .5) + .05 * np.sin(3 * a)
                P = rnd(a, zz, wall_r(zz) + .10 * np.sin(2 * a + z))
                out.append(brush(P, np.tile((0, 0, 1.0), (len(t), 1)), w * np.sin(np.pi * t ** .7) ** .8 + .008, *c, a=(1, .78, .10)))
        return out
    # Veil: thin standing sheet of water with streaks, so the monster still shows through
    n, h = 44, 5
    a, z = [q.ravel() for q in np.meshgrid(np.linspace(0, TAU, n, endpoint=False), np.linspace(0, 1, h), indexing='ij')]
    zz = z * (1.50 + .22 * np.sin(3 * a) + .10 * np.sin(7 * a + 1))
    st = .5 + .5 * np.sin(6 * a + 4 * z)
    veil = (rnd(a, zz) * (.97, .97, 1), [(i * h + j, ((i + 1) % n) * h + j, ((i + 1) % n) * h + j + 1, i * h + j + 1) for i in range(n) for j in range(h - 1)],
            paint4(mix(INK, mix(SEA, AQUA, st), z), (.60 - .42 * z) * (.45 + .55 * st)))
    put('fx_veil', [veil])
    put('fx_wallA', strokes(((.16, .15, 3, (FOAM, SEA, INK)), (.80, .15, 2, (FOAM, GLOW, SEA)), (1.50, .10, 3, (FOAM, AQUA, SEA))), 1, .13))
    put('fx_wallB', strokes(((.46, .13, 3, (FOAM, AQUA, INK)), (1.16, .13, 2, (FOAM, SEA, INK))), -1, .37))
    # Crest: foam that curls over the top edge, with lumps in between
    cr = []
    for i in range(24):
        a = TAU * (i + rw.uniform(-.3, .3)) / 24
        d = np.array((math.cos(a), math.sin(a), 0))
        tan = np.array((-d[1], d[0], 0))
        z = 1.62 + .14 * math.sin(3 * a) + rw.uniform(-.05, .05)
        l = rw.uniform(.26, .46)
        cr.append(petal(rnd(a, z), tan * .8 + (0, 0, 1), tan * .7 + d * .5 - (0, 0, .4), l, l * .24, .75, SEA, FOAM, .35, 1, n=5))
        if i % 2:
            cr.append(blob(rnd(a + .1, z + .02), rw.uniform(.022, .038)))
    put('fx_crest', cr)
    # Small fish that are carried round, and bubbles
    fish = []
    for k in range(7):
        a = TAU * (k + rw.uniform(-.25, .25)) / 7
        z = (.62, 1.28, .95)[k % 3] + rw.uniform(-.08, .08)
        c0, c1 = ((GOLD, CORAL), (PINK, VIOLET), (FOAM, AQUA))[k % 3]
        l = rw.uniform(.17, .24)
        x = np.array((-math.sin(a), math.cos(a), 0))
        y = np.array((math.cos(a), math.sin(a), 0))
        o = rnd(a, z) + y * .12
        up = np.array((0, 0, 1.0))
        rows = [(1.0, .02, .02), (.55, .30, .16), (.0, .36, .19), (-.55, .16, .09), (-.85, .05, .03)]
        v = np.array([o + l * (x * s + up * hh * q[0] + y * w * q[1]) for s, hh, w in rows for q in ((1, 0), (0, 1), (-1, 0), (0, -1))])
        f = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(4) for j in range(4)]
        col = np.vstack([paint4(np.array([col3(c1), col3(c0), col3(FOAM), col3(c0)]), 1) for _ in rows])
        fish.append((v, f, col))
        fins = np.array([o + l * (x * s + up * q) for s, q in ((-.80, 0), (-1.45, .42), (-1.20, 0), (-1.45, -.42), (.25, .34), (-.30, .70), (-.45, .24))])
        fish.append((fins, [(0, 1, 2), (0, 2, 3), (4, 5, 6)], paint4(np.array([col3(c) for c in (c0, c1, c0, c1, c0, c1, c1)]), .95)))
        g = ball(l * .080, 4, 3)
        for sg in (1, -1):
            fish.append((g.v + o + l * (x * .62 + up * .08 + y * sg * .13), g.f, paint4(INK, 1)))
    for i in range(16):
        a, z = rw.uniform(0, TAU), rw.uniform(.2, 1.5)
        fish.append(blob(rnd(a, z) * (.96, .96, 1), rw.uniform(.012, .026), CORE, AQUA, .8))
    put('fx_fish', fish)
    ri = []
    for a in rw.uniform(0, TAU, 54):
        z = rw.uniform(.9, 2.2)
        d = np.array((-math.sin(a), math.cos(a), rw.uniform(.6, 1.6)))
        ri.append(drop(rnd(a, z, wall_r(1.4) + rw.uniform(-.15, .28)), d, rw.uniform(.016, .036), rw.uniform(1.8, 3.5), rw.choice([AQUA, GLOW, SEA])))
    put('fx_rain', ri)
    gr = []
    for r, w, al in ((2.42, .16, .8), (2.80, .10, .55)):
        a = np.linspace(0, TAU, 40, endpoint=False)
        d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        q = r + .06 * np.sin(5 * a + r)
        gr.append(brush(d * q[:, None] + (0, 0, .03), d, w * (1 + .4 * np.sin(4 * a)), a=(al, al * .6, 0), closed=True))
    for i in range(20):
        a = TAU * (i + rw.uniform(-.4, .4)) / 20
        d = np.array((math.cos(a), math.sin(a), 0))
        gr.append(petal(d * 2.25 + (0, 0, .02), d + (0, 0, .5), (0, 0, 1), rw.uniform(.22, .42), .07, .3, SEA, FOAM, .3, .95, n=4))
    put('fx_ground', gr)
    # The blow lands on the front of the wall
    o = WC + np.array((-.10, -wall_r(1.45) - .06, 1.45))
    ba = [puff((0, -.02, 0), .85, (0, 1, 0), GLOW, .6, 14)]
    for lay, (n, l, w, c) in enumerate(((15, 1.0, .080, SEA), (12, .62, .062, GLOW))):
        for i in range(n):
            a = TAU * (i + .5 * lay + rw.uniform(-.25, .25)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            ba.append(petal(d * .12, d + (0, -.25 - .3 * lay, 0), np.array((-d[2], -.3, d[0])) * (.6 if i % 2 else -.6) - (0, 0, .7), l * rw.uniform(.55, 1.35), w, .42, c, FOAM, .45, 1, n=6))
    a = np.linspace(0, TAU, 40, endpoint=False)
    rad = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    for r, w in ((.62, .07), (1.12, .05)):
        ba.append(brush(rad * r * (1 + .02 * np.sin(9 * a))[:, None] - (0, .05, 0), rad, w * (1 + .55 * np.sin(4 * a + r)), a=(1, .7, 0), closed=True))
    for i in range(10):
        a = TAU * (i + rw.uniform(-.2, .2)) / 10
        d = np.array((math.cos(a), 0, math.sin(a)))
        ba.append(petal((0, -.10, 0) - d * .04, d + (0, -.2, 0), (0, -1, 0), rw.uniform(.22, .55), .075, .1, '#ffffff', '#ffffff', 1, .9, n=4))
    for i in range(22):
        a = rw.uniform(0, TAU)
        d = np.array((math.cos(a), rw.uniform(-.8, -.1), math.sin(a)))
        ba.append(drop(d * rw.uniform(.7, 1.35), d, rw.uniform(.020, .045), 2.4, rw.choice([AQUA, GLOW])))
    g = water(ba)
    g.v = g.v + o
    m.add(g, fxbone('fx_bash', o))


jet_fx()
whirl_fx()



# ---------------------------------------------------------------- clips
def clip(name, L, fn, step=2, fine=(), **kw):
    """Bake a clip: fn(frame) -> pose dict."""
    fr = sorted(set(range(0, L, step)) | {L} | {f for a, b in fine for f in range(a, b + 1)})
    keys = {f: fn(f) for f in fr}
    for b in {b for P in keys.values() for b in P if b.startswith('fx')}:
        on = [i for i, f in enumerate(fr) if b in keys[f]]
        for i in range(len(fr)):                            # stay hidden right up to the first frame, and after the last
            if b not in keys[fr[i]] and (i + 1 in on or i - 1 in on):
                keys[fr[i]][b] = dict(keys[fr[i + 1 if i + 1 in on else i - 1]][b], scale=.001)
    m.clip(name, L, keys, **kw)


def fxset(P, bone, scale, at=None, R=_I, spin=0.0, axis=(0, 1, 0)):
    """Show an effect: at = where its bone's head goes (design units), R = its aim, spin = degrees about its own axis."""
    home = np.array(m.bones[bone][0])
    at = home if at is None else np.asarray(at, float)
    P[bone] = dict(rot=eul(R @ turn(axis, spin % 360)), loc=tuple((at - home) * K), scale=tuple(np.maximum(np.broadcast_to(scale, 3), .001)))


def idle(f, L=84):
    ph = f / L
    blink = track(f, {0: 0, 50: 0, 53: 1, 56: 0, L: 0})
    lick = track(f, {0: 0, 20: 0, 26: 14, 30: -6, 34: 12, 40: 0, L: 0})
    fl = track(f, {0: 0, 60: 0, 64: 26, 69: -16, 76: 0, L: 0})
    return pose(ph=ph, arms=READY, lid=52 * blink, lick=lick, flick=fl, flare=2 * sin(ph))[0]


HIT, ATK = 34, 74
SPREAD = ((10, -10, 0, 18, 6, -4, 6, -4), (22, -14, 0, 18, 6, -4, 6, -4))
SWEPT = ((-6, -50, -10, 6, 0, -22, -5, -12), (0, -50, -10, 6, 0, -22, -5, -12))


def attack(f):
    lag = (0, 0, 0, .4, .9, 1.4)
    keys = {0: ST0, 14: BACKED, 25: BACKED + np.linspace(0, 1, 6)[:, None] * (0, .12, -.04), 31: STRUCK, 36: STRUCK + (0, .07, .02), 48: STRUCK + (0, .02, 0), 60: RECOIL, 71: ST0}
    st = np.stack([track(f - lag[i], {k: v[i] for k, v in keys.items()}) for i in range(6)])
    hold = track(f, {0: 0, 16: 0, 20: 1, 25: 1, 28: 0, ATK: 0})
    roar = track(f, {0: 0, 31: 0, 33: 1, 46: 1, 50: 0, ATK: 0})
    st[5] += (.014 * math.sin(f * 2.7) * hold + .02 * math.sin(f * 2.1) * roar, 0, .012 * math.sin(f * 2.3) * hold)
    kw = dict(st=st, ph=f / ATK, sway=track(f, {0: 1, 10: .25, 24: .05, 50: .05, ATK: 1}), ripple=track(f, {0: 1, 24: .5, 32: 1.6, 48: 1.2, ATK: 1}),
              head=track(f, {0: (0, 0, 0), 11: (8, 0, 0), 19: (-22, 0, 0), 26: (-20, 0, 0), 31: HEAD_HIT, 48: HEAD_HIT, 57: (-8, 0, 0), 66: (3, 0, 0), ATK: (0, 0, 0)}),
              jaw=track(f, {0: 0, 10: -10, 18: 10, 26: 16, 30: 42, 48: 42, 54: 4, 59: -8, ATK: 0}),
              flare=track(f, {0: 0, 11: -30, 17: 30, 25: 34, 31: -16, 36: 26, 48: 22, 54: -6, 62: 8, ATK: 0}),
              cup=track(f, {0: 0, 11: 0, 17: 6, 25: 12, 31: 0, ATK: 0}),
              shake=2.5 * hold * math.sin(f * 2.4) + 2.5 * roar * math.sin(f * 2.2),
              arms=[track(f - i, {0: READY[i], 12: tuple(np.array(READY[i]) * .4 + np.array(SPREAD[i]) * .6), 18: SPREAD[i], 26: SPREAD[i], 32: SWEPT[i], 48: SWEPT[i], 60: tuple(np.array(READY[i]) + (10, 0, 0, 6, 0, -6, 2, 0)), 72: READY[i]}) for i in (0, 1)],
              tight=track(f, {0: 0, 14: 1, 26: 1.1, 32: -.2, 50: 0, ATK: 0}),
              tail=track(f, {0: 0, 14: 5, 26: 6, 33: -12, 48: -6, 62: 4, ATK: 0}), flick=track(f, {0: 0, 26: 0, 32: 24, 38: -14, 46: 8, 56: 0, ATK: 0}),
              drag=track(f, {0: 0, 12: -14, 24: -4, 31: 46, 38: 22, 48: 24, 58: -16, 68: 4, ATK: 0}), lid=track(f, {0: 0, 14: 18, 28: 0, 48: 8, ATK: 0}),
              lick=track(f, {0: 0, 26: 0, 32: 10, 48: 10, 56: 0, ATK: 0}))
    P, gun, H = skull_at(**kw)
    if 15 <= f <= 32:                                       # breath gathers in the throat
        A = H @ np.array(_hr)
        s = track(f, {15: .001, 19: .45, 26: .80, 29: .95, 31: .6, 32: .001})
        fxset(P, 'fx_charge', s, gun, A, 31 * f)
        fxset(P, 'fx_gather', track(f, {15: .001, 16: 1.5, 31: .10, 32: .001}) if f < 25 else track(f, {24: .55, 25: .001, 32: .001}), gun, A, -14 * f)
        if f >= 25:                                         # a second pull
            fxset(P, 'fx_gather', track(f, {25: 1.35, 30: .12, 31: .001, 32: .001}), gun, A, 90 - 18 * f)
    if 30 <= f <= 58:
        d = AIM - gun
        L = np.linalg.norm(d) / JL
        R = swing(JD, d)
        go = track(f, {30: .001, 31: .16, 32: .48, 33: .82, 34: 1, 58: 1})
        # The tail of the jet lets go of the mouth and flies after the rest
        off = track(f, {30: 0, 47: 0, 50: .28, 53: .72, 56: .97, 58: 1})
        puls = 1 + .10 * math.sin(f * 1.9)
        thick = track(f, {30: .5, 32: 1.35, 35: 1, 46: 1, 51: .8, 56: .3, 58: .001})
        at = lambda k=0: gun + d * min(off + k, 1)
        ln = max(L * min(go, 1 - off), .001)
        for b, w, sp in (('fx_outer', thick * puls, 24), ('fx_sheath', thick * (2 - puls), -33), ('fx_cork', thick * (1 + .06 * math.sin(f)), 41), ('fx_core', thick * puls * track(f, {30: 1, 46: 1, 53: .5, 58: .001}), 20)):
            fxset(P, b, (w, ln, w), at(), R, sp * f, JD)
        slide = ((f - 30) % 6) / 6 * .22                    # collars race outwards again and again
        fxset(P, 'fx_foam', (thick * puls, ln * .92, thick * puls), at(slide * (go > .95)), R, 13 * f, JD)
        slide = ((f - 33) % 9) / 9 * .30
        fxset(P, 'fx_drops', (thick * (.8 + slide * 2), ln * .85, thick * (.8 + slide * 2)), at(slide * (go > .95)), R, -9 * f, JD)
        b = track(f, {30: .3, 32: 1.35, 34: .8, 46: .75, 49: .001, 58: .001}) * (1 + .18 * math.sin(f * 2.6))
        fxset(P, 'fx_burst', b, gun, R, 47 * f, JD)
    if HIT - 1 <= f <= 64:
        fxset(P, 'fx_crown', track(f, {33: .12, 34: .55, 36: 1.15, 40: 1.0, 50: 1.05, 56: .7, 61: .001, 64: .001}) * (1 + .07 * math.sin(f * 2.2)), spin=9 * f, axis=JD)
        q = f - 33
        fall = np.array((0, 0, -.0016 * q * q))
        g = track(f, {33: .25, 38: 1.05, 47: 1.5, 58: 1.7, 63: .001, 64: .001})
        fxset(P, 'fx_spray', g, AIM + fall)
        fxset(P, 'fx_mist', (g * .1 + track(f, {33: .2, 38: .9, 52: 1.45, 61: 1.7, 64: .001}),) * 3 if f < 62 else .001, AIM + (0, .1, 0), spin=-3 * f, axis=JD)
    return P


DEF, JOLT = 60, 28
SHIELD = ((0, 40, 0, 20, 30, 10, 0, 10), (0, 40, 0, 20, 30, 10, 0, 10))


def defend(f):
    lag = (0, 0, 0, .3, .8, 1.3)
    keys = {0: ST0, 11: GUARDED + (0, .03, -.03), 15: GUARDED, 27: GUARDED + (0, -.02, 0), 30: JOLTED, 38: GUARDED, 43: GUARDED, 57: ST0}
    st = np.stack([track(f - lag[i], {k: v[i] for k, v in keys.items()}) for i in range(6)])
    j = track(f, {0: 0, 27: 0, 29: 1, 34: .3, 40: 0, DEF: 0})
    arms = [track(f - .8 * i, {0: READY[i], 5: tuple(np.array(READY[i]) + (12, -10, 0, 4, -10, -6, 3, 0)), 12: SHIELD[i], 27: SHIELD[i],
                               30: tuple(np.array(SHIELD[i]) + (0, 0, 0, 0, 0, 0, 5, -26)), 37: SHIELD[i], 43: SHIELD[i], 58: READY[i]}) for i in (0, 1)]
    # The fins stand side by side before the chest, wrists together; the eyes look out between them
    kick = np.array((0, .24, -.05)) * j + (0, 0, .015 * math.sin(f * 1.1))
    brace = (track(f, {0: 0, 3: 0, 12: 1, 43: 1, 56: 0, DEF: 0}), (np.array((.32, -1.00, 1.22)) + kick, np.array((-.16, -1.04, 1.16)) + kick),
             ((8 - 26 * j, 0, 22 + 12 * j), (8 - 26 * j, 0, -22 - 12 * j)))
    P = pose(brace=brace, st=st, ph=f / DEF, sway=track(f, {0: 1, 11: .08, 44: .08, DEF: 1}), ripple=track(f, {0: 1, 12: .6, 28: 1.5, 44: .7, DEF: 1}),
             head=track(f, {0: (0, 0, 0), 11: (15, 0, 0), 27: (12, 0, 0), 30: (24, 0, 5), 37: (12, 0, 0), 44: (12, 0, 0), 58: (0, 0, 0), DEF: (0, 0, 0)}),
             jaw=track(f, {0: 0, 6: 12, 12: -11, 27: -11, 30: 10, 36: -8, 44: -10, 56: 3, DEF: 0}),
             flare=track(f, {0: 0, 5: -20, 13: 16, 27: 16, 30: -18, 36: 20, 44: 16, 58: 0, DEF: 0}),
             cup=track(f, {0: 0, 5: 0, 13: 42, 27: 44, 30: 26, 36: 46, 44: 42, 58: 0, DEF: 0}),
             shake=4 * j * math.sin(f * 2.6), arms=arms, tight=track(f, {0: 0, 12: 1.3, 27: 1.3, 30: 1.9, 37: 1.3, 44: 1.2, 58: 0, DEF: 0}),
             tail=track(f, {0: 0, 12: -9, 27: -9, 30: -16, 38: -8, 58: 0, DEF: 0}), flick=track(f, {0: 0, 27: 0, 31: -20, 36: 10, 42: 0, DEF: 0}),
             drag=track(f, {0: 0, 9: -14, 16: 0, 28: 0, 31: 26, 37: -8, 44: 0, DEF: 0}), lid=track(f, {0: 0, 12: 14, 28: 14, 30: 46, 35: 14, 46: 0, DEF: 0}))[0]
    if 4 <= f <= 56:
        up = track(f, {4: .001, 8: .35, 13: 1.10, 16: 1, 27: 1, 29: .84, 33: 1.10, 37: 1, 43: 1, 49: .62, 55: .001, 56: .001})
        wide = track(f, {4: .72, 13: 1.02, 16: 1, 27: 1, 29: .95, 33: 1.05, 37: 1, 43: 1, 55: 1.22, 56: 1.22})
        up2 = track(f, {4: .001, 6: .001, 11: .5, 15: 1.10, 18: 1, 27: 1, 29: .84, 33: 1.10, 37: 1, 43: 1, 48: .5, 53: .001, 56: .001})
        dn = np.array((0, 0, 1.0))
        for b, u, w, sp in (('fx_veil', up, wide, 5), ('fx_wallA', up, wide, 11), ('fx_wallB', up2, wide * 1.02, -9), ('fx_crest', up2, wide, 7), ('fx_fish', up2, wide * .99, 6)):
            fxset(P, b, (w if u > .002 else .001, u, w if u > .002 else .001), spin=sp * f, axis=dn)
        q = ((f - 6) % 14) / 14
        fxset(P, 'fx_rain', (wide * (1 + .06 * q), up2 * (.55 + .6 * q), wide * (1 + .06 * q)) if up2 > .05 else .001, spin=8 * f, axis=dn)
        g = track(f, {4: .5, 12: 1.0, 27: 1.02, 29: 1.05, 34: 1.18, 40: 1.05, 50: 1.25, 56: 1.3})
        fxset(P, 'fx_ground', (g, up, g) if up > .02 else .001, spin=-4 * f, axis=dn)
    if JOLT - 1 <= f <= 42:
        s = track(f, {27: .2, 28: .70, 30: 1.05, 33: 1.22, 38: .001, 42: .001})
        fxset(P, 'fx_bash', (s, track(f, {27: .3, 30: 1.2, 33: 1.0, 38: .001, 42: .001}), s), spin=6 * f)
    return P


clip('idle', 84, idle, loop=True)
clip('attack', ATK, attack, fine=((15, 64),), hit=HIT)
clip('defend', DEF, defend, fine=((4, 56),), guard=(13, 45))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=29, yaw=-30, pitch=9, zoom=1.22, shift=(0, 0)))

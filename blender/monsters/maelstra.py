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
                if ob.data.materials[p.material_index].name.startswith(('skin|smooth|1.01', 'bone|smooth|1.01')):
                    thin[list(p.vertices)] = True
            old, new = old.reshape(-1, 4), new.reshape(-1, 4)
            new[thin] = new[thin] * .25 + old[thin] * .75
            c.data.foreach_set('color', new.ravel())
        forge._bake_ao = kinder
        paint = forge._bake_material

        def soft_creases(*a):
            """The kit's baked creases reach 9 cm and go nearly black. The overlapping scales are closer together than that and
            only a few texels wide, so whole faces would turn dark: keep the creases short and light."""
            r = paint(*a)
            for n in r[0].node_tree.nodes:
                if n.type == 'AMBIENT_OCCLUSION':
                    n.inputs['Distance'].default_value = .03
                elif n.type == 'VECT_MATH' and n.operation == 'MULTIPLY' and not n.inputs[1].is_linked:
                    n.inputs[1].default_value = (.60, .64, .78)
            return r
        forge._bake_material = soft_creases
        super().finish(**kw)


m = Serpent('maelstra', 'Maelstra, Abyssal Leviathan', attribute='WATER', type='Sea Serpent', level=7, deck='Fish', range='ranged',
            atk=2500, defense=2400, accent='#2fe6e0',
            lore='The tide does not turn by the moon, sailors say, but by the slow breathing of Maelstra. '
                 'She opens her crown of fins only twice for any ship: first as a sunrise, then as a grave.')

NAVY, DEEP, TEAL, AQUA, PALE = '#12295e', '#0a1536', '#1f70cc', '#58b4f4', '#dcf0fc'
ROYAL, SKY = '#174aa6', '#3f94ee'       # scales on the back, root and tip
CORAL, PINK, VIOLET, PLUM = '#ff5f7c', '#ff9fb0', '#2a4fc0', '#0e2466'
NACRE_D, IVORY, GOLD, FLESH = '#8fa8d8', '#fff4dc', '#ffcf6b', '#b3264f'
GLOW, CORE = '#22e9f2', '#c4ffff'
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
    hook = np.maximum(t - .92, 0) ** 1.5 * 1.6      # the tip hooks forwards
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
        return a.surface('smooth'), b.surface('smooth')


EYE = (-.288, 3.02)         # where the eye sits on the skull
NOSTRIL = (-.815, 3.0)


def skull_relief(y, u):
    """Broad forms only: socket, brow, cheekbone, nostril and lip, each flowing into the next."""
    r = np.hypot((y - EYE[0]) / .088, (u - EYE[1]) / .62)
    d = -.030 * np.exp(-r ** 2 * .9) + .009 * bell(r, 1.50, .34)
    d += .015 * bell(u, 1.9, .46) * band(y, -.20, .04, .12)
    d += .020 * bell(u, 4.05, .46) * band(y, -.34, .08, .14) - .010 * bell(u, 4.66, .26) * band(y, -.30, .04, .12)
    d += .012 * bell(y, -.03, .12) * bell(u, 2.8, .6)
    n = np.hypot((y - NOSTRIL[0]) / .034, (u - NOSTRIL[1]) / .62)
    d += .013 * bell(n, 1.2, .45) - .022 * np.exp(-n ** 2 * 1.5)
    d -= .008 * bell(u, 3.0, .36) * band(y, -.72, -.42, .10)
    d += .013 * bell(u, 5.0, .32) * band(y, -.86, .04, .06) - .008 * bell(u, 4.48, .18) * band(y, -.84, .02, .06)
    return d


def jaw_relief(y, u):
    d = .011 * bell(u, 2.05, .34) * band(y, -.90, .06, .06) - .008 * bell(u, 2.60, .20) * band(y, -.88, .04, .06)
    d += .010 * bell(u, 4.0, .36) * band(y, -.80, .06, .10)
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


def scale(q, d, nr, w, l, c0, c1, tilt=.10, R=0.0):
    """One polished scale: round-ended, softly domed, thin at the edge. R: radius of the body under it, so that it hugs it."""
    d = unit(d - nr * nr.dot(d))
    e = np.cross(d, nr)
    P = lambda x, t, h: q + e * x * w + d * t * l + nr * (.004 + tilt * t * l + h - ((x * w) ** 2 / (2 * R) if R else 0))
    r = .13 * w + .006
    half = [(-.80, 0), (-1, .30), (-.97, .56), (-.78, .79), (-.43, .945)]
    out = half + [(0, 1)] + [(-x, t) for x, t in half[::-1]]
    v = np.array([P(x, t, 0) for x, t in out] + [P(0, 0, r * .9), P(0, .42, r * 1.2), P(0, .76, r * .80)])
    f = [(0, 11, 12, 1), (1, 12, 13, 2), (2, 13, 4, 3), (4, 13, 6, 5), (6, 13, 8, 7), (8, 13, 12, 9), (9, 12, 11, 10),
         (10, 9, 1, 0), (9, 8, 2, 1), (8, 7, 3, 2), (7, 6, 4, 3), (6, 5, 4)]
    a, b = col3(c0), col3(c1)
    k = np.array([t for _, t in out] + [0, .30, .62])[:, None]
    return v, f, a * (.55 + .45 * np.clip(k * 2, 0, 1)) * (1 - k ** 1.6) + b * k ** 1.6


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


def shell(outline, thick=.02, bulge=.04, rings=6, res=2, hot='#ffffff', cold='#a9c0e8', trim=True, lacquer=False):
    """Polished armour plate: a slim gilded edge round a smooth pearly dome. Outline as for plate(). trim=False: one plain dome.
    lacquer: deep blue at the root, aqua at the tip, instead of pearl."""
    o = np.asarray(outline, float)
    o = spline(np.vstack([o, o[:1]]), res)[:-1] if res > 1 else o
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)
    lay, cc = [], []
    pearl = mix(mix('#cfe9f2', '#f7d5e4', .5 + .5 * np.sin(np.arange(k) * 2 * math.pi / k)), hot, .5)

    def add(t, y, col):
        q = c + (o - c) * t
        lay.append(np.stack([q[:, 0], np.full(k, y), q[:, 1]], 1))
        cc.append(col)
    add(.92, thick / 2, mix(cold, PLUM, np.full(k, .5)))
    add(1.0, 0, mix(cold, PLUM, np.full(k, .35)))
    gilt = mix('#e9a93c', '#fff0b8', .5 + .5 * np.sin(np.arange(k) * 2 * math.pi / k * 2))
    if trim:
        add(.97, -thick * .80, gilt)
        add(.88, -thick * .90, gilt)
        add(.855, -thick * .45, mix(cold, PLUM, np.full(k, .30)))
    else:
        add(.95, -thick * .60, mix(pearl, cold, np.full(k, .75)))
    for i in range(rings - 4):
        t = .80 * (1 - i / (rings - 3.6))
        add(t, -thick * .5 - bulge * (1 - t ** 2), mix(pearl, cold, np.full(k, .75 * t ** 2)))
    top = np.array([[c[0], -thick * .5 - bulge, c[1]]])
    g = forge._stitch([*lay, top], False, 46)
    g.col[:, :3] = np.vstack([*cc, [rgb(hot)]])
    if lacquer:
        z = np.array([q[2] for q in g.v])
        z = (z - z.min()) / (z.max() - z.min())
        first = 5 * k if trim else 0
        g.col[first:, :3] = mix('#2348b8', '#6cc4fa', z[first:] ** 1.4 * .9)
    return g.use('bone').surface('smooth')


def horn(pts, r, n=16, sides=10, c0=NACRE_D, c1=IVORY, up=(0, 0, 1)):
    """A smooth, evenly tapering horn, ray or spine along a curve. -> Geo, and u = 0..1 along it for every vertex."""
    p = spline(pts, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.linspace(0, 1, n)
    p = np.stack([np.interp(t * d[-1], d, p[:, k]) for k in range(3)], 1)
    rad = np.maximum(np.interp(t, np.linspace(0, 1, 30), spline(np.array(r, float)[:, None], 29)[np.linspace(0, 29 * (len(r) - 1), 30).astype(int), 0]), 0)
    rad[-1] = 0 if r[-1] == 0 else rad[-1]
    g = tube(p, rad, sides=sides, res=1, cap='flat', sharp=180, up=up)
    k = sides * (n - 1) + (1 if rad[-1] == 0 else sides)
    u = np.concatenate([np.repeat(t[:-1], sides), np.full(k - sides * (n - 1), 1.0), np.zeros(max(len(g.v) - k, 0))])[:len(g.v)]
    g.col[:, :3] = mix(c0, c1, smoothstep(u, .05, .75))
    return g.use('bone').surface('smooth'), u


def goldband(o, d, r, gems=5, sq=(1, 1), w=.020, gem=GLOW):
    """Gold ring with a raised lip on either side and a row of set stones, around direction d at o."""
    sec = [(-.008, -w), (.006, -w), (.013, -w * .70), (.005, -w * .52), (.005, w * .52), (.013, w * .70), (.006, w), (-.008, w)]
    g = ring(r, 0, 18, section=sec, sharp=35).scale(sq[0], sq[1], 1)
    h = np.abs(g.v[:, 2]) / w
    g.col[:, :3] = mix('#f2b84a', '#fff0b8', bell(h, .74, .16))
    out = [g.use('metal').surface('smooth')]
    for i in range(gems):
        a = 2 * math.pi * i / gems + .3
        n = np.array((math.cos(a), math.sin(a), 0))
        s = ball((w * .60, w * .50, w * .60), 7, 4)
        s.aim(np.array((n[0] * r * sq[0], n[1] * r * sq[1], 0)) + n * .008, (0, 0, 1), n)
        s.grad(CORE, gem, 'z').use('glow:' + gem)
        out.append(s)
    return [q.aim(o, d, (0, 1, .1)) for q in out]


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
        g.surface('smooth', 1.01)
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
        return g.surface('smooth', 1.01)

    def discs(s, spots, off=.013):
        """Eye spots on both faces. spots: (gap, x, u, [(radius, colour), ...] from outside in)."""
        V, F, Cc, Ww = [], [], [], []
        for i, x, u, rs in spots:
            n = 16
            a = np.linspace(0, 2 * np.pi, n, endpoint=False)

            def on(q):
                """The place on the skin under a point beside the middle of the spot, so that the spot bends with the fin."""
                def at(z):
                    g = int(min(max(math.floor(z[0]), 0), s.n - 2))
                    return s.pt(g, min(max(z[0] - g, 0), 1), min(z[1], 1))[0]
                z = np.array((i + x, u), float)
                for _ in range(8):
                    e = .03
                    J_ = np.stack([(at(z + (e, 0)) - at(z - (e, 0))) / (2 * e), (at(z + (0, e)) - at(z - (0, e))) / (2 * e)], 1)
                    z = z + np.linalg.lstsq(J_, q - at(z), rcond=None)[0] * .8
                return at(z)
            p, w = s.pt(i, x, u)
            nn = s._n(i, x, u)
            ax = unit(s.pt(i, x, min(u + .05, 1))[0] - p)
            ay = np.cross(nn, ax)
            for sg in (1, -1):
                for lv, (r, c) in enumerate(rs):
                    k = len(V)
                    V += [on(q) + nn * sg * (off + .004 * lv) for q in [p, *(p + np.outer(np.cos(a) * r * 1.35, ax) + np.outer(np.sin(a) * r, ay))]]
                    Ww += [w] * (n + 1)
                    Cc += [rgb(c)] * (n + 1)
                    F += [(k, k + 1 + j, k + 1 + (j + 1) % n)[::sg] for j in range(n)]
        g = Geo(np.array(V), F, np.hstack([np.array(Cc), np.ones((len(V), 1))]), sharp=180)
        g.w = ('custom', s.names, np.array(Ww))
        return g.surface('smooth', 1.01)

    def rim(s, width=.055, segs=8, colour=GLOW):
        """Thin line of light just inside the free edge, on both faces."""
        L = [(i, [(x, 1 - width) for x in np.linspace(0, 1, segs + 1)], .0085, .0085, colour, colour) for i in range(s.n - 1)]
        return s.strips(L, .011).use('glow:' + colour)


def ray(path, r, weight, sides=7, n=12, c0=PLUM, c1=IVORY):
    """A fin ray: one clean taper, dark at the root, coral in the middle, a pale hook at the end."""
    g, u = horn(path, [r, r * .90, r * .80, r * .70, r * .56, 0], n, sides)
    g.col[:, :3] = mix(mix(mix(c0, '#2f7ad8', smoothstep(u, 0, .4)), CORAL, smoothstep(u, .70, .88)), c1, smoothstep(u, .90, .98))
    names = sorted({b for x in np.linspace(0, 1, 9) for b in weight(x)})
    g.w = ('custom', names, np.array([[weight(x).get(k, 0) for k in names] for x in u]))
    return g.surface('smooth', 1.01)



# ---------------------------------------------------------------- body


def hide():
    """Sleek skin under the scales, and on the calm strip between scales and belly."""
    n = 14
    sg = np.concatenate([np.arange(0, S_TAIL, .10), np.arange(S_TAIL, S_RISE, .15), np.arange(S_RISE, C.L, .10), [C.L]])
    an = np.linspace(-180, 180, n, endpoint=False)
    g = forge._stitch([C.P[:1] + C.T[0] * -.03, *[C.skin(np.full(n, s), an)[0] for s in sg]], True, 180)
    s = np.concatenate([[0], np.repeat(sg, n), [C.L]])
    b = -np.sin(np.radians(np.concatenate([[0], np.tile(an, len(sg)), [0]])))
    g.paint(NAVY).tint(TEAL, smoothstep(b, -.6, .2))
    m.add(on_spine(g.surface('smooth'), s))


GILL = (C.L - .70, C.L - .33)       # the stretch of neck that carries the gill slits


def scales():
    """Even rows of large polished scales. The same number across every row, so they grow and shrink with the body."""
    out, sv = [], []
    row, s, n, half = 0, .10, 6, 100
    while s < C.L - .01:
        r = C.at('R', s).mean()
        wi = math.radians(half) * r / n * 1.12
        long = 1.55 - .55 * float(smoothstep(r, .08, .27))      # slimmer body, longer scales
        for j in range(n + row % 2):
            a = 90 + (j - (n - 1 + row % 2) / 2) * 2 * half / n
            back = math.sin(math.radians(a))
            if abs(a - 90) > half - 2 or GILL[0] < s < GILL[1] and -.15 < back < .72 or s > C.L - .80 and back > .80:
                continue
            q, nr = C.skin(s, a)
            dark = float(smoothstep(back, -.15, .85))
            base, tip = mix('#1f63c4', ROYAL, dark), mix('#6cc0f8', SKY, dark)
            step = wi * 1.42 * long
            d = C.skin(max(s - step, 0), a)[0] - q              # to the next row on the real hide: shorter inside a bend, longer outside
            l = step * min(max(np.linalg.norm(d) / step, .35), 1.3)
            out.append(scale(q, d, nr, wi, l * 1.65, base, tip, .10, r))
            sv.append(s)
        s += wi * 1.42 * long
        row += 1
    g = merge(out, 'skin', 55).surface('smooth', 1.01)
    m.add(on_spine(g, np.array(sv)[count(out).astype(int)]))
    print('scales', len(out), 'tris', len(out) * 23)


def scutes():
    """Overlapping belly plates, each a smooth shallow V with one crisp lip."""
    out, sv = [], []
    s = .30
    while s < C.L + .01:
        up = s > S_RISE - .2
        r = C.at('R', s).mean()
        ln = .07 + .34 * r
        A = np.linspace(-62, 62, 13 if up else 7)
        x = np.abs(A) / 62
        prof = ((-.75, .010, .40), (-.10, .034, .80), (.60, .046, 1.0), (1.0, .046, 1.0), (.97, .004, .45)) if up else ((-.75, .012, .45), (.45, .044, 1), (1.0, .046, 1.0), (.97, .006, .45))
        rows = []
        for t, off, sh in prof:
            st = s - ln * .5 * t - ln * .42 * (1 - x ** 1.5) * max(t, 0)
            p, _ = C.skin(np.clip(st, 0, C.L), -90 + A * (1 - .05 * (t > .9)), off * (r / .25 * .5 + .5) * (1 - .55 * x ** 3))
            rows.append((p, st, sh))
        n = len(A)
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)]
        c = [mix(mix('#4a9ee0', PALE, np.full(n, sh)), '#4f9fe4', smoothstep(x, .70, 1.0) * .8) for _, _, sh in rows]
        out.append((np.vstack([q[0] for q in rows]), f, np.vstack(c)))
        sv.append(np.concatenate([q[1] for q in rows]))
        s += ln * .98
    g = merge(out, 'skin', 60)
    i = np.argmin(g.v[:, 1])
    if g.normals()[i, 1] > 0:
        g.f = [q[::-1] for q in g.f]
    m.add(on_spine(g.surface('smooth'), np.concatenate(sv)))
    print('scutes', len(out))


def organs():
    """One even row of lights along each flank: a smooth lens in a plain round socket."""
    out, sv, rim, rv = [], [], [], []
    s, N = .9, 10
    a = np.linspace(0, 2 * np.pi, N, endpoint=False)
    while s < C.L - .75:
        r = C.at('R', s).mean()
        rad = .046 * (r / .3) ** .8
        for side in (1, -1):
            q, nr = C.skin(s, -20 if side > 0 else -160, .016)
            d = C.at('T', s)
            e = np.cross(nr, d)
            circ = lambda k_, h: q + (np.outer(np.cos(a), d) * 1.25 + np.outer(np.sin(a), e)) * rad * k_ + nr * h
            rg = lambda i: [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for j in range(N)]
            v = np.vstack([circ(1, .002), circ(.62, .018), [q + nr * .024]])
            out.append((v, rg(0) + [(N + j, N + (j + 1) % N, 2 * N) for j in range(N)],
                        np.vstack([np.tile(rgb('#12a9cf'), (N, 1)), np.tile(rgb(GLOW), (N, 1)), [rgb(CORE)]])))
            sv.append(s)
            v = np.vstack([circ(1.55, -.045), circ(1.42, .010), circ(1.20, .020), circ(.98, .004)])
            rim.append((v, rg(0) + rg(1) + rg(2), np.vstack([np.tile(rgb(q_), (N, 1)) for q_ in (NAVY, '#1d3f92', '#3a86d8', '#0a5f86')])))
            rv.append(s)
        s += 1.15 * r
    for o, v, mat in ((out, sv, 'glow:' + GLOW), (rim, rv, 'skin')):
        g = merge(o, mat, 180)
        m.add(on_spine(g if mat[0] == 'g' else g.surface('smooth'), np.array(v)[count(o)]))
    print('organs', len(out))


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
    m.add(on_spine(merge(fl, 'skin', 60).surface('smooth'), np.array(fs)[count(fl)]))
    m.add(on_spine(merge(gl, 'glow:' + GLOW, 60), np.array(gs)[count(gl)]))


# ---------------------------------------------------------------- dorsal sail
def sail_h(s):
    """Height of the sail along the body: tall on the raised back, low on the ground loop, up again on the tail."""
    pts = [(.25, .10), (.9, .20), (S_TAIL, .17), (S_TAIL + 1.5, .13), (S_RISE - 1.2, .15), (S_RISE, .24),
           (S_RISE + .5, .20), (S_RISE + 1.0, .26), (S_ARM, .52), (C.L - 1.05, .36), (C.L - .80, .10)]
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
    while st[-1] < C.L - .95:
        st.append(st[-1] + (.105 if S_TAIL - .75 < st[-1] < S_TAIL + .35 else .145) + .14 * sail_h(st[-1]) / .4)
    paths, ws = [], []
    for s in st:
        q, nr = C.skin(s, 90)
        T, h = C.at('T', s), sail_h(s)
        d = unit(C.at('N', s) * .80 - T * .60)
        u = np.linspace(0, 1, 9)[:, None]
        paths.append(q - nr * .03 + d * (h + .03) * u - T * .26 * h * u ** 2 + nr * .10 * h * np.maximum(u - .75, 0))
        ws.append(lambda u, s=s: sail_w(s, u))
    big = [i for i, s in enumerate(st[:-1]) if s > S_RISE - .3]
    fan = Fan(paths, ws, lambda i, x: .90 * (1 - (.20 if i in big else .07) * math.sin(math.pi * x)))
    g, u, t = fan.grid(3, 4)
    g.col[:, :3] = fin_colour(u)
    m.add(g)
    m.add(fan.rim(segs=6))
    for i, (p, w) in enumerate(zip(paths, ws)):
        m.add(ray(p, .013 + .022 * sail_h(st[i]), w, sides=7 if i in big else 4, n=9 if i in big else 5))
    print('sail spines', len(st))


def fin_colour(u, root=NAVY):
    """The one gradient shared by every fin: navy root, ocean blue body, a coral hem."""
    c = mix(mix(root, '#1f63c4', smoothstep(u, .05, .45)), '#4aa4f0', smoothstep(u, .40, .80))
    return mix(c, CORAL, smoothstep(u, .84, .97))


EYESPOT = [(1.0, PLUM), (.82, '#ffd27a'), (.62, '#22bccd'), (.38, '#12295e')]
spot = lambda r: [(r * k, c) for k, c in EYESPOT]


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
    fan = Fan(paths, ws, lambda i, x: .90 * (1 - .18 * math.sin(math.pi * x)))
    g, u, t = fan.grid(7, 6, .014)
    g.col[:, :3] = fin_colour(u)
    m.add(g)
    m.add(fan.rim())
    m.add(fan.discs([(i, .5, .66, spot(r)) for i, r in ((0, .050), (1, .046), (2, .038), (6, .038), (7, .046), (8, .050))]))
    for p, w in zip(paths, ws):
        m.add(ray(p, .028, w, sides=8))
    # Scales close over the root of the rays, like the cuff of a glove
    out = []
    for sg in (1, -1):
        nn = np.cross(TD, TS) * sg
        for k in range(3):
            for j in np.arange(k + 2) - (k + 1) / 2:
                out.append(scale(TIP - TD * (.13 - .065 * k) + TS * j * .058 + nn * (.045 - .008 * k), TD + TS * j * .30, nn, .036, .13, ROYAL, SKY, .06))
    m.add(merge(out, 'skin', 55).surface('smooth'), f'tail{NT}')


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
    fan = Fan(paths, ws, lambda i, x: .905 * (1 - .13 * math.sin(math.pi * x)))
    g, u, t = fan.grid(7, 7)
    g.col[:, :3] = fin_colour(u, PLUM)
    m.add(g)
    # One even ring of eye spots, set on the short rays
    m.add(fan.discs([(i, 0, .76, spot(.064)) for i in range(1, len(paths) - 1, 2)], .020))
    m.add(fan.rim())
    for p, w, big in zip(paths, ws, main):
        m.add(ray(p, .036 if big else .024, w, sides=8 if big else 6, n=14 if big else 10))


hide()
scales()
scutes()
organs()
gills()
sail()
fluke()
frill()

# ---------------------------------------------------------------- head


def pearly(g, k0=.45):
    """Mother of pearl: white on the crests, one slow breath of aqua and pink, lilac towards the back."""
    w = .5 + .5 * np.sin(g.v @ np.array([5, 7, 6]))
    g.col[:, :3] = mix(mix('#cfe9f2', '#f7d5e4', w), '#ffffff', k0)
    lo, hi = g.v[:, 1].min(), g.v[:, 1].max()
    g.tint('#a9c0e8', smoothstep(g.v[:, 1], lo + (hi - lo) * .45, hi) * .7)
    return g.use('bone').surface('smooth')


def skins():
    ys = np.concatenate([np.linspace(.34, .10, 5)[:-1], np.linspace(.10, -.38, 20)[:-1], np.linspace(-.38, -.91, 21)])
    g, y, u = SK.mesh(ys, np.concatenate([np.linspace(0, 2.2, 6)[:-1], np.linspace(2.2, 3.8, 9)[:-1], np.linspace(3.8, 6.0, 12)[:-1], [6.0, 6.5, 7]]))
    r = SK.relief(y, u)
    c = mix(NAVY, TEAL, smoothstep(u, 2.0, 4.2) * .9)
    c = mix(c, '#2b62b4', bell(u, 0, 1.3) * .5)
    c = mix(c, AQUA, bell(u, 4.05, .5) * band(y, -.36, .08, .1) * .45)
    c = mix(c, '#1a5cb0', bell(u, 5.0, .35) * .8)
    c = c * (1 + np.clip(r * 14, -.45, .22))[:, None]
    e = np.hypot((y - EYE[0]) / .080, (u - EYE[1]) / .60)
    c = mix(c, '#040a1c', np.exp(-(e / 1.05) ** 4) * .9)
    n = np.hypot((y - NOSTRIL[0]) / .032, (u - NOSTRIL[1]) / .60)
    c = mix(c, '#030715', np.exp(-(n / .85) ** 4))
    inner = band(u, 5.28, 9, .12) * band(y, -.835, .3, .02)
    gum = mix('#e8788c', FLESH, smoothstep(u, 5.4, 6.2))
    c = mix(c, gum, inner)
    c = mix(c, '#4a0c34', inner * smoothstep(y, -.18, .02))
    g.col[:, :3] = np.clip(c, 0, 1)
    for q in SK.parts(g, (inner > .5)[:-1]):
        m.add(hs(q), 'head')

    ys = np.concatenate([np.linspace(.12, -.10, 5)[:-1], np.linspace(-.10, -.93, 24)])
    g, y, u = JW.mesh(ys, np.concatenate([np.linspace(0, 1, 3)[:-1], np.linspace(1, 3, 12)[:-1], np.linspace(3, 5, 6)]))
    r = JW.relief(y, u)
    c = mix(mix('#1a5cb0', TEAL, smoothstep(u, 2, 2.8)), PALE, smoothstep(u, 3.6, 4.8) * .9) * (1 + np.clip(r * 14, -.4, .2))[:, None]
    inner = 1 - smoothstep(u, 1.62, 1.80)
    gum = mix(FLESH, '#e8788c', smoothstep(u, .8, 1.4))
    c = mix(mix(c, gum, inner), '#4a0c34', inner * smoothstep(y, -.18, .02))
    g.col[:, :3] = np.clip(c, 0, 1)
    for q in JW.parts(g, (inner > .5)[:-1]):
        m.add(hs(jaw_g(q)), 'jaw')
    # Throat: a dark lining behind the tongue so that an open mouth is never hollow.
    t = ball((.18, .10, .115), 18, 10).move(0, .06, -.10)
    t.col[:, :3] = mix('#2a0620', '#8e1746', smoothstep(t.v[:, 1], .10, -.04))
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
    """A clean, graded row on each jaw, with two pairs of fangs."""
    up, lo = [], []
    for skin, u0, bag, sg, fang in ((SK, 6.08, up, -1, {1: 1.8, 4: 2.1}), (JW, 1.18, lo, 1, {0: 1.6, 2: 1.8})):
        n = 13
        for i in range(n):
            for sd in (1, -1):
                h = .050 * fang.get(i, 1.0) * (1 - .45 * i / n)
                b, _ = skin.at(np.array(-.845 + .765 * i / (n - 1) - (.03 if sg > 0 else 0)), np.array(u0 * sd))
                out = np.array((sd, 0, 0)) * (.020 if h > .085 and sg > 0 else .007)
                z = np.array((0, 0, sg))
                b = b - z * .012
                bag.append(cone(b, b + out * 1.2 + z * h * .55 + (0, -.014 * (h > .07), 0), b + out * .9 + z * (h + .012) + (0, .018, 0), .010 + .080 * h, '#e9c79a', '#fffaf0', 7))
    m.add(hs(merge(up, 'bone', 180).surface('smooth')), 'head')
    m.add(hs(jaw_g(merge(lo, 'bone', 180).surface('smooth'))), 'jaw')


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
    iris = mix('#075a94', GLOW, smoothstep(d, .12, .58)) 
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
    prof = ((-.03, .000, '#02060f'), (.03, .010, '#ff8fa0'), (.11, .015, '#ff8fa0'), (.15, .017, NAVY), (.36, .015, NAVY), (.62, .004, '#174a86'), (.95, -.016, NAVY))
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
        g = Geo(v, f, np.hstack([np.vstack(cc), np.ones((len(v), 1))]), 'skin', 180).surface('smooth')
        if np.mean(g.normals() @ EL) < 0:
            g.f = [q[::-1] for q in g.f]
        m.add(hs(g), bn, mirror=True)


def head_scales():
    """The snout stays bare and sleek. Behind the eyes, rows of polished scales grow towards the neck."""
    out, ys = [], [-.10, -.035, .035, .11, .19, .27]
    for r, y in enumerate(ys):
        n = 5
        w = .034 + .0045 * r
        for j in range(n):
            u = .95 + 2.95 * (j + .5 * (r % 2)) / n
            if np.hypot((y - EYE[0]) / .080, (u - EYE[1]) / .60) < 1.9:
                continue
            for sd in (1, -1):
                p, nr = SK.at(np.array(y), np.array(u * sd))
                dark = float(1 - smoothstep(u, 1.6, 3.9))
                out.append(scale(p, (0, 1, -.10), nr, w, w * 2.7, mix('#1f63c4', ROYAL, dark), mix('#6cc0f8', SKY, dark), .10, .22))
    m.add(hs(merge(out, 'skin', 55).surface('smooth')), 'head')
    # Pale plates under the jaw
    out = []
    for y in np.linspace(-.78, .02, 9):
        p, n = JW.at(np.array(y), np.array(5.0))
        out.append(scale(p, (0, 1, 0), n, .058, .15, '#86c4f2', PALE, .08))
    m.add(hs(jaw_g(merge(out, 'skin', 55).surface('smooth'))), 'jaw')


def blade(l, w, back=.12):
    return [(-w * .5, l * .12), (-w * .46, l * .36), (-w * .24, l * .70), (0, l), (w * .24, l * .70), (w * .46, l * .36), (w * .5, l * .12), (0, -l * back)]


def oval(l, w, back=.3):
    """Outline of a broad plate with a softly rounded tip, from -l * back to l."""
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    x, z = np.sin(a), np.cos(a)
    z = np.where(z > 0, z, z * back)
    return np.stack([x * w / 2 * (1 - .28 * np.maximum(z, 0) ** 2), z * l], 1)


def armour():
    # Brow blades: one smooth sweep a side, from the snout over the eye to a point behind the skull
    b = tube([(.040, -.50, .114), (.082, -.385, .164), (.140, -.265, .218), (.212, -.12, .238), (.285, .03, .262), (.360, .17, .315)],
             [(.012, .010), (.032, .022), (.044, .028), (.046, .030), (.034, .023), (0, 0)], sides=14, res=6)
    m.add(hs(pearly(b)), 'head', mirror=True)
    # Nasal ridge: one long pearl keel that grows towards the brow, and one clean horn on the nose
    ys = [-.80, -.70, -.58, -.46, -.36, -.30]
    q, nr = SK.at(np.array(ys), np.zeros(6))
    m.add(hs(pearly(tube(q + nr * .004, [(.016, .010), (.034, .022), (.040, .026), (.044, .028), (.034, .020), (.012, .008)], sides=14, res=5))), 'head')
    h, _ = horn([(0, -.745, .09), (0, -.725, .150), (0, -.665, .205), (0, -.580, .235)], [.036, .030, .020, 0], 14, 12, '#b9cdf0', IVORY)
    m.add(hs(h.warp(lambda v: v * (.70, 1, 1))), 'head')
    # Pearl on the brow in a gold setting
    p, nr = SK.at(np.array(-.235), np.array(0.0))
    q = p + nr * .036
    m.add(hs(ball((.038, .054, .030), 18, 10).aim(q, nr, (0, -1, 0)).paint(GLOW).tint(CORE, lambda v, n: smoothstep(n[:, 2] - .3 * n[:, 1], .5, .95)).use('glow:' + GLOW)), 'head')
    m.add(hs(ring(.047, .0105, 24, 8).scale(.92, 1.24, 1).aim(q - nr * .002, nr, (0, -1, 0)).paint(GOLD).use('metal').surface('smooth')), 'head')
    # Gill covers: three broad lacquer blades fanning back from the hinge of the jaw
    for o, d, l, w in (((.226, -.13, .040), (.60, .80, .34), .30, .15), ((.236, -.12, -.030), (.70, .84, .00), .34, .16),
                       ((.220, -.09, -.100), (.60, .80, -.40), .29, .14)):
        m.add(hs(shell(oval(l, w), .020, .040, rings=7, res=1, trim=False, lacquer=True).aim(o, d, (.8, -.75, .2))), 'head', mirror=True)
    # Three smooth chin fins, each shorter than the one before
    for y, l in ((-.80, .21), (-.62, .165), (-.44, .125)):
        p, nr = JW.at(np.array(y), np.array(5.0))
        d = unit((0, .85, -1))
        g, u = horn([p + (0, 0, .02), p + d * l * .5, p + d * l + (0, .04, .02)], [.034, .024, 0], 12, 10, TEAL, CORAL)
        m.add(hs(jaw_g(g)), 'jaw')


def horns():
    A, D = np.array((.125, .00, .20)), unit((.66, .40, .64))
    E_ = np.array((.8, -.1, -.45))
    E_ = unit(E_ - D * D.dot(E_))
    F = A + D * .50
    up = np.array((-.03, .06, .06))
    parts = [([A, A + D * .20 + (-.005, .01, .02), F - D * .16, F], [.070, .058, .047, .043], 24, '#24408f', '#d4def2'),
             ([F - D * .06, F + D * .22, F + D * .44 + up * .5, F + D * .64 + up * 1.4], [.043, .038, .027, 0], 22, '#d4def2', '#ffffff')]
    for sg in (1, -1):
        e = E_ * sg
        parts.append(([F - D * .05, F + e * .10 + D * .01, F + e * .160 + D * .13, F + e * .155 + D * .29 + up * .4, F + e * .125 + D * .46 + up], [.036, .036, .033, .024, 0], 24, '#d4def2', '#ffffff'))
    for pts, r, n, c0, c1 in parts:
        m.add(hs(horn(pts, r, n, 12, c0, c1)[0]), 'head', mirror=True)
    for o, d, r, n, w in ((F - D * .085, D, .055, 5, .030),):
        for g in goldband(o, d, r, n, w=w):
            m.add(hs(g), 'head', mirror=True)


def whips():
    """Barbels: long tapering whips with a lure of light at the tip, and a short pair at the mouth."""
    for path, r0, r1, bones, base in ((BARB, .0125, .0065, [f'barb{i}.L' for i in range(1, 5)], 'head'), (BARB2, .0100, .0055, ['whisk1.L', 'whisk2.L'], 'jaw')):
        g, u = horn([(path[0] * (.30, .93, 1)), *path], [r0 * (1 - x) ** 1.3 + r1 for x in np.linspace(0, 1, 8)], 34 if base == 'head' else 20, 8)
        g.v = hp(g.v)
        g.col[:, :3] = mix(mix(NAVY, '#2f7ad8', smoothstep(u, .05, .5)), CORAL, smoothstep(u, .6, 1))
        m.add(g.use('skin'), bones=[base, *bones], power=5, mirror=True)
        k = 1.0 if base == 'head' else .66
        m.add(ball(np.array((.022, .030, .022)) * HS * k, 14, 9).move(*hp(path[-1])).paint(GLOW).tint(CORE, lambda v, n: smoothstep(n[:, 2], .3, .9)).use('glow:' + GLOW), bones[-1], mirror=True)


def nape():
    """Back of the head and neck: one clean row of broad lacquered plates, each with a smooth fin, and a collar at the frill roots.
    No gems and no gold here: two lights on the back of a head read as a second face."""
    rows = []
    for p, nr, w in (((0, .235, .160), (0, .60, 1), .40), ((0, .375, .005), (0, 1, .24), .42)):
        nr = unit(nr)
        rows.append((hp(p), nr, np.array((0, nr[2], -nr[1])), w, .42, None))
    for k in range(5):
        s = C.L - .03 - .165 * k
        q, nr = C.skin(s, 90, .046)
        rows.append((q, nr, -C.at('T', s), .36 - .018 * k, .32, s))
    for k, (o, nr, d, w, l, s) in enumerate(rows):
        put = (lambda g: m.add(g, 'head')) if s is None else (lambda g, s=s: m.add(on_spine(g, s)))
        up = unit(d + nr * .14)
        put(shell(oval(l * .62, w, .62), .020, .046, rings=7, res=1, trim=False, lacquer=True).bend_z(.24).aim(o, up, nr))
        h = .25 - .018 * k
        c = o + nr * .035
        if k not in (2, 3):                                     # these would stick out from under the skull plates
            put(horn([c - nr * .04, c + nr * h * .45 + d * h * .25, c + nr * h * .62 + d * h * .85], [.048, .036, 0], 13, 12, '#4f78d0', IVORY)[0])
    for u, w, l in ((1.5, .16, .24), (2.7, .17, .25), (3.9, .16, .23)):
        for sd in (1, -1):
            p, nr = SK.at(np.array(.235), np.array(u * sd))
            g = shell(oval(l, w, .5), .018, .036, rings=7, res=1, trim=False, lacquer=True)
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
    arm = tube(path, rad, sides=13, res=4)
    arm.paint(NAVY).tint(TEAL, lambda v, n: smoothstep(-n[:, 2] - n[:, 1] * .5, -.3, .5)).tint(PALE, lambda v, n: smoothstep(-n[:, 2] - n[:, 1] * .4, .45, .95) * .85)
    m.add(arm.surface('smooth'), bones=[SHOULDER, 'arm1.L', 'arm2.L', 'hand.L'], power=5, mirror=True)
    # Even rows of scales on the outside, the inside left smooth
    p, r = spline(path, 7), spline(rad, 7)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    sb = cum[np.argmin(np.linalg.norm(p - b, axis=1))]
    out = {'arm1.L': [], 'arm2.L': []}
    s, row, n = .14, 0, 5
    on = lambda s: np.array([np.interp(s, cum, p[:, k]) for k in range(3)])
    while s < cum[-1] - .06:
        q, rr = on(s), np.interp(s, cum, r.mean(1))
        t = unit(on(s + .02) - on(s - .02))
        o = unit(np.array((.15, .55, .8)) - t * t.dot((.15, .55, .8)))
        x = np.cross(t, o)
        wd = math.radians(98) * rr / n * 1.12
        for j in range(n + row % 2):
            an = math.radians((j - (n - 1 + row % 2) / 2) * 196 / n)
            if abs(an) > math.radians(97):
                continue
            nn = o * math.cos(an) + x * math.sin(an)
            dk = float(smoothstep(math.cos(an), -.1, .9))
            out['arm1.L' if s < sb else 'arm2.L'].append(scale(q + nn * rr * .97, t, nn, wd, wd * 2.35, mix('#1f63c4', ROYAL, dk), mix('#6cc0f8', SKY, dk), .10, rr))
        s += wd * 1.42
        row += 1
    for bn, o in out.items():
        m.add(merge(o, 'skin', 55).surface('smooth'), bn, mirror=True)
    # Shoulder armour: two broad lacquered plates that step down the arm, each with a smooth spike
    for i, (o, l, wd) in enumerate((((.31, -.10, 1.87), .44, .42), ((.47, -.07, 1.745), .38, .34))):
        d, nn = np.array((.75, .12, -.42 - .12 * i)), np.array((.45, -.25, .85))
        g = shell([(-wd * .5, 0), (-wd * .46, l * .30), (-wd * .22, l * .70), (0, l), (wd * .22, l * .70), (wd * .46, l * .30), (wd * .5, 0), (0, -l * .22)], .024, .070, res=3, lacquer=True)
        m.add(g.aim(o, d, nn), 'arm1.L', mirror=True)
        c = np.array(o) + unit(d) * l * .40 + unit(nn) * .062
        m.add(horn([c - unit(nn) * .02, c + unit(nn) * .08 + unit(d) * .03, c + unit(nn) * .13 + unit(d) * .13], [.050 - .008 * i, .036, 0], 12, 12, '#4f78d0', IVORY)[0], 'arm1.L', mirror=True)
    # Forearm: a gold armlet, vambrace plates, an elbow fin
    t = unit(w - b)
    for g in goldband(b * .84 + w * .16, t, .114, 6, w=.030):
        m.add(g, 'arm2.L', mirror=True)
    nn = unit(np.array((.10, .35, 1)) - t * t.dot((.10, .35, 1)))
    for i in range(2):
        o = b + (w - b) * (.32 + .25 * i) + nn * (.105 - .015 * i)
        m.add(shell(oval(.25 - .03 * i, .19 - .03 * i, .4), .018, .040, rings=7, res=1, trim=False, lacquer=True).bend_z(.13).aim(o, t + nn * .10, nn), 'arm2.L', mirror=True)
    m.add(horn([b - t * .02 + (0, .03, 0), b + (.03, .14, -.02), b + (.10, .30, -.10)], [.062, .040, 0], 14, 10, '#4f78d0', IVORY)[0], 'arm2.L', mirror=True)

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
    fan = Fan(paths, ws, lambda i, x: (.905 if i < 4 else .905 - .02 * x) * (1 - .16 * math.sin(math.pi * x)), sag=np.array((0, .06, 0)))
    g, u, t_ = fan.grid(6, 6)
    g.col[:, :3] = fin_colour(u)
    m.add(g, mirror=True)
    m.add(fan.rim(), mirror=True)
    m.add(fan.discs([(i, .5, .68, spot(.056)) for i in range(4)]), mirror=True)
    for i, (p, w_) in enumerate(zip(paths[:-1], ws)):
        m.add(ray(p[:-2], .037, w_, sides=9, n=14), mirror=True)
        d2 = unit(p[-1] - p[-4])                            # a claw in a coral cuff at the end of every ray
        o = p[-3]
        m.add(horn([o - d2 * .02, o + d2 * .07 + (0, -.012, 0), o + d2 * .16 + (0, -.060, 0)], [.023, .018, 0], 9, 9, '#e9c79a', '#fffaf0')[0], f'fin{i + 1}_2.L', mirror=True)
        m.add(ring(.023, .0095, 10, 5).aim(o, d2).paint(CORAL).surface('smooth'), f'fin{i + 1}_2.L', mirror=True)
    ax = unit(w - b)
    palm = tube([W - ax * .06, W + ax * .01, W + ax * .08], [(.064, .058), (.074, .064), (.044, .040)], sides=12, res=3)
    m.add(palm.paint(NAVY).surface('smooth'), 'hand.L', mirror=True)
    out = []
    for i in range(2):                                      # a cuff of scales closes over the roots of the rays
        for j in range(7):
            an = 2 * math.pi * (j + .5 * i) / 7
            x = unit(np.cross(ax, (0, 0, 1)))
            nn = x * math.cos(an) + np.cross(ax, x) * math.sin(an)
            up_ = float(smoothstep(nn[1] + nn[2] * .6, -.8, .8))
            out.append(scale(W + ax * (-.050 + .055 * i) + nn * (.066 - .008 * i), ax, nn, .036, .10, mix('#1f63c4', ROYAL, up_), mix('#6cc0f8', SKY, up_), .10, .07))
    m.add(merge(out, 'skin', 55).surface('smooth'), 'hand.L', mirror=True)
    for d, l in (((-.35, -1, .12), .23), ((.02, -1, -.45), .20)):
        d = unit(d)
        o = W + d * .035
        m.add(horn([o, o + d * l * .5 + (0, 0, .020), o + d * l + (0, 0, -.06)], [.038, .028, 0], 12, 10, '#e9c79a', '#fffaf0')[0], 'hand.L', mirror=True)
        m.add(ring(.038, .012, 12, 5).aim(o + d * .012, d).paint(CORAL).surface('smooth'), 'hand.L', mirror=True)


def gorget():
    """Pearl breastplate with the second lit pearl, on the scutes between the fore-fins."""
    s0 = S_ARM + .10
    T, B = C.at('T', s0), C.at('B', s0)
    put = lambda g: m.add(on_spine(g, s0))
    for side, tilt, w, l, ds, da in ((1, 62, .15, .36, .10, 34), (-1, 62, .15, .36, .10, -34), (1, 38, .19, .42, .05, 25), (-1, 38, .19, .42, .05, -25), (0, 0, .26, .50, 0, 0)):
        q, nr = C.skin(s0 + ds, -90 + da, .070 - .014 * abs(side))
        d = unit(T * math.cos(math.radians(tilt)) + B * side * math.sin(math.radians(tilt)))
        p = shell([(-w * .5, l * .10), (-w * .30, l * .30), (0, l * .52), (w * .30, l * .30), (w * .5, l * .10), (w * .22, -l * .24), (0, -l * .5), (-w * .22, -l * .24)], .022, .036, res=3)
        put(p.bend_z(.34).aim(q, d if side else T, nr))
    q, nr = C.skin(s0 + .015, -90, .128)
    g = ball((.068, .038, .082), 20, 12).aim(q, T, nr)
    g.paint(GLOW).tint(CORE, smoothstep((g.v - q) @ unit(T + nr), .02, .06))
    put(g.use('glow:' + GLOW))
    put(ring(.088, .017, 28, 8).scale(.86, 1, 1).rot(90).aim(q - nr * .010, T, nr).paint(GOLD).use('metal').surface('smooth'))


forefin()
gorget()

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
READY = ((-14, 30, 10, 26, 22, 10, 0, 6), (8, 0, 0, 14, 6, 4, 3, 6))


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
    q = np.arange(6) * math.pi / 3
    rg = x * np.cos(q)[:, None] + y * np.sin(q)[:, None]
    v = np.vstack([p + d * r, p + d * r * .55 + rg * r * .72, p - d * r * .15 + rg * r * .90, p - d * r * long])
    j = [(1 + i, 1 + (i + 1) % 6) for i in range(6)]
    f = [(0, a_, b_) for a_, b_ in j] + [(a_, a_ + 6, b_ + 6, b_) for a_, b_ in j] + [(13, b_ + 6, a_ + 6) for a_, b_ in j]
    return v, f, np.vstack([paint4(FOAM, a), paint4(mix(FOAM, c, .25), np.full(6, a)), paint4(mix(c, SEA, .15), np.full(6, a)), paint4(SEA, a * .15)])


def puff(p, r, nr=(0, 0, 1), c=FOAM, a=.5, n=18):
    """A soft round of mist."""
    x = unit(np.cross(nr, (.2, .35, .9)))
    y = np.cross(unit(nr), x)
    q = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = np.vstack([p, np.asarray(p) + r * (np.cos(q)[:, None] * x + np.sin(q)[:, None] * y)])
    return v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], paint4(c, np.r_[a, np.zeros(n)])


def blob(p, r, c=FOAM, shade='#9fe9f2', a=.95):
    """A lump of foam: white above, aqua below."""
    g = ball(r, 8, 5)
    q = g.v / r
    return g.v + p, g.f, paint4(mix(shade, c, smoothstep(q[:, 2], -.7, .4)), a)


def petal(o, d, up, l, w, curl, c0=SEA, c1=FOAM, a0=.25, a1=1.0, n=6):
    """One tongue of a splash: springs from o along d, bends towards up, ends in a point."""
    d, up = unit(d), unit(up)
    n = max(n, 8)                                           # round tongues, not shards
    t = np.linspace(0, 1, n)[:, None]
    P = np.asarray(o, float) + d * l * (t - .22 * curl * t ** 2) + up * l * curl * t ** 2
    side = unit(np.cross(d, up))
    ww = w * (np.sin(np.pi * (.02 + .98 * t[:, 0] ** .92)) ** .62 + .01)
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
    jetpart('fx_outer', [hose(32, 24, JL * 1.02, lambda t, a: wide(t) * (1 + .30 * flute(t, a, 3, 5)),
                              lambda t, a: mix(INK, SEA, flute(t, a, 3, 5) ** 2), lambda t, a: (.22 + .50 * flute(t, a, 3, 5)) * end(t))])
    jetpart('fx_sheath', [hose(32, 20, JL, lambda t, a: wide(t) * (.62 + .20 * flute(t, a, 2, -6)),
                               lambda t, a: mix(SEA, AQUA, flute(t, a, 2, -6)), lambda t, a: (.40 + .45 * flute(t, a, 2, -6)) * end(t))])
    # Corkscrew: three ribbons wound round the jet, widening towards the target
    cork = []
    for k in range(3):
        t = np.linspace(.03, .97, 72)
        a = TAU * (2.6 * t ** .85 + k / 3)
        rad = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
        q = wide(t) * 1.26 + .07
        cork.append(brush(rad * q[:, None] - np.outer(t * JL, (0, 1, 0)), unit(np.array((0, 1.0, 0)) + rad * .30), (.045 + .085 * t) * (1 + .25 * np.sin(a + k)), a=(1, .85, .05)))
    jetpart('fx_cork', cork)
    jetpart('fx_core', [hose(24, 14, JL * .985, lambda t, a: wide(t) * (.30 + .06 * np.cos(2 * a + TAU * 7 * t)) * np.minimum(1, (1 - t) * 9 + .1),
                             lambda t, a: mix('#ffffff', CORE, t), lambda t, a: np.minimum(1, (1 - t) * 12) * .97)])
    # Foam edge: collars of torn foam that race down the jet, and lumps that ride on its crests
    foam = []
    for u in (.10, .32, .56, .80):
        n = 7
        for i in range(n):
            a = TAU * (i + rw.uniform(-.15, .15)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            foam.append(petal(d * wide(u) * 1.05 + (0, -JL * u, 0), d * .55 + (0, .8, 0), d, wide(u) * rw.uniform(.8, 1.0), .045 + .075 * u, .5, AQUA, FOAM, .1, .95, n=6))
    for i in range(12):
        u, a = rw.uniform(.08, .97), rw.uniform(0, TAU)
        d = np.array((math.cos(a), 0, math.sin(a)))
        foam.append(drop(d * wide(u) * rw.uniform(1.0, 1.35) + (0, -JL * u, 0), d * .25 + (0, -1, 0), rw.uniform(.014, .026) * (1 + 1.6 * u), 3.5, AQUA))
    jetpart('fx_foam', foam)
    drops = []
    for i in range(26):
        u, a = rw.uniform(.05, 1.0), rw.uniform(0, TAU)
        d = np.array((math.cos(a), 0, math.sin(a)))
        drops.append(drop(d * (wide(u) * rw.uniform(1.4, 2.5) + .05) + (0, -JL * u, 0), d * rw.uniform(.1, .5) + (0, -1, 0), rw.uniform(.014, .036), rw.uniform(2, 4.5), rw.choice([AQUA, GLOW, SEA])))
    jetpart('fx_drops', drops)
    # Muzzle burst
    burst = []
    for lay, (n, l, c) in enumerate(((7, .55, SEA), (6, .42, GLOW), (6, .26, FOAM))):
        for i in range(n):
            a = TAU * (i + .3 * lay + rw.uniform(-.2, .2)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            burst.append(petal(d * .06 + (0, -.30, 0), d * (1 - .2 * lay) + (0, -.7 - .3 * lay, 0), (0, 1, 0), l * rw.uniform(.9, 1.15), .085, .35, c, FOAM, .3, .95, n=6))
    jetpart('fx_burst', burst)
    # Charge: a bead of light in the throat with currents round it, and water drawn in from the air
    ch = [puff((0, -.12, 0), .42, (0, 1, 0), GLOW, .55, 24)]
    g = ball(.105, 20, 12)
    ch.append((g.v + (0, -.12, 0), g.f, paint4(mix(GLOW, '#ffffff', smoothstep(-g.v[:, 1], -.10, .06)), .95)))
    for k in range(4):
        t = np.linspace(0, 1, 14)
        a = TAU * (.62 * t + k / 4)
        q = .15 + .20 * t
        ch.append(brush(np.stack([q * np.cos(a), -.12 - .10 * np.sin(a * 2 + k), q * np.sin(a)], 1), np.stack([np.cos(a), .3 + 0 * a, np.sin(a)], 1), .035 * np.sin(np.pi * t) + .004, a=(1, .8, .2)))
    jetpart('fx_charge', ch)
    ga = []
    for i in range(18):
        d = unit(rw.normal(size=3) * (1, .8, 1) + (0, -.5, 0))
        ga.append(drop(d * rw.uniform(.55, 1.15), -d, rw.uniform(.014, .030), rw.uniform(3, 6), rw.choice([AQUA, GLOW]), .95))
    jetpart('fx_gather', ga)
    # Splash crown where it lands, thrown out sideways and back; its drops and its mist move on their own
    mist = [puff(np.array((math.cos(a) * q, rw.uniform(-.1, .25), math.sin(a) * q)), rw.uniform(.34, .60), unit((math.cos(a) * .9, rw.uniform(.5, 1.2), math.sin(a) * .9)), mix(FOAM, AQUA, rw.uniform(0, .5)), .45, 18)
            for a, q in ((TAU * (i + rw.uniform(-.3, .3)) / 14, rw.uniform(.55, .85)) for i in range(14))]
    a = np.linspace(0, TAU, 56, endpoint=False)
    rad = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    mist.append(brush(rad * (1.0 + .05 * np.sin(5 * a))[:, None], rad, .10 + .04 * np.sin(3 * a + 1), a=(.9, .5, 0), closed=True))
    jetpart('fx_mist', mist, AIM)
    crown = []
    for lay, (n, l, w, back, c) in enumerate(((11, 1.15, .165, .45, INK), (9, .86, .15, .85, SEA), (7, .52, .12, 1.4, GLOW))):
        for i in range(n):
            a = TAU * (i + .5 * lay + rw.uniform(-.25, .25)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            up = 1.18 if math.sin(a) > 0 else .88
            crown.append(petal(d * .10, d + (0, back * .35, 0), (0, 1, 0), l * up * rw.uniform(.85, 1.15), w, .50 + .1 * lay, c, FOAM, .80, 1, n=8))
    for i in range(12):                                     # white heart, spiky rather than round
        a = TAU * (i + rw.uniform(-.25, .25)) / 12
        d = np.array((math.cos(a), 0, math.sin(a)))
        crown.append(petal(d * -.06, d + (0, rw.uniform(-.5, .3), 0), (0, 1, 0), rw.uniform(.26, .52), .085, .2, '#ffffff', '#ffffff', 1, .9, n=4))
    jetpart('fx_crown', crown, AIM)
    sp = []
    for i in range(24):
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
                t = np.linspace(0, 1, 44 if n < 3 else 30)
                a = sgn * TAU * (t * (.90 / n) + k / n + seed * z)
                zz = z + .26 * (t - .5) + .05 * np.sin(3 * a)
                P = rnd(a, zz, wall_r(zz) + .10 * np.sin(2 * a + z))
                out.append(brush(P, np.tile((0, 0, 1.0), (len(t), 1)), w * np.sin(np.pi * t ** .7) ** .8 + .008, *c, a=(1, .78, .10)))
        return out
    # Veil: thin standing sheet of water with streaks, so the monster still shows through
    n, h = 80, 6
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
    for i in range(20):
        a = TAU * (i + rw.uniform(-.2, .2)) / 20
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
        v = np.array([o + l * (x * s + up * hh * q[0] + y * w * q[1]) for s, hh, w in rows for q in ((math.cos(e), math.sin(e)) for e in np.arange(8) * math.pi / 4)])
        f = [(8 * i + j, 8 * i + (j + 1) % 8, 8 * i + 8 + (j + 1) % 8, 8 * i + 8 + j) for i in range(4) for j in range(8)]
        col = np.vstack([paint4(np.array([col3(q) for q in (c1, c1, c0, FOAM, FOAM, FOAM, c0, c1)]), 1) for _ in rows])
        fish.append((v, f, col))
        fins = np.array([o + l * (x * s + up * q) for s, q in ((-.80, 0), (-1.45, .42), (-1.20, 0), (-1.45, -.42), (.25, .34), (-.30, .70), (-.45, .24))])
        fish.append((fins, [(0, 1, 2), (0, 2, 3), (4, 5, 6)], paint4(np.array([col3(c) for c in (c0, c1, c0, c1, c0, c1, c1)]), .95)))
        g = ball(l * .075, 7, 4)
        for sg in (1, -1):
            fish.append((g.v + o + l * (x * .62 + up * .08 + y * sg * .13), g.f, paint4(INK, 1)))
    for i in range(16):
        a, z = rw.uniform(0, TAU), rw.uniform(.2, 1.5)
        fish.append(blob(rnd(a, z) * (.96, .96, 1), rw.uniform(.012, .026), CORE, AQUA, .8))
    put('fx_fish', fish)
    ri = []
    for a in rw.uniform(0, TAU, 28):
        z = rw.uniform(.9, 2.2)
        d = np.array((-math.sin(a), math.cos(a), rw.uniform(.6, 1.6)))
        ri.append(drop(rnd(a, z, wall_r(1.4) + rw.uniform(-.15, .28)), d, rw.uniform(.016, .036), rw.uniform(1.8, 3.5), rw.choice([AQUA, GLOW, SEA])))
    put('fx_rain', ri)
    gr = []
    for r, w, al in ((2.42, .16, .8), (2.80, .10, .55)):
        a = np.linspace(0, TAU, 110, endpoint=False)
        d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        q = r + .04 * np.sin(3 * a + r)
        gr.append(brush(d * q[:, None] + (0, 0, .03), d, w * (1 + .4 * np.sin(4 * a)), a=(al, al * .6, 0), closed=True))
    for i in range(16):
        a = TAU * (i + rw.uniform(-.25, .25)) / 16
        d = np.array((math.cos(a), math.sin(a), 0))
        gr.append(petal(d * 2.25 + (0, 0, .02), d + (0, 0, .5), (0, 0, 1), rw.uniform(.22, .42), .07, .3, SEA, FOAM, .3, .95, n=4))
    put('fx_ground', gr)
    # The blow lands on the front of the wall
    o = WC + np.array((-.10, -wall_r(1.45) - .06, 1.45))
    ba = [puff((0, -.02, 0), .85, (0, 1, 0), GLOW, .6, 28)]
    for lay, (n, l, w, c) in enumerate(((11, 1.0, .135, SEA), (9, .62, .11, GLOW))):
        for i in range(n):
            a = TAU * (i + .5 * lay + rw.uniform(-.25, .25)) / n
            d = np.array((math.cos(a), 0, math.sin(a)))
            ba.append(petal(d * .12, d + (0, -.25 - .3 * lay, 0), np.array((-d[2], -.3, d[0])) * (.6 if i % 2 else -.6) - (0, 0, .7), l * rw.uniform(.8, 1.2), w, .42, c, FOAM, .45, 1, n=8))
    a = np.linspace(0, TAU, 64, endpoint=False)
    rad = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    for r, w in ((.62, .07), (1.12, .05)):
        ba.append(brush(rad * r - (0, .05, 0), rad, w * (1 + .35 * np.sin(2 * a + r)), a=(1, .7, 0), closed=True))
    for i in range(10):
        a = TAU * (i + rw.uniform(-.2, .2)) / 10
        d = np.array((math.cos(a), 0, math.sin(a)))
        ba.append(petal((0, -.10, 0) - d * .04, d + (0, -.2, 0), (0, -1, 0), rw.uniform(.22, .55), .075, .1, '#ffffff', '#ffffff', 1, .9, n=4))
    for i in range(14):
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

SUM = 60


def summon(f):
    """Her entrance: she lies curled over her own coil, water runs round her, then she rears up, opens her crown of fins and roars."""
    lag = (0, 0, 0, .5, 1.1, 1.7)
    low = GUARDED + np.array([(0, 0, 0), (0, .02, -.02), (.02, .04, -.10), (.02, .04, -.24), (0, .02, -.40), (0, -.06, -.62)])
    tall = BACKED + np.array([(0, 0, 0), (0, 0, 0), (0, 0, .02), (0, .02, .05), (0, -.16, .10), (0, -.30, .14)])
    keys = {0: low, 9: low + (0, 0, -.02), 27: tall, 36: tall + (0, -.05, .02), 43: tall + (0, -.04, 0), 57: ST0}
    st = np.stack([track(f - lag[i], {k: v[i] for k, v in keys.items()}) for i in range(6)])
    roar = track(f, {0: 0, 27: 0, 31: 1, 42: 1, 48: 0, SUM: 0})
    st[5] += (.016 * math.sin(f * 2.1) * roar, 0, .010 * math.sin(f * 2.5) * roar)
    fold = (30, 34, 0, 10, 26, 8, -9, 16)
    wide = ((16, -14, 0, 20, 4, -6, 8, -6), (24, -16, 0, 20, 4, -6, 8, -6))
    P = pose(st=st, ph=f / SUM, sway=track(f, {0: .1, 30: .1, SUM: 1}), ripple=track(f, {0: .4, 20: .6, 32: 1.6, 44: 1.2, SUM: 1}),
             head=track(f, {0: (26, 0, 0), 9: (28, 0, 0), 24: (-14, 0, 0), 30: (-20, 0, 0), 42: (-18, 0, 0), 56: (0, 0, 0), SUM: (0, 0, 0)}),
             jaw=track(f, {0: -11, 20: -11, 26: 6, 31: 36, 42: 33, 49: 2, SUM: 0}), flare=track(f, {0: -34, 16: -34, 28: 30, 34: 22, 43: 24, 54: -4, SUM: 0}),
             cup=track(f, {0: 24, 16: 24, 27: 0, SUM: 0}), shake=2.6 * roar * math.sin(f * 2.3),
             arms=[track(f - i, {0: fold, 11: fold, 28: wide[i], 43: wide[i], 57: READY[i]}) for i in (0, 1)],
             tight=track(f, {0: 1.3, 10: 1.4, 27: .1, SUM: 0}), tail=track(f, {0: -9, 12: -9, 28: 6, 42: 4, SUM: 0}), flick=track(f, {0: 0, 24: 0, 29: 20, 35: -10, 41: 0, SUM: 0}),
             drag=track(f, {0: 0, 12: 0, 21: 30, 29: -16, 36: 6, 44: 0, SUM: 0}), lid=track(f, {0: 46, 8: 46, 16: 0, SUM: 0}), lick=track(f, {0: 0, 30: 0, 34: 9, 42: 9, 50: 0, SUM: 0}))[0]
    dn = np.array((0, 0, 1.0))
    if 1 <= f <= 40:                                        # the tide runs round her once and falls
        up = track(f, {1: .001, 6: .45, 20: .95, 27: .80, 34: .30, 40: .001})
        w = track(f, {1: .70, 20: .98, 40: 1.25})
        for b, sp in (('fx_wallA', 12), ('fx_ground', -5)):
            fxset(P, b, (w if up > .02 else .001, up, w if up > .02 else .001), spin=sp * f, axis=dn)
        if f >= 20:
            fxset(P, 'fx_rain', (w, up, w) if up > .05 else .001, spin=8 * f, axis=dn)
    return P


clip('summon', SUM, summon, fine=((1, 42),))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=29, yaw=-30, pitch=9, zoom=1.34, shift=(-.104, -.048)))

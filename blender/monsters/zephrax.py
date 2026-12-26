"""Aquilorn, Tempest Roc - an armoured storm eagle.

Sections: skeleton, feather and armour builders, body, wings, tail, legs, head, armour, effects, posing, clips.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *
from forge import _norm


class Roc(Monster):
    def _weights(s, g):
        """Like the kit's, but a bone's pull fades to nothing instead of stopping short: no crease on a bent neck or shoulder."""
        kind, names, power = g.w
        if kind == 'rigid':
            return super()._weights(g)
        d = []
        for n in names:
            a, b, _ = s.bones[n]
            ab = b - a
            t = np.clip(((g.v - a) @ ab) / (ab @ ab + 1e-12), 0, 1)
            d.append(np.linalg.norm(g.v - (a + t[:, None] * ab), axis=1))
        d = np.array(d) + 1e-4
        w = (d.min(0) / d) ** power
        w = np.maximum(w - np.maximum(np.sort(w, axis=0)[-5] if len(names) > 4 else 0, .03), 0)
        return {n: q for n, q in zip(names, w / w.sum(0))}


m = Roc('zephrax', 'Aquilorn, Tempest Roc', attribute='WIND', type='Winged Beast', level=4, atk=1800, defense=1300,
            deck='Myth', range='melee', reach=3.7, accent='#8dff5a',
            lore='It nests in the eye of a storm that has never stopped. Sailors count its wing beats, '
                 'for on the ninth the sky comes down.')

# The plumage of the Myth deck is gold: from honey (NIGHT) over full gold to pale gold, with turquoise only at the tips.
NIGHT, EMERALD, TEAL, TURQ, ICE, WHITE = '#8a4a08', '#c47a0c', '#dc9a1c', '#eeb52e', '#f8cc5c', '#ffe298'
TIP, SHAFT = '#19c9bd', '#fff0b8'
LIME, GOLD0, GOLD1, GOLD2, ETCH = '#8dff5a', '#5a2c16', '#9c582c', '#e0a468', '#2a1408'      # the armour is dark bronze
SCALE0, SCALE1, SCALE2 = '#8f4312', '#e8952a', '#ffd070'
INDIGO0, INDIGO1 = '#1d1f5c', '#4757c9'
MASK0, MASK1, MASK2 = '#a85f0c', '#f0ae24', '#fff0a4'             # the storm mask and the talons are bright gilding
A3 = lambda *p: np.asarray(p, float)
sin, cos = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))
lerp = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
ray = lambda a: A3(cos(a), 0, sin(a))
RND = np.random.RandomState(7)

# ---------------------------------------------------------------- skeleton
HEAD = A3(0, -.38, 2.56)                     # head joint; the head is modelled around it, then scaled by HS
HS = 1.5
hd = lambda x, y, z: HEAD + A3(x, y, z) * HS

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .2, 1.2), (0, .1, 1.45), 'root')
m.bone('spine', (0, .1, 1.45), (0, 0, 1.7), 'hips')
m.bone('chest', (0, 0, 1.7), (0, -.02, 2.02), 'spine')
m.bone('neck1', (0, -.02, 2.02), (0, -.05, 2.24), 'chest')
m.bone('neck2', (0, -.05, 2.24), (0, -.18, 2.43), 'neck1')
m.bone('neck3', (0, -.18, 2.43), HEAD, 'neck2')
m.bone('head', HEAD, hd(0, -.1, .3), 'neck3')
m.bone('jaw', hd(0, -.08, .035), hd(0, -.34, .0), 'head')
m.bone('tongue', hd(0, -.14, .05), hd(0, -.34, .05), 'jaw')
EYE = A3(.09, -.208, .15)                    # eyeball centre, in head units
m.bone('lid.L', hd(*EYE), hd(*(EYE + A3(.05, -.03, .03))), 'head')
m.bone('crest1', hd(0, .0, .22), hd(0, .22, .33), 'head')
m.bone('crest2', hd(0, .22, .33), hd(0, .5, .42), 'crest1')
m.bone('crestS.L', hd(.06, .0, .2), hd(.2, .25, .3), 'head')

S, E, W, T = A3(.40, .14, 1.97), A3(.90, .24, 2.07), A3(1.42, .14, 2.31), A3(1.76, .10, 2.28)
m.chain('arm', [S, E, W, T], 'chest', '.L')
m.bone('pad.L', (.38, .02, 2.02), (.64, -.06, 2.16), 'chest')
NP = 7
PRIM = []                                    # (root, angle above horizontal, length)
for i in range(NP):
    t = i / (NP - 1)
    PRIM.append((lerp(W, T, .02 + .95 * t) + A3(0, 0, -.01), -86 + 76 * t ** 1.05, .94 + .34 * math.sin(math.pi * (.12 + .68 * t))))
for i, (p, a, l) in enumerate(PRIM):
    m.bone(f'prim{i + 1}.L', p, p + ray(a) * .4, 'arm3.L')
NS = 6
SECO = []
for i in range(NS):
    t = i / (NS - 1)
    SECO.append((lerp(E, W, -.02 + .98 * t) + A3(0, 0, -.02), -104 + 16 * t, .74 + .2 * t))
for i in range(4):
    p, a, l = SECO[(3 * i + 1) // 2]
    m.bone(f'sec{i + 1}.L', p, p + ray(a) * .35, 'arm2.L')
m.bone('ter.L', lerp(S, E, .5), lerp(S, E, .5) + ray(-104) * .3, 'arm1.L')

HIP1, KNEE, HOCK, ANK = A3(.25, .12, 1.27), A3(.40, -.16, 1.03), A3(.43, .24, .63), A3(.47, -.02, .11)
m.chain('leg', [HIP1, KNEE, HOCK, ANK], 'hips', '.L')
m.bone('foot.L', ANK, ANK + A3(0, -.12, -.04), 'leg3.L')
TOES = [(-26, .29, 'toe1.L'), (9, .37, 'toe2.L'), (44, .3, 'toe3.L'), (189, .19, 'toeB.L')]     # angle, length, bone
for a, l, b in TOES:
    d = A3(sin(a), -cos(a), 0)
    m.bone(b, ANK + d * .05 + A3(0, 0, -.03), ANK + d * (.05 + l) + A3(0, 0, -.05), 'foot.L')

m.bone('tail', (0, .36, 1.12), (0, .62, 1.0), 'hips')
m.chain('tm', [(0, .62, 1.0), (0, .95, .85), (0, 1.35, .74)], 'tail')
TAIL = [A3(.07, .6, 1.02), A3(.24, 1.02, .82), A3(.5, 1.45, .66), A3(.84, 1.88, .72)]
m.chain('tl', TAIL, 'tail', '.L')
PLUME = [A3(.34, .24, 1.26), A3(.66, .55, 1.27), A3(1.02, .92, 1.06), A3(1.38, 1.32, 1.06)]
m.chain('pl', PLUME, 'hips', '.L')
BAN = [A3(.16, .34, 2.08), A3(.24, .62, 1.86), A3(.34, .86, 1.52), A3(.44, 1.02, 1.14)]          # war ribbons
m.chain('ban', BAN, 'chest', '.L')

for i in range(2):
    m.bone(f'fx_cut{i + 1}', (0, -2.3, 1.5), (0, -2.3, 1.9), 'root')
BOLTS = {'fx_boltA.L': ((1.5, -2.5, 2.7), (.3, -4.4, .2), 3), 'fx_boltB.L': ((1.0, -2.6, 1.9), (1.2, -4.5, .5), 8),
         'fx_boltC.L': ((.45, -2.4, 3.0), (.12, -4.7, 1.0), 15)}
for n, (a, b, _) in BOLTS.items():
    m.bone(n, a, A3(*a) + A3(0, 0, .3), 'root')
m.bone('fx_claw', (0, -3.7, 1.45), (0, -3.7, 1.85), 'root')
m.bone('fx_gust', (0, 0, .05), (0, 0, .4), 'root')
m.bone('fx_burst', (0, -1.2, 1.25), (0, -1.2, 1.6), 'root')
m.bone('fx_streak', (0, -1.0, 1.4), (0, -1.0, 1.8), 'root')
NF = 6
for i in range(NF):
    m.bone(f'fx_plume{i + 1}', (.5 * (-1) ** i, -2.4, 1.4), (.5 * (-1) ** i, -2.4, 1.7), 'root')
CY = 5
for i in range(CY):
    m.bone(f'fx_cy{i + 1}', (0, -.1, .20 + .46 * i), (0, -.1, .43 + .46 * i), 'root')
for i in range(3):
    m.bone(f'fx_row{i + 1}', (0, -.1, .02), (0, -.1, .4), 'root')
    m.bone(f'fx_zap{i + 1}', (0, -.1, .6 + .7 * i), (0, -.1, .9 + .7 * i), 'root')
RUN = [0, 2, 4, 6]                           # the primaries whose edges carry a running bolt
for k, i in enumerate(RUN):
    m.bone(f'fx_run{k + 1}.L', PRIM[i][0], PRIM[i][0] + ray(PRIM[i][1]) * .3, f'prim{i + 1}.L')
m.mirror_bones()
BODY = ['hips', 'spine', 'chest', 'neck1', 'neck2', 'neck3', 'head', 'arm1.L', 'arm1.R', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R', 'tail']

COUNT = {}


def tally(tag):
    n = sum(len(q) - 2 for g in m.parts for q in g.f)
    COUNT[tag] = n - sum(COUNT.values())


# ---------------------------------------------------------------- feathers: smooth leaves with a soft gradient and a clean shaft
SHAPES = {                                   # half width along the feather; all end in a round tip
    'blade': [(0, .3), (.15, .62), (.38, .92), (.6, 1), (.78, .9), (.9, .66), (.97, .36), (1, 0)],
    'tile': [(0, .55), (.25, .88), (.5, 1), (.72, .94), (.88, .7), (.965, .38), (1, 0)],
    'long': [(0, .45), (.3, .9), (.5, 1), (.75, .82), (.9, .52), (.97, .28), (1, 0)],
    'plume': [(0, .16), (.3, .3), (.55, .55), (.77, 1), (.9, .82), (.97, .46), (1, 0)],
}
PROFILE = {k: spline(q, 8) for k, q in SHAPES.items()}


def feather(length, width, shape='tile', stops=((0, EMERALD), (1, TURQ)), ridge=.018, thick=.014, sweep=0., curve=0.,
            curl=0., twist=0., flat=False, shaft=None, rows=0, eye=None):
    """Grows along +Z, front towards -Y, leading edge towards -X.
    stops [(t, colour)]: a smooth gradient. curve bends it forward evenly, curl only at the tip. shaft: colour of the raised
    rachis. eye (t, radius): a peacock mark. flat: plain back, for feathers seen from one side."""
    pr = PROFILE[shape]
    st, sc = [t for t, _ in stops], np.array([rgb(c) for _, c in stops])
    half = lambda t: max(0., float(np.interp(t, pr[:, 0], pr[:, 1]))) * width / 2
    # The section is a soft lens: round edges, no knife edges.
    us = [(-math.cos(math.radians(x)), x > 180) for x in (range(0, 360, 60) if flat else range(0, 360, 45))]

    def at(t, u, lift=0., back=False):
        x, h = u * half(t), ridge * (1 - .8 * t)
        e = math.sqrt(max(0, 1 - u * u)) * min(1, half(t) / width * 4 + .12)
        y = (thick / 2 + h * (.25 if flat else .6)) * e + lift if back else -(thick / 2 + h) * e - lift
        k = math.radians(twist * t)
        return A3(sweep * length * t * t + x * math.cos(k) - y * math.sin(k),
                  -(curve * t * t + curl * t ** 4) * length + x * math.sin(k) + y * math.cos(k), t * length)
    tint = lambda t: np.array([np.interp(t, st, sc[:, q]) for q in range(3)])
    n = rows or (6 if flat else 10)
    ts = [1 - (1 - i / n) ** 1.6 for i in range(n)]
    v, col, f, k = [], [], [], len(us)
    for t in ts:
        c = tint(t)
        for u, b in us:
            v.append(at(t, u, 0, b))
            col.append((*(c * (1 - .16 * (1 - abs(u)) * (1 - t))), 1))
    for i in range(n - 1):
        a, b = k * i, k * i + k
        f += [(a + j, a + (j + 1) % k, b + (j + 1) % k, b + j) for j in range(k)]
    a = k * (n - 1)
    v.append(at(1, 0))
    col.append((*tint(1), 1))
    f += [(a + j, a + (j + 1) % k, a + k) for j in range(k)] + [tuple(range(k))[::-1]]
    if shaft is not None and not flat:       # raised rachis: an open roof along the middle, so it gets no ink line
        s0 = rgb(shaft)
        for back in (False, True):
            q, tt = len(v), ts[:-1]
            for t in tt:
                w, e = max(.008, width * .05 * (1 - .7 * t)), .004 + width * .018 * (1 - .6 * t)
                p, sg = at(t, 0, .001, back), 1 if back else -1
                v += [p + A3(-w, 0, 0), p + A3(0, sg * e, 0), p + A3(w, 0, 0)]
                col += [(*(s0 * .9), 1), (*s0, 1), (*(s0 * .9), 1)]
            for i in range(len(tt) - 1):
                a, b = q + 3 * i, q + 3 * i + 3
                for j in (0, 1):
                    f.append((a + j, a + j + 1, b + j + 1, b + j)[::-1 if back else 1])
    if eye:
        te, re_ = eye
        for j, (r, c) in enumerate(((1, GOLD2), (.78, EMERALD), (.5, LIME))):
            q, n_ = len(v), 18
            pts = [(0, 0)] + [(math.cos(a), math.sin(a) * 1.5) for a in np.linspace(0, 2 * np.pi, n_, endpoint=False)]
            for x, z in pts:
                t = te + z * re_ * r / length
                v.append(at(t, np.clip(x * re_ * r / max(half(t), 1e-3), -1, 1), .008 + .004 * j))
                col.append((*rgb(c), 1))
            f += [(q, q + 1 + i, q + 1 + (i + 1) % n_) for i in range(n_)]
    g = Geo(v, f, col, sharp=180).surface('smooth')
    z = np.clip(g.v[:, 2] / length, 0, 1)    # the baked pattern: straight, with the shaft at x = 0
    g.p0 = np.stack([g.v[:, 0] - sweep * length * z * z, g.v[:, 1], g.v[:, 2]], 1)
    return g


def grade(*q):
    """grade('c0', .5, 'c1', .8, 'c2') -> a soft gradient that turns at .5 and .8."""
    out = [(0, q[0])]
    for i in range(1, len(q), 2):
        lo = q[i - 2] if i > 1 else 0
        hi = q[i + 2] if i + 2 < len(q) else 1
        out += [(q[i] - min(.13, (q[i] - lo) / 2), q[i - 1]), (q[i] + min(.13, (hi - q[i]) / 2), q[i + 1])]
    return out + [(1, q[-1])]


def along(g, path, up=(0, 0, 1)):
    """Lay a straight feather (grown along +Z) on a curve, its front towards `up`."""
    sp = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))])
    tg = np.gradient(sp, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    at = lambda arr, z: np.stack([np.interp(z, d, arr[:, k]) for k in range(3)], 1)
    z = g.v[:, 2] / g.v[:, 2].max() * d[-1]
    P, Tn = at(sp, z), at(tg, z)
    N = np.asarray(up, float) - Tn * (Tn @ np.asarray(up, float))[:, None]
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    g.v = P + g.v[:, :1] * np.cross(-N, Tn) - g.v[:, 1:2] * N
    return g


arclen = lambda path: float(np.linalg.norm(np.diff(spline(path, 12), axis=0), axis=1).sum())


# ---------------------------------------------------------------- armour builders. All are modelled facing -Y.
class Set(list):
    """Parts that move together. move, rot, scale, aim, warp and bend_z work on all of them."""

    def __getattr__(s, name):
        def run(*a, **k):
            for g in s:
                getattr(g, name)(*a, **k)
            return s
        return run

    def add(s, bone=None, **kw):
        for g in s:
            m.add(g, bone, **kw)


def gold(g, lo=GOLD1, hi=GOLD2, axis='z'):
    return g.grad(lo, hi, axis).use('metal').surface('metal', 1, .5)


def strip(P, N, w, lift=.003, taper=False):
    """Inlaid line lying on a surface. Open geometry, so it gets no ink outline."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    n = len(P)
    sd = np.cross(N, np.gradient(P, axis=0))
    sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-9
    k = np.sin(np.linspace(.08, np.pi - .08, n))[:, None] ** .6 if taper else 1
    v = np.concatenate([P + sd * w / 2 * k + N * lift, P - sd * w / 2 * k + N * lift])
    return Geo(v, [(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)], sharp=180)


def tree_of(g):
    return BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)


def gplate(outline, thick=.03, bulge=.05, k=.78, rings=4, res=3, lo=GOLD0, hi=GOLD2, mid=GOLD1):
    """Polished gold plate in two steps: a deep border and a bright raised centre. The outline is rounded."""
    o = np.asarray(outline, float)
    c = o.mean(0)
    return Set([gold(plate(o, thick, bulge, rings=2, res=res, sharp=60), lo, mid),
                gold(plate(c + (o - c) * k, .022, bulge * k * k, rings=rings, res=res, sharp=60).move(0, -(thick / 2 + bulge * (1 - k * k)) - .008, 0), mid, hi)])


def gplume(l, w, lo=GOLD0, hi=GOLD2, mid=GOLD1, **kw):
    """A feather of polished gold."""
    kw = {'shape': 'tile', 'ridge': .032, 'thick': .022, 'shaft': None, 'rows': 8, **kw}
    return feather(l, w, kw.pop('shape'), [(0, lo), (.55, mid), (1, hi)], **kw).use('metal').surface('metal', 1, .5)


def cab(r, seg=20):
    """Smooth glowing wind gem in a round gold bezel, facing -Y."""
    dome = lathe([(r, -.1 * r), (r * .95, .2 * r), (r * .74, .42 * r), (r * .4, .54 * r), (0, .58 * r)], seg, res=2, sharp=180)
    dome.grad('#17963f', LIME, 'y', lo=-r, hi=r * .3).tint('#f2ffd8', lambda v, n: smoothstep(np.hypot(v[:, 0] + r * .3, v[:, 1] - r * .35), r * .34, r * .12))
    return Set([dome.use('glow:' + LIME), gold(ring(r * 1.1, r * .21, seg, 8, sharp=180), GOLD1, GOLD2)]).rot(90, 0, 0)


def torc(rx, ry, cy, z, r=.03, tilt=0., seg=48, front=.3):
    """Smooth round collar, thicker in front."""
    g = ring(1, r, seg, 10, sharp=180)
    a, q = np.arctan2(g.v[:, 1], g.v[:, 0]), np.hypot(g.v[:, 0], g.v[:, 1]) - 1
    k = 1 + front * np.clip(-np.sin(a), 0, 1) ** 1.5
    g.v = np.stack([np.cos(a) * (rx + q * k), cy + np.sin(a) * (ry + q * k), z + g.v[:, 2] * k + tilt * np.sin(a)], 1)
    return gold(g, GOLD1, GOLD2)


# ---------------------------------------------------------------- body: one smooth form, with a few ordered rows of large feathers
torso = tube([(0, .46, 1.07), (0, .26, 1.18), (0, .1, 1.42), (0, -.08, 1.72), (0, -.04, 2.0), (0, -.05, 2.24), (0, -.19, 2.44), (0, -.38, 2.6)],
             [(.12, .09), (.25, .21), (.31, .29), (.43, .42), (.36, .32), (.2, .2), (.155, .16), (.14, .14)], sides=26, res=6)
parts = [torso, ball((.21, .23, .33)).rot(-16, 0, 0).move(0, -.4, 1.74)]    # keel
for q in (1, -1):
    parts.append(ball((.2, .2, .22)).move(q * .36, .06, 1.92))              # shoulder
    parts.append(ball((.17, .12, .26)).rot(0, q * 12, 0).move(q * .2, .26, 1.82))      # back muscle
    parts.append(tube([(q * .21, .16, 1.34), HIP1 * [q, 1, 1] + A3(q * .03, -.03, -.06), KNEE * [q, 1, 1] + A3(q * -.01, .1, 0),
                       lerp(KNEE, HOCK, .6) * [q, 1, 1] + A3(0, .03, 0), HOCK * [q, 1, 1] + A3(0, .0, .05)],
                      [.2, .235, .205, .135, .08], sides=16))
    parts.append(tube([(q * .3, .12, 1.95), S * [q, 1, 1] + A3(q * .2, .03, .02), E * [q, 1, 1]], [.17, .13, .09]))
body = fuse(parts, voxel=.049, smooth=8, tris=99999)
body.paint(EMERALD).tint(TEAL, lambda v, n: smoothstep(-n[:, 1], -.55, .1)).tint(TURQ, lambda v, n: smoothstep(-n[:, 1], -.05, .5))
body.tint(WHITE, lambda v, n: smoothstep(-n[:, 1], .4, .95) * smoothstep(v[:, 2], 1.12, 1.5) * .6)
m.add(body.surface('smooth'), bones=BODY, power=5)
bvh = tree_of(body)


def surf(c, d, far=.9, tree=None):
    c, d = Vector(c), Vector(d).normalized()
    hit = (tree or bvh).ray_cast(c + d * far, -d, far)
    if hit[0] is None:
        return None
    return hit[0], hit[1] if hit[1].dot(d) > 0 else -hit[1]


def coat(axis, rows, colour, bones=BODY, tree=None, off=0, power=5, shape='tile', far=.9, post=None, wide=1.4, ridge=.024, even=0):
    """Rows of overlapping feathers laid evenly over a surface. axis: points from the top down.
    rows: (t, count, half angle, length, lift). off: middle of the arc in degrees, 0 is the front. Widths follow the spacing."""
    ax = spline(axis, 12)
    for k, (t, n, half, l, lift) in enumerate(rows):
        x = t * (len(ax) - 1)
        i = min(int(x), len(ax) - 2)
        c = lerp(ax[i], ax[i + 1], x - i)
        down = Vector(ax[min(i + 3, len(ax) - 1)] - ax[max(i - 2, 0)]).normalized()
        full = half > 179

        def hit(a):
            d = Vector((sin(a), 0, cos(a))) if abs(down.y) > .8 else Vector((sin(a), -cos(a), 0))
            return surf(c, d - down * d.dot(down), far, tree)
        A = np.linspace(-half, half, 73)
        Q = [hit(a + off) for a in A]
        ok = [j for j, h in enumerate(Q) if h is not None]
        P = np.array([Q[j][0] for j in ok])
        s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for j in range(n):                   # even spacing along the surface, not in angle
            u = (j + .5 * (k % 2)) / n if full else (j + .5) / n
            h = hit(np.interp(u * s_[-1], s_, A[ok]) + off)
            if h is None:
                continue
            p, nn = h
            away = p - Vector(c)
            away = (away - down * away.dot(down)).normalized()
            nn = (nn + away * even).normalized() if nn.dot(away) > 0 else nn      # a row lies evenly, whatever small dents are under it
            tan = (down - nn * down.dot(nn)).normalized()
            g = feather(l, wide * s_[-1] / n, shape, colour(p, nn), ridge=ridge, flat=True, curve=-.04, rows=6)
            g.rot(0, 0, 9).aim(p + nn * .002, tan + nn * lift, nn)
            m.add(post(g) if post else g, bones=bones if len(bones) > 1 else None, bone=bones[0] if len(bones) == 1 else None, power=power)


def blend(front, back, lo=-.35, hi=.35):
    """Feather colours that run smoothly from the front of the body to the back."""
    hexa = lambda c: '#%02x%02x%02x' % tuple(int(round(255 * float(x))) for x in np.clip(c, 0, 1))
    fb = list(zip((0, .5, 1), triples(front), triples(back)))
    return lambda p, n: [(t, hexa(lerp(a, b, float(smoothstep(n.y, lo, hi))))) for t, a, b in fb]


def triples(q):
    """Hex colours as 0..1 triples, in the space hex is written in."""
    return [A3(*[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for c in q]


MANE = blend((TURQ, ICE, WHITE), (NIGHT, EMERALD, TURQ))
coat([(0, -.42, 2.66), (0, -.3, 2.56), (0, -.17, 2.42), (0, -.05, 2.24), (0, -.03, 2.05), (0, -.03, 1.95)],      # mane
     [(.3, 8, 180, .30, .14), (.47, 9, 180, .36, .18), (.64, 10, 180, .38, .26)], MANE,
     bones=['chest', 'neck1', 'neck2', 'neck3', 'head'], shape='tile', far=.5, wide=1.6, ridge=.03)
TORSO = [(0, -.04, 2.12), (0, -.06, 1.8), (0, .08, 1.5), (0, .24, 1.22), (0, .36, 1.12)]
coat(TORSO, [(.23, 7, 76, .3, .06), (.34, 8, 80, .32, .11), (.45, 7, 74, .32, .11), (.58, 6, 60, .3, .09)],   # breast
     blend((TURQ, ICE, WHITE), (TEAL, TURQ, ICE), -.75, .1), bones=['hips', 'spine', 'chest'], even=.8)
coat(TORSO, [(.17, 5, 62, .44, .06), (.31, 6, 68, .46, .08), (.46, 5, 62, .48, .1)],                               # mantle
     lambda p, n: grade(NIGHT, .35, EMERALD, .7, TEAL, .9, TIP), bones=['hips', 'spine', 'chest'], off=180, wide=1.45)
coat([(0, .2, 1.42), (0, .36, 1.2), (0, .6, 1.0)], [(.22, 4, 66, .4, .08), (.5, 3, 52, .4, .08)],                 # rump
     lambda p, n: grade(NIGHT, .35, EMERALD, .72, TURQ), bones=['hips', 'tail'], off=180)
tally('body')
for q, e in ((1, '.L'), (-1, '.R')):         # feathered cuffs; the upper thigh stays smooth
    f = A3(q, 1, 1)
    coat([(q * .22, .14, 1.42), (HIP1 + A3(.03, -.04, -.04)) * f, (KNEE + A3(-.01, .1, 0)) * f, (lerp(KNEE, HOCK, .6) + A3(0, .03, 0)) * f, (HOCK + A3(0, 0, .06)) * f],
         [(.44, 7, 180, .32, .08), (.6, 8, 180, .32, .1), (.75, 7, 180, .27, .12)],
         blend((TURQ, ICE, WHITE), (EMERALD, TEAL, TURQ)), bones=['leg1' + e, 'leg2' + e], power=4, far=.34)
tally('cuffs')

# ---------------------------------------------------------------- wings: three clean tiers, dark at the shoulder and pale at the tips
T1 = grade(TEAL, .4, TURQ, .74, ICE, .92, TIP)
T2 = {-1: grade(TURQ, .55, ICE, .9, TIP), 1: grade(EMERALD, .45, TEAL, .82, TURQ)}
T3 = {-1: grade(TEAL, .5, TURQ, .88, ICE), 1: grade(NIGHT, .45, EMERALD, .85, TEAL)}


def flight(p, a, l, b, y, w):
    """One long feather with its covert on each side."""
    d = ray(a)
    g = feather(l, w, 'blade', T1, ridge=.024, sweep=-.05, curve=.02, curl=.05, twist=6, shaft=SHAFT, rows=12)
    m.add(g.rot(0, 0, 7).aim(p + A3(0, y, 0), d), b, mirror=True)
    for s_ in (-1, 1):
        g = feather(l * .5, w * .98, 'tile', T2[s_], ridge=.022, flat=True, curl=-.04, rows=7)
        m.add(g.rot(0, 0, 7).aim(p + A3(0, y + s_ * .045, .015), d + A3(0, -s_ * .03, 0), (0, s_, 0)), b, mirror=True)


for i, (p, a, l) in enumerate(PRIM):
    flight(p, a, l, f'prim{i + 1}.L', -.016 * (i - 3), .37)
for i, (p, a, l) in enumerate(SECO):
    flight(p, a, l, f'sec{i * 2 // 3 + 1}.L', -.016 * (i - 3), .36)
for i in range(3):
    p = lerp(S, E, .2 + .32 * i) + A3(0, 0, -.02)
    m.add(feather(.62 + .06 * i, .36, 'tile', T1, ridge=.022, curve=.03, shaft=SHAFT).rot(0, 0, 7).aim(p + A3(0, -.012 * i, 0), ray(-110 + 2 * i)), 'ter.L', mirror=True)
ARM = spline([S, E, W, T], 10)
NC = 9
for i in range(NC):                          # third tier: one even row over the arm, back and front
    x = 3.5 + 25.5 * i / (NC - 1)
    k = min(int(x), len(ARM) - 2)
    p = lerp(ARM[k], ARM[k + 1], x - k)
    b = ['arm1.L', 'arm2.L', 'arm3.L'][min(int(x / 10), 2)]
    a = np.interp(x, [3, 10, 20, 26, 30], [-104, -103, -90, -56, -28])
    for s_ in (-1, 1):
        g = feather(.38 - .06 * i / (NC - 1), .33 - .04 * i / (NC - 1), 'tile', T3[s_], ridge=.024, flat=True, rows=7).rot(0, 0, 13)      # like roof tiles: one edge under, one over
        m.add(g.aim(p + A3(0, s_ * .07, .03), ray(a) + A3(0, s_ * .05, 0), (0, s_, 0)), b, mirror=True)
arm = tube([S, E, W, T, T + A3(.1, -.01, -.04)], [.125, .098, .078, .04, .012], sides=14, res=6, sharp=180).paint(TEAL)
arm.tint(EMERALD, lambda v, n: smoothstep(n[:, 1], -.4, .4))
m.add(arm.surface('smooth'), bones=['arm1.L', 'arm2.L', 'arm3.L'], power=6, mirror=True)
# One sleek gold bracer along the forearm, with a gem and a hooked spur at the wrist.
bp = [lerp(E, W, .02), lerp(E, W, .3), lerp(E, W, .7), lerp(E, W, 1.0)]
br = tube([p + A3(0, -.03, .035) for p in bp], [(.075, .06), (.112, .088), (.1, .08), (.078, .066)], sides=18, res=6, cap='round', sharp=180)
m.add(gold(br, GOLD1, GOLD2), 'arm2.L', mirror=True)
for t, r in ((.06, .09), (.94, .092)):
    m.add(gold(ring(r, .017, 24, 8, sharp=180), GOLD0, GOLD2).aim(lerp(E, W, t) + A3(0, -.028, .034), W - E), 'arm2.L', mirror=True)
cab(.036, 16).aim(lerp(E, W, .5) + A3(0, -.115, .05), W - E, (0, -1, .25)).add('arm2.L', mirror=True)
spur = tube([W + A3(-.03, -.01, .02), W + A3(.03, -.04, .17), W + A3(.19, -.1, .34)], [.07, .052, 0], sides=14, res=9, sharp=180)
m.add(gold(spur, GOLD1, '#fff0a8'), 'arm3.L', mirror=True)
tally('wings')

# ---------------------------------------------------------------- tail and hip plumes
TCOL = grade(NIGHT, .3, EMERALD, .55, TEAL, .78, TURQ, .94, TIP)
for i in range(5):                           # short central fan, stepped like roof tiles
    k = (i - 2) * 1.45
    path = [A3(.035 * k, .44, 1.08 - .018 * abs(k)), A3(.13 * k, .82 - .02 * abs(k), .9 - .035 * abs(k)), A3(.24 * k, 1.2 - .03 * abs(k), .72 - .03 * abs(k)),
            A3(.31 * k, 1.42 - .03 * abs(k), .68 - .02 * abs(k))]
    g = feather(arclen(path), .38, 'blade', TCOL, ridge=.024, shaft=SHAFT, rows=12)
    m.add(along(g, path, (.28 * k, .35, 1)), bones=['tail', 'tm1', 'tm2'], power=5)
for j, (off, wd, el, eye) in enumerate(((0, .31, 0, .075), (.55, .27, .12, .062))):    # the fork: two long eyed feathers a side
    q = 1 - off * .42
    path = [TAIL[0] + A3(-.02, 0, .03 * j), TAIL[1] * [q, .97, 1] + A3(0, 0, .02 + el * .4), TAIL[2] * [q, .95, 1] + A3(0, 0, el * .6),
            TAIL[3] * [q, .92, 1] + A3(0, 0, el * .5), TAIL[3] * [q, 1, 1] + A3(.2 * q, .34 - .2 * off, .26)]
    g = feather(arclen(path), wd, 'plume', grade(NIGHT, .3, EMERALD, .5, TEAL, .68, TURQ, .95, TIP), ridge=.022, shaft=SHAFT, rows=22, eye=(.79, eye))
    m.add(along(g, path, (-.55, .25, 1)), bones=['tl1.L', 'tl2.L', 'tl3.L'], power=6, mirror=True)
path = PLUME + [A3(1.6, 1.56, 1.2)]
g = feather(arclen(path), .28, 'plume', grade(EMERALD, .3, TEAL, .6, TURQ, .95, TIP), ridge=.022, shaft=SHAFT, rows=20, eye=(.79, .064))
m.add(along(g, path, (-.6, -.3, .8)), bones=['pl1.L', 'pl2.L', 'pl3.L'], power=6, mirror=True)
for i, (a, e, l) in enumerate([(10, 0, .84), (32, -22, .73), (54, -46, .58)]):      # small hip wing
    d = A3(cos(a) * .75, sin(a) + .3, sin(e))
    g = feather(l, .3, 'blade', T1, ridge=.022, curve=-.03, curl=-.05, shaft=SHAFT)
    m.add(g.aim(PLUME[0] + A3(.02, .02, -.02 - .035 * i), d, (.6, -.6, .5)), 'pl1.L', mirror=True)
tally('tail, plumes')

# ---------------------------------------------------------------- legs: round smooth forms, clean scutes, polished talons
gdir = HOCK - ANK
shin = tube([HOCK + A3(0, 0, .08), HOCK, lerp(HOCK, ANK, .5), ANK], [.078, .1, .074, .096], sides=16, res=5, sharp=180)
m.add(shin.grad(SCALE0, SCALE1, lo=.05, hi=.7).use('bone').surface('smooth'), bones=['leg2.L', 'leg3.L', 'foot.L'], power=6, mirror=True)
m.add(ball((.122, .122, .088), 20, 12).move(*(ANK + A3(0, -.01, -.025))).grad(SCALE0, SCALE1, lo=.02, hi=.14).use('bone').surface('smooth'), 'foot.L', mirror=True)
SCUTE = [(-.42, -.5), (.42, -.5), (.55, .0), (.36, .46), (0, .62), (-.36, .46), (-.55, .0)]
scute = lambda w, l, b=.02: plate([(x * w, z * l) for x, z in SCUTE], thick=.016, bulge=b, rings=1, res=2, sharp=60).grad(SCALE1, SCALE2).use('bone').surface('smooth')
for i in range(5):                           # one row of scutes down the back of the shank
    q = lerp(HOCK, ANK, .06 + .18 * i)
    m.add(scute(.165 - .008 * i, .18, .04).aim(q + A3(0, .07, .03), gdir + A3(0, .07, 0), (0, 1, .4)), 'leg3.L', mirror=True)
for a, l, b in TOES:
    d, up = A3(sin(a), -cos(a), 0), A3(0, 0, 1)
    root = ANK + d * .05 + A3(0, 0, -.045)
    p = [root, root + d * l * .3 + up * .03, root + d * l * .65 + up * .022, root + d * l + up * .012]
    m.add(tube(p, [.07, .074, .066, .056], sides=12, res=4, sharp=180).grad(SCALE0, SCALE1, lo=0, hi=.15).use('bone').surface('smooth'), b, mirror=True)
    n = 4 if l > .2 else 3
    for i in range(n):                       # overlapping saddles along the top
        t = .12 + .86 * i / n
        q = lerp(p[0], p[-1], t) + up * (.078 - .02 * t)
        m.add(scute(.13 - .025 * t, l * 1.5 / n, .028).aim(q, d + up * .16, up), b, mirror=True)
    for t in (.3, .8):
        m.add(ball((.054, .06, .028), 10, 5).move(*(root + d * l * t - up * .034)).paint('#c9702a').use('skin').surface('smooth'), b, mirror=True)
    e = p[-1]
    tp = [e - d * .03 + up * .015, e + d * .11 + up * .085, e + d * .27 + up * .045, e + d * .34 - up * .075]
    m.add(gold(tube(tp, [.058, .066, .042, 0], sides=12, res=5, sharp=180), '#c97f10', '#ffd24e'), b, mirror=True)
    m.add(gold(ring(.058, .017, 16, 6, sharp=180), GOLD0, GOLD1).aim(e + up * .022, d + up * .45), b, mirror=True)
# Greave: one polished shin plate with two swept fins a side and a gem.
gface, gpos = A3(0, -1, -.35), lerp(ANK, HOCK, .5) + A3(0, -.065, -.02)
gr = gplate([(-.06, -.21), (.06, -.21), (.11, -.06), (.115, .08), (.08, .22), (0, .38), (-.08, .22), (-.115, .08), (-.11, -.06)], .028, .06, .76)
gr.extend(cab(.036, 16).move(0, -.098, .04))
gr.extend([gplume(l, .1, curve=-.2).rot(0, q * a, 0).move(q * .075, .012, z) for q in (1, -1) for l, a, z in ((.38, 20, .06), (.28, 40, -.04))])
for g in gr:
    g.bend_z(.14)
gr.aim(gpos, gdir, gface).add('leg3.L', mirror=True)
for t, r in ((.09, .108), (.93, .112)):
    m.add(gold(ring(r, .021, 22, 6, sharp=180), GOLD0, GOLD2).aim(lerp(ANK, HOCK, t) + A3(0, .004, 0), gdir), 'leg3.L', mirror=True)
tally('legs')

# ---------------------------------------------------------------- head, in head units, then scaled
H = lambda g: g.scale(HS).move(*HEAD)
hbox = [ball((.135, .19, .12)).move(0, -.08, .14), ball((.095, .14, .08)).move(0, -.21, .115), ball((.125, .17, .12)).move(0, .05, .1)]
for q in (1, -1):
    hbox += [ball((.045, .1, .035)).rot(12, 0, 0).move(q * .078, -.17, .205), ball((.055, .11, .05)).move(q * .07, -.13, .06)]
skull = fuse(hbox, voxel=.017, smooth=8, tris=99999)
de = np.minimum(np.linalg.norm(skull.v - EYE * [1, 1, 1] - A3(.03, -.01, 0), axis=1), np.linalg.norm(skull.v - EYE * [-1, 1, 1] - A3(-.03, -.01, 0), axis=1))
skull.v -= skull.normals() * (.022 * smoothstep(.062 - de, 0, .03))[:, None]
skull.paint(WHITE).tint(ICE, lambda v, n: smoothstep(v[:, 1], -.12, .1))
skull.tint(EMERALD, lambda v, n: smoothstep(v[:, 2] - .17 - .25 * np.clip(-.1 - v[:, 1], 0, 1), 0, .025))
skull.tint(TEAL, lambda v, n: smoothstep(v[:, 1], .0, .14) * smoothstep(v[:, 2], .02, .12))
skull.tint('#2a1206', smoothstep(.062 - de, 0, .012))
stree = tree_of(skull)
m.add(H(skull.surface('smooth')), 'head')
for q in (1, -1):                            # falcon mark: one dark leaf sweeping back from the eye
    P = [surf((0, y, .13), (q * .13, 0, z - .13), .4, stree) for y, z in ((-.17, .152), (-.09, .146), (-.01, .128), (.06, .098))]
    if all(P):
        path = [h[0] + h[1] * .003 for h in P]
        m.add(H(along(feather(arclen(path), .068, 'long', grade('#2a1206', .5, NIGHT), ridge=.006, thick=.008, flat=True, rows=9), path, P[1][1])), 'head')
coat([(0, -.24, .125), (0, -.1, .125), (0, .06, .115), (0, .16, .1)], [(.56, 8, 158, .19, .1), (.8, 8, 165, .23, .14)],       # ruff behind the cheeks
     lambda p, n: grade(EMERALD, .4, TEAL, .8, TURQ) if p.z > .19 else grade(TURQ, .35, ICE, .75, TIP),
     bones=['head'], tree=stree, post=H, ridge=.014, far=.4, wide=1.45)
for el, n, l in ((52, 3, .22), (8, 5, .24)):          # nape, seen from above and behind
    for az in np.linspace(-1, 1, n) * (20 + 9 * n):
        h = surf((0, .06, .11), (sin(az) * cos(el), cos(az) * cos(el), sin(el)), .4, stree)
        if h is not None:
            tan = Vector((0, .5, -1)) - h[1] * h[1].dot(Vector((0, .5, -1)))
            m.add(H(feather(l, .165, 'tile', grade(NIGHT, .35, EMERALD, .75, TURQ), ridge=.016, flat=True).aim(h[0] - h[1] * .004, tan.normalized() + h[1] * .22, h[1])), 'head')
# Beak: a smooth hook with a keel on top and a clean lip.
BSEC = spline([(-1, -.52), (-.99, -.2), (-.87, .22), (-.6, .64), (-.26, .93), (0, 1.06), (.26, .93), (.6, .64), (.87, .22), (.99, -.2), (1, -.52)], 2)
BSEC = [tuple(q) for q in BSEC] + [(.55, -.42), (-.55, -.42)]
BK = [(0, -.21, .125), (0, -.3, .132), (0, -.38, .122), (0, -.45, .082), (0, -.488, .012), (0, -.476, -.068)]
beak = tube(BK, [(.08, .076), (.068, .07), (.055, .06), (.039, .046), (.021, .028), (0, 0)], section=BSEC, res=8, sharp=60)
beak.grad('#ffd23c', '#d9701a', 'z', lo=.09, hi=-.03).tint('#5a2412', lambda v, n: smoothstep(-v[:, 2], .0, .07))
btree = tree_of(beak)
m.add(H(beak.use('bone').surface('smooth')), 'head')


def on_beak(pts, w, c, tree=btree, lift=.0025, bone='head', mat='bone', q=1):
    """Line on the side of the beak through [(y, z)...], seen from the side."""
    P, N = [], []
    for y, z in spline(pts, 6):
        h = tree.ray_cast(Vector((q * .5, y, z)), Vector((-q, 0, 0)))
        if h[0] is not None:
            P.append(h[0])
            N.append(h[1] if h[1].x * q > 0 else -h[1])
    if len(P) > 1:
        m.add(H(strip(P, N, w, lift, taper=True).paint(c).use(mat).surface('smooth')), bone)


for q in (1, -1):
    on_beak([(-.24, .096), (-.32, .098), (-.39, .08), (-.44, .04), (-.465, -.01)], .012, '#b5560f', q=q)      # lip
    on_beak([(-.292, .158), (-.312, .15), (-.334, .152)], .022, '#2a0d04', q=q)                               # nostril
cere = tube([(0, -.195, .127), (0, -.25, .137), (0, -.275, .136)], [(.098, .092), (.092, .088), (.081, .079)], section=BSEC, res=5, sharp=60)
m.add(H(gold(cere, MASK0, MASK1)), 'head')
for q in (1, -1):                            # corner of the mouth
    m.add(H(tube([(q * .078, -.235, .098), (q * .092, -.17, .062), (q * .088, -.12, .038), (q * .078, -.17, .02), (q * .066, -.23, .024)], [.004, .013, .015, .013, .004], sides=10, res=6, sharp=180)
            .paint('#e8743a').surface('smooth')), 'head')
m.add(H(ball((.062, .12, .02), 16, 8).move(0, -.24, .085).paint('#8a1a2c').surface('smooth')), 'head')         # palate
LSEC = [tuple(q) for q in spline([(-1, .55), (-.92, .1), (-.6, -.55), (0, -1), (.6, -.55), (.92, .1), (1, .55)], 3)] + [(.8, .5), (-.8, .5)]
low = tube([(0, -.11, .02), (0, -.2, .016), (0, -.3, .022), (0, -.4, .04)], [(.07, .032), (.064, .036), (.044, .034), (.008, .008)], res=8, sharp=60, section=LSEC)
m.add(H(low.grad('#ffd23c', '#c9691a', 'y', lo=-.4, hi=-.13).use('bone').surface('smooth')), 'jaw')
m.add(H(ball((.054, .13, .016), 16, 8).move(0, -.22, .034).paint('#9c2032').surface('smooth')), 'jaw')
ton = tube([(0, -.13, .045), (0, -.22, .056), (0, -.31, .058), (0, -.355, .064)], [(.03, .014), (.034, .014), (.022, .01), (0, 0)], sides=12, res=6, sharp=180)
m.add(H(ton.paint('#ff6f7d').surface('smooth')), 'tongue')
# Eyes: iris rings, slit pupil and spark, in the socket, with two lids.
for q, e in ((1, '.L'), (-1, '.R')):
    C, n = EYE * [q, 1, 1], A3(q * .76, -.64, .04)
    n = n / np.linalg.norm(n)
    a = np.array([0, 8, 16, 24, 33, 42, 47, 56, 72, 95, 130, 180])
    eb = lathe([(.046 * sin(x) if 0 < x < 180 else 0, .046 * cos(x)) for x in a], 26, sharp=180)
    lat = np.degrees(np.arccos(np.clip(eb.v[:, 2] / .046, -1, 1)))
    for lo_, c in ((0, '#ffffe0'), (15, '#f6ff6a'), (30, LIME), (44, '#1c7a34'), (54, '#052017')):
        eb.tint(c, (lat > lo_) * 1.)
    eb.aim(C, n)
    m.add(H(eb.use('glow:' + LIME).surface('smooth')), 'head')
    m.add(H(ball((.0075, .006, .027), 12, 8).aim(C + n * .0455, (0, 0, 1), n).paint('#03140c').use('glow:#000000')), 'head')
    m.add(H(ball(.0065, 8, 6).move(*(C + n * .046 + A3(0, -.012, .014))).paint('#ffffff').use('glow:#ffffff')), 'head')
    for up_, th, r, c, bn in ((A3(q * .1, -.42, 1), .5, .051, '#8a4f0c', 'lid' + e), (A3(q * .1, .3, -1), .6, .0505, '#ffe9b0', 'head')):
        sh = ball(r, 26, 20)
        u = up_ / np.linalg.norm(up_)
        fc = np.array([sh.v[list(f)].mean(0) for f in sh.f])
        sh.f = [f for f, k in zip(sh.f, fc @ u / r > th) if k]
        rim = smoothstep(th + .2 - sh.v @ u / r, 0, .12)
        m.add(H(sh.paint(c).tint(GOLD2 if bn != 'head' else '#7a4424', rim).surface('smooth').move(*C)), bn)


def mask(lo_, hi_, d0, d1, n=15, k=5):
    """One smooth leaf of the storm mask, laid on the skull between two edges given as (y, z) from the beak backwards."""
    A, B = spline([(0, *q) for q in lo_], 8), spline([(0, *q) for q in hi_], 8)
    pk = lambda P, t: P[int(round(t * (len(P) - 1)))]
    rows = []
    for i in range(n):
        t = i / (n - 1)
        row = []
        for j in range(k):
            u = j / (k - 1)
            c, d = lerp(pk(A, t), pk(B, t), u), lerp(d0, d1, smoothstep(t, 0, .5))
            h = surf(c, d, .4, stree) or stree.find_nearest(Vector(c + d * .13))[:2]
            row.append((A3(*h[0]), A3(*h[1])))
        rows.append(row)
    v = [[r[0][0] - r[0][1] * .004] + [p_ + n_ * (.016 + .015 * math.sin(math.pi * j / (k - 1))) for j, (p_, n_) in enumerate(r)] + [r[-1][0] - r[-1][1] * .004] for r in rows]
    w = k + 2
    f = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n - 1) for j in range(w - 1)]
    g = Geo(np.array(v).reshape(-1, 3), f, sharp=180)
    if (g.normals()[(n // 2) * w + w // 2] @ rows[n // 2][k // 2][1]) < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(H(gold(g, MASK0, MASK2)), 'head', mirror=True)
    for e in (1, w - 2):                     # a rolled rim along both edges
        m.add(H(gold(tube([v[i][e] for i in range(0, n, 2)], .0075, sides=6, res=2, sharp=180), MASK1, MASK2)), 'head', mirror=True)


mask([(-.225, .058), (-.17, .020), (-.09, .000), (.0, .03), (.11, .135)], [(-.235, .108), (-.205, .098), (-.145, .110), (-.08, .140), (.11, .165)], (.8, -.75, -.1), (1, -.05, 0))
mask([(-.25, .168), (-.205, .205), (-.15, .198), (-.08, .170), (.11, .185)], [(-.25, .205), (-.19, .245), (-.12, .262), (-.02, .262), (.12, .205)], (.7, -.75, .5), (1, -.05, .75))
# Brow mask: two smooth gold crescents a side that sweep into horns, a forehead plate and one gem.
DIA = [(1, 0), (.86, .42), (.6, .72), (.3, .92), (0, 1), (-.4, .86), (-.68, .62), (-1, 0), (-.6, -.55), (0, -.8), (.6, -.55)]
BR = [(.012, -.32, .18), (.08, -.285, .208), (.148, -.18, .256), (.19, -.0, .33), (.262, .22, .45)]
brow = tube(BR, [(.03, .034), (.046, .038), (.047, .043), (.034, .042), (0, 0)], section=DIA, res=7, sharp=60)
m.add(H(gold(brow, MASK1, MASK2, 'y')), 'head', mirror=True)
brow2 = tube([A3(*p) + A3(-.012, .02, .032) for p in BR[:-1]] + [A3(.2, .13, .42)], [(.018, .02), (.03, .026), (.032, .03), (.022, .026), (0, 0)], section=DIA, res=6, sharp=60)
m.add(H(gold(brow2, MASK0, MASK1, 'y')), 'head', mirror=True)
P, N, bt = [], [], tree_of(brow)
for p in spline(BR, 8)[5:30]:                # one bright inlay along the ridge
    p = A3(*p) * HS + HEAD
    h = bt.ray_cast(Vector(p + A3(.4, -.3, .1)), Vector((-.4, .3, -.1)).normalized())
    if h[0] is not None:
        P.append(h[0]), N.append(h[1] if h[1].x > 0 or h[1].y < 0 else -h[1])
if len(P) > 4:
    m.add(strip(P, N, .017, .004, taper=True).paint('#fffbe0').use('metal').surface('smooth'), 'head', mirror=True)
fore = gplate([(0, -.16), (.045, -.07), (.082, .07), (.05, .15), (0, .23), (-.05, .15), (-.082, .07), (-.045, -.07)], .02, .034, .72, rings=3, lo=MASK0, hi=MASK2, mid=MASK1)
fore.extend(cab(.03, 18).move(0, -.066, .02))
H(fore.aim((0, -.21, .238), (0, .82, .42), (0, -.42, .85))).add('head')
for l, w, d, z in ((.24, .080, (.20, 1, -.34), .022),):       # cheek guard: a fin below the mask and a gem
    m.add(H(gplume(l, w, MASK0, MASK2, MASK1, ridge=.02, thick=.016, shaft=None).aim((.1, -.24, z), d, (1, -.25, -.1))), 'head', mirror=True)
H(cab(.019, 14).aim((.142, -.190, .055), (0, 0, 1), (1, -.35, -.1))).add('head', mirror=True)


CRESTS = [((.05, .0, .22), .86, .29, (.16, .95, .30), (.7, -.38, .6), ['crest1', 'crest2']), ((.055, .02, .2), .64, .24, (.32, .92, .20), (.66, -.4, .64), ['crestS.L']),
          ((.08, .04, .16), .54, .21, (.50, .88, .02), (.6, -.5, .6), ['crestS.L']), ((.092, .05, .12), .42, .18, (.62, .8, -.18), (.5, -.5, .7), ['crestS.L'])]
for p, l, w, d, fc, bn in CRESTS:            # smooth swept blades, each with a glowing heart
    kw = dict(bones=bn, power=4) if len(bn) > 1 else dict(bone=bn[0])
    g = feather(l, w * .72, 'long', grade(INDIGO0, .38, '#2450b8', .80, TIP), ridge=.022, thick=.018, sweep=.26, rows=12)
    h = feather(l * .34, w * .16, 'long', [(0, LIME), (1, '#eaffd0')], ridge=.024, thick=.034, rows=9).use('glow:' + LIME).move(0, 0, l * .41)
    h.v[:, 0] += .26 * h.v[:, 2] ** 2 / l
    for q in (g, h):
        m.add(H(q.aim(p, d, fc)), mirror=True, **kw)
for a in (-52, 0, 52):                       # three feathers over the root of the crest
    m.add(H(feather(.25, .15, 'tile', grade(NIGHT, .35, EMERALD, .75, TURQ), ridge=.016, flat=True, curl=-.08)
            .aim((.075 * sin(a), -.03, .2 + .04 * cos(a)), (sin(a) * .5, 1, .35 * cos(a)), (sin(a), -.3, cos(a)))), 'head')
tally('head')

# ---------------------------------------------------------------- collar, pauldrons, belt, ribbons
CY0, NL = -.05, 10
for i in range(NL):                          # one row of gold feathers under the torc, each resting on the body
    a = -180 + 360 * (i + .5) / NL
    if 80 < abs(a) < 140:                    # the shoulders are here
        continue
    r, z = .43, 2.02 + .025 * (1 - cos(a))
    h = surf((0, CY0, z - .05), (sin(a), -cos(a), 0), .62)
    if h is not None and abs(h[0].x) < .45:
        r = max(r, math.hypot(h[0].x, h[0].y - CY0) + .05)
    nn = A3(sin(a), -cos(a), .5)
    m.add(gplume(.29, .33, flat=True).rot(0, 0, 9).aim(A3(sin(a) * r, CY0 - cos(a) * r, z) + nn * .005, A3(sin(a) * .6, -cos(a) * .6, -1), nn), 'chest')
m.add(torc(.39, .39, CY0, 2.1, .04, -.03), 'chest')
CP, CU, CF = A3(0, -.55, 1.94), A3(0, .22, 1), A3(0, -1, .22)
cen = Set([gold(lathe([(0, -.03), (.19, -.03), (.205, .0), (.19, .03), (.15, .045), (0, .05)], 36, res=2, sharp=60), GOLD0, GOLD2, 'y').rot(90, 0, 0)])
cen.extend(cab(.105, 30).move(0, -.045, 0))
sw = [(.062 * (1 - t) * cos(560 * t), .062 * (1 - t) * sin(560 * t)) for t in np.linspace(0, .86, 12)]
sw = tube([(x, -.045 - .064 + .02 * math.hypot(x, z) / .06, z) for x, z in sw], np.interp(np.linspace(0, 1, 12), [0, .5, 1], [.004, .011, .009]), sides=8, res=3, up=(0, 1, 0), sharp=180)
cen.append(sw.paint('#f4ffe0').use('glow:' + LIME))
cen.extend([gplume(l, .125, GOLD1).rot(0, q * a, 0).move(q * .1, -.005, z) for q in (1, -1) for l, a, z in ((.42, 58, .07), (.38, 80, .02), (.3, 102, -.03))])
cen.aim(CP, CU, CF).add('chest')

PP, PU, PF = A3(.52, -.1, 2.08), A3(-.5, .1, .85), A3(.42, -.75, .5)
for l, w, a, y in ((.42, .2, 140, .03), (.5, .22, 162, .02), (.52, .22, 184, .01), (.47, .21, 206, .0), (.38, .19, 228, -.01)):       # fan of five
    m.add(gplume(l, w, curve=-.12).rot(0, a, 0).move(0, y, 0).aim(PP, PU, PF), 'pad.L', mirror=True)
cap = Set([gold(ball((.205, .13, .235), 28, 16).move(0, .01, 0), GOLD1, GOLD2), gold(ring(1, .1, 32, 8, sharp=180).scale(.205, .235, .2).rot(90, 0, 0), GOLD0, GOLD1)])
cap.extend(cab(.052, 18).move(0, -.118, -.02))
cap.aim(PP, PU, PF).add('pad.L', mirror=True)
b0 = PP + A3(-.02, .04, .1)
m.add(gold(tube([b0, b0 + A3(.05, -.01, .23), b0 + A3(.21, .04, .46)], [.075, .056, 0], sides=16, res=8, sharp=180), GOLD1, '#fff4c0'), 'pad.L', mirror=True)
m.add(gold(ring(.078, .017, 24, 8, sharp=180), GOLD0, GOLD1).aim(b0 + A3(.012, 0, .07), (.12, 0, 1)), 'pad.L', mirror=True)

for a, sc in ((18, .9), (54, 1), (94, .92), (136, .85)):        # belt of eight gold feathers, each resting on the body
    h = surf((0, .1, 1.32), (sin(a), -cos(a), 0), .6)
    r = max(.35, math.hypot(h[0].x, h[0].y - .1) + .03) if h is not None and a < 60 else .37
    m.add(gplume(.35 * sc, .31, flat=True).rot(0, 0, 8).aim(A3(sin(a) * r, .1 - cos(a) * r, 1.37), (.36 * sin(a), -.36 * cos(a), -1), (sin(a), -cos(a), .2)), 'hips', mirror=True)
m.add(torc(.37, .37, .1, 1.39, .032, -.05), 'hips')
cab(.055, 20).aim((0, -.315, 1.37), (0, 0, 1), (0, -1, .1)).add('hips')
# Two clean war ribbons from the back of the collar, with a gold hem and a swallowtail end.
RW, n = .22, 25
sp = spline(BAN + [A3(.5, 1.14, .92)], 12)
rows, cols = [], []
US = (-1, -.6, 0, .6, 1)
for i, t in enumerate(np.linspace(0, 1, n)):
    c = sp[int(round(t * (len(sp) - 1)))]
    w = RW / 2 * (.8 + .35 * t)
    cc = mix(INDIGO1, INDIGO0, .15 + .5 * t)
    rows.append([c + A3(x * w, .016 * (1 - x * x), x * w * .15) for x in US])
    cols.append([(*(cc * (1.18 - .18 * abs(x))), 1) for x in US])
drop = A3(.03, .07, -.2)
for k in (.5, 1):
    rows.append([q + drop * abs(x) * k for q, x in zip(rows[n - 1], US)])
    cols.append(cols[-1])
rows, cols = np.array(rows), np.array(cols)
nr = len(rows)
rb = Geo(rows.reshape(-1, 3), [(i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j, i * 5 + 5 + j) for i in range(nr - 1) for j in range(4)], cols.reshape(-1, 4), 'cloth', 60)
hem = np.vstack([rows[:-1:2, 0], rows[-1], rows[:-1:2, -1][::-1]])          # one rolled gold hem: down, round the swallowtail and up
RIB = dict(bones=['ban1.L', 'ban2.L', 'ban3.L'], power=6, mirror=True)
m.add(rb.solidify(.014).surface('smooth'), **RIB)
m.add(gold(tube(hem, .0135, sides=8, res=2, up=(0, 1, 0), sharp=180), GOLD1, GOLD2), **RIB)
cab(.042, 18).rot(0, 0, 180).move(*(BAN[0] + A3(0, .05, .02))).add('chest', mirror=True)
tally('armour')

# ---------------------------------------------------------------- effects, all see-through and on fx_ bones
FXC = {'t': '#3cebdc', 'g': '#3ff0a0', 'l': LIME, 'w': '#ffffff', 'p': '#d8ffb0'}


def sheet(rows, cols):
    """See-through surface. rows: array [along][across] of points, cols: matching rgba."""
    q, c = np.asarray(rows, float), np.asarray(cols, float)
    n, k = q.shape[:2]
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    return Geo(q.reshape(-1, 3), f, c.reshape(-1, 4), mat='fx')


def fade(P, w, side, c='w', a=.9, tail=1.):
    """Tapered streak along points P, bright in the middle of its width, fading out at the end by `tail`."""
    n, P = len(P), np.asarray(P, float)
    rows, cols = [], []
    for i in range(n):
        t = i / (n - 1)
        k = w * math.sin(math.pi * min(1, .12 + .88 * t)) ** .8
        al = a * (1 - tail * t)
        rows.append([P[i] - np.asarray(side) * k, P[i], P[i] + np.asarray(side) * k])
        cols.append([(*rgb(FXC[c]), 0), (*rgb(FXC[c]), al), (*rgb(FXC[c]), 0)])
    return sheet(rows, cols)


def gale(R, w, span=150, seg=20, streaks=0, seed=0):
    """Crescent wind blade in the XY plane, its cutting edge towards -Y: halo, white edge, lime body, green veil, inner echo."""
    rows, cols, out = [], [], Set()
    prof = ((-1, 't', 0), (-.62, 'g', .35), (-.3, 'l', .75), (-.12, 'p', .95), (-.03, 'w', 1), (.05, 'w', .9), (.16, 'l', 0))
    for i in range(seg + 1):
        t = i / seg
        a, k = math.radians(-90 - span / 2 + span * t), math.sin(math.pi * t)
        d = A3(math.cos(a), math.sin(a), 0)
        rows.append([d * (R + w * o * k ** .7) for o, _, _ in prof])
        cols.append([(*rgb(FXC[c]), al * min(1, 2.4 * k)) for _, c, al in prof])
    out.append(sheet(rows, cols))
    for r, ww, sp in ((.8, .16, .8), (.66, .1, .62)):
        P = [A3(math.cos(a), math.sin(a), 0) * R * r for a in np.radians(np.linspace(-90 - span * sp / 2, -90 + span * sp / 2, 13))]
        out.append(fade(P, w * ww, (0, 1, 0), 'p' if r > .7 else 't', .7, 0))
    rs = np.random.RandomState(seed)
    for i in range(streaks):                 # wind torn off the back edge
        a = math.radians(-90 + rs.uniform(-.42, .42) * span)
        p = A3(math.cos(a), math.sin(a), 0) * (R - w * rs.uniform(.1, .7))
        l = rs.uniform(.5, 1.1)
        P = [p + A3(p[0] * .25 * t, l * t, .05 * math.sin(5 * t + i)) for t in np.linspace(0, 1, 5)]
        out.append(fade(P, .022, (1, 0, 0), 'wlt'[i % 3], .8))
    return out


def zigzag(a, b, n, amp, seed):
    rs = np.random.RandomState(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1))
    u /= np.linalg.norm(u) + 1e-9
    v = np.cross(u, d)
    out = [a]
    for i in range(1, n):
        s_ = 1 if i % 2 else -1
        out.append(lerp(a, b, i / n) + u * amp * s_ * rs.uniform(.4, 1.1) + v * amp * -s_ * rs.uniform(.3, 1))
    return out + [b]


def spark(p, r=.05, halo=True):
    """A lightning stroke: white core, lime sheath, faint halo. Sharp at both ends."""
    p = np.asarray(p, float)
    w = np.interp(np.linspace(0, 1, len(p)), [0, .22, 1], [.12, 1, .3])
    w[-1] = 0
    return Set(tube(p, w * r * k, sides=sd, res=1, cap='none').paint(c, alpha=al).use('fx')
               for k, sd, c, al in ((2.4, 4, '#3ff0a0', .16), (1.2, 4, LIME, .55), (.55, 3, '#ffffff', 1))[0 if halo else 1:])


def disc(r, c, a, n=10):
    """Soft round glow facing -Y."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = [(0, 0, 0)] + [(r * math.cos(x), 0, r * math.sin(x)) for x in t]
    return Geo(v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [(*rgb(c), a)] + [(*rgb(c), 0)] * n, mat='fx')


for i, (R, w, roll) in enumerate(((1.35, .50, 38), (1.5, .52, -34))):
    gale(R, w, streaks=5, seed=i).rot(8, 0, 0).rot(0, roll, 0).move(0, -2.3, 1.5).add(f'fx_cut{i + 1}')
for n, (a, b, sd) in BOLTS.items():
    z = zigzag(a, b, 7, .17, sd)
    spark(z, .042).add(n, mirror=True)
    for j, (dx, dy, dz) in ((2, (.35, -.5, .12)), (4, (-.28, -.45, -.25)), (5, (.4, -.3, -.1))):
        br_ = zigzag(z[j], z[j] + A3(dx, dy, dz), 4, .07, sd + j)
        spark(br_, .026, False).add(n, mirror=True)
for i in range(4):                           # talon cuts, slanting down
    c = gale(1.0, .18, 115, 9)
    c.rot(0, 0, 90).rot(0, 90, 0).move(0, .6, 0).rot(0, 16, 0).move(.26 * (i - 1.5), -3.7, 1.45 + .07 * (i % 2))
    c.add('fx_claw')


def ribbon(r0, h, a0, a1, rise=0., flare=.12, seg=16, cols=(('t', 0), ('g', .38), ('l', .72), ('w', .95), ('l', 0))):
    """Swirl of wind around Z that thins out at both ends."""
    rows, cc = [], []
    for i in range(seg + 1):
        t = i / seg
        a, k = math.radians(a0 + (a1 - a0) * t), math.sin(math.pi * min(1, .06 + t * .94)) ** .6
        rows.append([A3(math.cos(a) * (r0 + flare * u_ * h), math.sin(a) * (r0 + flare * u_ * h), rise * t + h * k * (u_ - .5)) for u_ in ((0, .35, .7, .88, 1) if len(cols) == 5 else (0, .5, 1))])
        cc.append([(*rgb(FXC[c]), al * min(1, 1.7 * k) * (.25 + .75 * t)) for c, al in cols])
    return sheet(rows, cc)


CYR = [1.42, 1.50, 1.58, 1.66, 1.76]
TILT = [(5, 4), (-7, 5), (6, -7), (-5, -7), (8, 5)]
rs = np.random.RandomState(4)
for i in range(CY):
    sg = 1 if i % 2 else -1                  # neighbours turn against each other
    for k, (h, r, sp, w3) in enumerate(((.24, 0, 210, 'g'), (.10, .13, 160, 'l'), (.05, -.08, 200, 'w'))):
        a0 = 97 * k + 50 * i
        m.add(ribbon(CYR[i] + r, h, a0, a0 + sg * sp, rise=.1, flare=.35, seg=22 if k == 0 else 20, cols=(('t', 0), (w3, .16), ('l', .32), ('w', .65), ('l', 0)) if k == 0 else (('t', 0), (w3, .7), ('t', 0)))
              .move(0, 0, .07 * (k - 1.5)).rot(*TILT[i], 0).move(0, -.1, .20 + .46 * i), f'fx_cy{i + 1}')
NB = 9
for i in range(NB):                          # the row: feather blades of light that stand round him, a bright rim and a clear heart
    a = -108 + 216 * i / (NB - 1)
    h_, w_ = 1.95 + .32 * math.sin(math.pi * i / (NB - 1)), .30
    n_, sd, up_ = A3(sin(a), -cos(a), 0), A3(cos(a), sin(a), 0), A3(sin(a) * .13, -cos(a) * .13, 1)
    rows, cc = [], []
    for t in np.linspace(0, 1, 13):
        k = np.interp(t, (0, .06, .3, .6, .84, .95, 1), (.10, .45, .82, 1, .74, .38, 0))
        q = n_ * 1.22 + up_ * h_ * t + A3(0, -.1, .02) + n_ * .10 * t * t
        rows.append([q + sd * w_ * k * x + n_ * .05 * (1 - x * x) for x in (-1, -.90, -.74, -.07, 0, .07, .74, .90, 1)])
        cc.append([(*rgb(FXC[c]), al * (.55 + .45 * t)) for c, al in (('t', .5), ('p', .95), ('l', .40), ('g', .20), ('p', .75), ('g', .20), ('l', .40), ('p', .95), ('t', .5))])
    m.add(sheet(rows, cc), f'fx_row{i % 3 + 1}')
for i in range(3):                           # arcs of lightning in the wall
    for k in range(3):
        a, z = 120 * k + 40 * i, .6 + .7 * i
        P = [A3(math.cos(math.radians(a + 13 * j)) * (1.45 + .1 * i + .07 * (-1) ** j), math.sin(math.radians(a + 13 * j)) * (1.45 + .1 * i + .07 * (-1) ** j) - .1, z + .11 * (-1) ** j + .03 * j) for j in range(6)]
        spark(P, .022, False).add(f'fx_zap{i + 1}')
for k in range(4):
    m.add(ribbon(.7 + .15 * k, .09, 90 * k, 90 * k + 150, flare=2.5, seg=18).move(0, 0, .05), 'fx_gust')
for k, i in enumerate(RUN):                  # a small bolt that runs along the edge of a feather, from root to tip
    p, a, l = PRIM[i]
    d, e = ray(a), ray(a + 90)
    P = [p + d * (.12 + .115 * j) + e * (.150 + .038 * (-1) ** j) + A3(0, -.045 - .016 * (i - 3), 0) for j in range(5)]
    spark(P, .036, True).add(f'fx_run{k + 1}.L', mirror=True)
    spark([P[2], P[2] + d * .10 + e * .10, P[2] + d * .20 + e * .10], .026, False).add(f'fx_run{k + 1}.L', mirror=True)
for k in range(16):                          # impact flash on the feather shield
    a, l = 360 * k / 16 + rs.uniform(-7, 7), rs.uniform(.45, 1.25)
    d = A3(cos(a), 0, sin(a))
    P = [A3(0, -1.2 - .25 * t * l, 1.25) + d * (.12 + l * t) for t in np.linspace(0, 1, 4)]
    m.add(fade(P, rs.uniform(.03, .075), (-sin(a), 0, cos(a)), 'wlpw'[k % 4], 1, .7), 'fx_burst')
m.add(disc(.55, '#ffffff', .6, 14).move(0, -1.24, 1.25), 'fx_burst')
m.add(disc(1.0, LIME, .25, 14).move(0, -1.2, 1.25), 'fx_burst')
gale(.62, .16, 359, 24).rot(90, 0, 0).move(0, -1.45, 1.25).add('fx_burst')
gale(.92, .08, 359, 24).rot(90, 0, 0).move(0, -1.15, 1.25).add('fx_burst')
for k in range(12):                          # speed lines of the dive
    a, r = 360 * k / 12 + rs.uniform(-10, 10), rs.uniform(.6, 1.5)
    p = A3(r * cos(a), -1.2 + rs.uniform(-.4, .4), 1.4 + r * .75 * sin(a))
    m.add(fade([p + A3(0, q, .12 * q) for q in np.linspace(0, rs.uniform(1.1, 1.9), 5)], .024, (-sin(a), 0, cos(a)), 'wpt'[k % 3], .85), 'fx_streak')
for i in range(NF):                          # feathers shaken loose
    g = feather(.42, .18, 'tile', grade(EMERALD, .4, TURQ, .8, TIP), curl=.25, shaft=SHAFT)
    m.add(g.use('fx').rot(40 * i, 30, 60 * i).move(.5 * (-1) ** i, -2.4, 1.4), f'fx_plume{i + 1}')
tally('fx')

# ---------------------------------------------------------------- posing helpers: absolute angles
ANG = lambda v: math.degrees(math.atan2(v[2], v[0]))
RA = [ANG(E - S), ANG(W - E), ANG(T - W)]    # how high each arm bone points in the pose it is modelled in
quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()


def wing(a, prim, sec, yaw=(0, 0, 0), tilt=(0, 0, 0), side=None, pad=None):
    """Wing pose in absolute angles, seen from the front, for the left wing: 0 points outwards, 90 up, -90 down.
    a: upper arm, forearm, hand. prim: first (inner) and last (outer) primary; sec: the feathers of the forearm, elbow to wrist.
    yaw turns each bone's plane backwards (+) or forwards (-) round the vertical, tilt leans it back."""
    Q = [quat((0, 0, yaw[k])) @ quat((tilt[k], 0, 0)) @ quat((0, RA[k] - a[k], 0)) for k in range(3)]
    deg = lambda q: tuple(math.degrees(x) for x in q.to_euler('XYZ'))
    p = {**both('arm2', *deg(Q[0].inverted() @ Q[1])), **both('arm3', *deg(Q[1].inverted() @ Q[2])),
         **{'arm1.' + q: dict(rot=r, scale=1.18) for q, r in (('L', deg(Q[0])), ('R', tuple(np.array(deg(Q[0])) * [1, -1, -1])))}, **both('ter', 0, -104 - sec[0] - (RA[0] - a[0]), 0), **both('pad', 0, -(a[0] - RA[0]) * .35 if pad is None else pad, np.clip(yaw[0], -40, 30) * .4)}
    for i, (_, r, _) in enumerate(PRIM):
        p.update(both(f'prim{i + 1}', 0, r - lerp(prim[0], prim[1], (i / (NP - 1)) ** .9) - (RA[2] - a[2]), 0))
    for i in range(4):
        p.update(both(f'sec{i + 1}', 0, SECO[(3 * i + 1) // 2][1] - lerp(sec[0], sec[1], i / 3) - (RA[1] - a[1]), 0))
    return p if side is None else {k: v for k, v in p.items() if k.endswith(side)}


HIPS = A3(0, .2, 1.2)
LV = [KNEE - HIP1, HOCK - KNEE, ANK - HOCK]
SW = [math.degrees(math.atan2(-v[1], -v[2])) for v in LV]      # forward swing of each leg bone from straight down
LL = [math.hypot(v[1], v[2]) for v in LV]


def leg(q, lean, a, b, c, pitch=0, toes=0, splay=0):
    """Leg bones by their forward swing from straight down, in degrees, whatever the hips do. pitch lifts the foot, toes curl (+)."""
    g = [SW[0] - a, SW[1] - b, SW[2] - c]
    s_ = 1 if q == 'L' else -1
    q = '.' + q
    return {'leg1' + q: (g[0] - lean, 0, s_ * splay), 'leg2' + q: (g[1] - g[0], 0, 0), 'leg3' + q: (g[2] - g[1], 0, 0),
            'foot' + q: (-pitch - g[2], 0, 0), **{f'toe{i}{q}': (toes, 0, 0) for i in (1, 2, 3)}, 'toeB' + q: (-toes, 0, 0)}


def plant(q, lean, hy, hz, a, dy=0.):
    """The same, solved so the foot stands flat at its place, dy metres back."""
    r = math.radians(lean)
    y, z = (HIP1 - HIPS)[1:]
    P = np.array([HIPS[1] + hy + y * math.cos(r) - z * math.sin(r), HIPS[2] + hz + y * math.sin(r) + z * math.cos(r)])
    Kn = P + LL[0] * np.array([-math.sin(math.radians(a)), -math.cos(math.radians(a))])
    D = np.array([ANK[1] + dy, ANK[2]]) - Kn
    d = min(np.linalg.norm(D), (LL[1] + LL[2]) * .999)
    mid = math.degrees(math.atan2(-D[0], -D[1]))
    u_ = math.degrees(math.acos((LL[1] ** 2 + d * d - LL[2] ** 2) / (2 * LL[1] * d)))
    w_ = math.degrees(math.acos((LL[2] ** 2 + d * d - LL[1] ** 2) / (2 * LL[2] * d)))
    return leg(q, lean, a, mid - u_, mid + w_)


def trunk(lean, y, z, bend=0, neck=(-14, 4, 6), look=4, yaw=0, jaw=3, crest=0, hip=0, roll=0, x=0):
    """Hips to head. look: pitch of the face in the world, + down; yaw: turn of the head, shared by the neck."""
    n1, n2, n3 = neck
    crest = crest * .35                      # raised high it would look like a pair of ears
    return {'hips': dict(loc=(x, y, z), rot=(lean, roll, hip)), 'spine': (bend * .5, 0, 0), 'chest': (bend * .5, 0, 0),
            'neck1': (n1, 0, yaw * .25), 'neck2': (n2, 0, yaw * .2), 'neck3': (n3, 0, yaw * .2),
            'head': (look - lean - bend - n1 - n2 - n3, 0, yaw * .4), 'jaw': (jaw, 0, 0), 'tongue': (-jaw * .3, 0, 0),
            'crest1': (crest, 0, 0), 'crest2': (crest * .6, 0, 0), **both('crestS', crest * .7, 0, crest * .5)}


FY = {'L': -.2, 'R': .12}                    # left foot forward, right foot back
feet = lambda lean, y, z, a=62: {**plant('L', lean, y, z, a + 6, FY['L']), **plant('R', lean, y, z, a - 4, FY['R'])}
PROUD = lambda d=0: wing((60 + d, 80 + d, 48 + d), (-96, -40), (-86, -76), (46, 38, 46), (-6, -4, 0))        # wings half folded, raised and back
FALL = {**both('tl1', -24, 0, -4), **both('tl2', 4, 0, -4), **both('tl3', 26, 0, 0), **both('pl1', -34, 0, -8), **both('pl2', -14, 0, 0)}
STREAM = {**both('tl1', 0, 0, 0), **both('tl2', 0, 0, 0), **both('tl3', 0, 0, 0), **both('pl1', -6, 0, 0), **both('pl2', 0, 0, 0)}
STANCE = {**trunk(5, .06, -.06, -6, (-14, 6, 8), look=2), **feet(5, .06, -.06, 58), 'tail': (-23, 0, 0), 'tm1': (-6, 0, 0), 'tm2': (14, 0, 0),
          **FALL, **both('ban1', -4, 0, 0), **PROUD()}
m.stance(STANCE)
for q in 'LR':
    m.ik('foot.' + q, ('leg2.' + q, 'leg3.' + q, 'foot.' + q))

def K(*poses):
    """Absolute poses -> keys on top of the stance."""
    out = {}
    for p in poses:
        out.update(_norm(p))
    for b, k in out.items():
        st = _norm({b: STANCE.get(b, (0, 0, 0))})[b]
        if 'rot' in k:
            e = (quat(k['rot']) @ quat(st.get('rot', (0, 0, 0))).inverted()).to_euler('XYZ')
            k['rot'] = tuple(math.degrees(a) for a in e)
        if 'loc' in k:
            k['loc'] = tuple(np.subtract(k['loc'], st.get('loc', (0, 0, 0))))
    return out


CHAINS = [[f'{n}{i}.{q}' for i in range(1, k + 1)] for n, k in (('tl', 3), ('pl', 3), ('ban', 3)) for q in 'LR']


def trail(amp, cycles, phase=0.):
    out = [dict(bones=['tm1', 'tm2'], axis='x', amp=amp * .5, cycles=cycles, lag=.12, phase=phase)]
    for b in CHAINS:
        out += [dict(bones=b, axis='x', amp=amp * (1.3 if 'ban' in b[0] else 1), cycles=cycles, lag=.14, phase=phase),
                dict(bones=b, axis='z', amp=amp * .5, cycles=max(1, cycles - 1), lag=.12, phase=phase + (.25 if b[0].endswith('L') else 0))]
    return out


# ---------------------------------------------------------------- idle: standing, slow heavy wing beats
IL = 84
idle = {}
for f in range(0, IL, 4):
    t = f / IL
    o = lambda amp, cyc=2, lag=0.: amp * (math.sin(2 * math.pi * (cyc * t - lag)) + math.sin(2 * math.pi * lag))
    turn = 22 * (smoothstep(t, .1, .2) - smoothstep(t, .38, .5)) - 18 * (smoothstep(t, .58, .68) - smoothstep(t, .84, .97))
    idle[f] = {'hips': dict(loc=(0, 0, -o(.035, 2, .06))), 'spine': (o(1.2, 2, .1), 0, 0), 'chest': dict(rot=(-o(2.0, 2, .1), 0, turn * .15)),
               'neck1': (o(2, 2, .15), 0, turn * .3), 'neck2': (0, 0, turn * .3), 'neck3': (0, 0, turn * .2), 'head': (o(2, 2, .2), turn * .3, turn * .5),
               'jaw': (o(2.5, 1, .1), 0, 0), 'crest1': (o(4, 2, .3), 0, 0), 'crest2': (o(4, 2, .4), 0, 0), **both('crestS', o(4, 2, .35), 0, 0),
               'tail': (o(4, 2, .2), 0, o(3, 1)), 'tm1': (o(4, 2, .3), 0, 0), 'tm2': (o(4, 2, .4), 0, 0),
               **both('arm1', 0, o(-4), o(4, 2, .05)), **both('arm2', 0, o(-3, 2, .1), o(3, 2, .1)), **both('arm3', 0, o(-5, 2, .18), o(-4, 2, .18)),
               **both('pad', 0, o(-6, 2), 0), **both('ter', o(5, 2, .1), 0, 0)}
    for i in range(NP):
        idle[f].update(both(f'prim{i + 1}', 0, o(-.7 * (i - 2), 2, .24), o(.7 * i, 2, .24)))
    for i in range(3):
        idle[f].update(both(f'tl{i + 1}', o(7, 2, .25 + .12 * i), 0, o(5, 1, .1 * i)))
        idle[f].update(both(f'pl{i + 1}', o(7, 2, .2 + .12 * i), 0, o(4, 1, .1 * i)))
        idle[f].update({f'ban{i + 1}.L': (o(6, 2, .1 + .13 * i), 0, o(5, 2, .1 * i)), f'ban{i + 1}.R': (o(6, 2, .16 + .13 * i), 0, o(-5, 1, .1 * i))})
for f0 in (30, 62):                          # blinks
    f0 = f0 // 4 * 4
    for df, a in ((-4, 0), (0, 62), (4, 0)):
        idle[f0 + df].update(both('lid', 0, a, 0))


def runs(keys, out, times):
    """Bolts that run along the feather edges. times: (first frame, bolt 1..4, 'L' or 'R')."""
    for f0, k, q in times:
        _, a, l = PRIM[RUN[k - 1]]
        d = ray(a) * (l - .62) * ([1, 1, 1] if q == 'L' else [-1, 1, 1])
        for f, t in ((f0, 0), (f0 + 1, .1), (f0 + 5, .95), (f0 + 7, 1)):
            keys.setdefault(f, {})[f'fx_run{k}.{q}'] = dict(loc=tuple(d * t), scale=1)
        out.append(dict(bone=f'fx_run{k}.{q}', start=f0, peak=f0 + 1, hold=f0 + 5, end=f0 + 7))


ifx = []
runs(idle, ifx, [(4, 4, 'L'), (9, 2, 'R'), (15, 3, 'L'), (22, 4, 'R'), (28, 1, 'L'), (33, 3, 'R'), (40, 4, 'L'), (45, 2, 'L'), (51, 4, 'R'), (57, 3, 'L'), (62, 1, 'R'), (68, 2, 'L'), (73, 3, 'R')])
m.clip('idle', IL, idle, fx=ifx, loop=True)

# ---------------------------------------------------------------- attack: crouch, wing raise, leap, dive, strike, back-flap, landing
air = lambda lean, a, b, c, pitch=0, toes=0, d=8: {**leg('L', lean, a, b, c, pitch, toes, 4), **leg('R', lean, a - d, b - d, c, pitch, toes, 4)}
LIFT, FLAT = (30, 40, 30), (6, 2, -4)
AT = {
    7: K(trunk(24, .12, -.32, 6, look=-8, jaw=0, crest=-10), feet(24, .12, -.32, 76), {'tail': (-40, 0, 0)}, wing((66, 84, 62), (-70, 4), (-70, -60), (24, 14, 14))),
    10: K(trunk(20, .04, -.16, 2, look=-14, jaw=4, crest=-8), feet(20, .04, -.16, 66), {'tail': (-36, 0, 0)}, wing((44, 40, 30), (-78, 6), (-86, -80), (8, 0, -4))),
    14: K(trunk(14, -.22, .72, -4, look=-10, jaw=10, crest=10), air(14, 4, -36, -6, -50, 26), {'tail': (-30, 0, 0)}, STREAM, wing((-14, -26, -36), (-104, -30), (-104, -100), (-6, -14, -20))),
    19: K(trunk(8, -.55, 1.45, -4, look=2, jaw=8, crest=4, hip=-26, roll=16), air(8, 20, -40, 0, -40, 28), {'tail': (-20, 0, 0)}, STREAM, wing((46, 42, 34), (-66, 22), (-84, -76), (4, 4, 2))),
    24: K(trunk(24, -1.0, 2.0, 0, look=22, jaw=6, crest=2, hip=-52, roll=34, yaw=34), air(24, 24, -44, 4, -30, 28), {'tail': (-12, 0, 0)}, STREAM, wing(FLAT, (-88, 2), (-94, -88), (8, 6, 4))),
    28: K(trunk(34, -1.6, 1.85, 0, look=30, jaw=14, crest=8, hip=-14, roll=10, yaw=10), air(34, 50, -30, 20, 0, 24), {'tail': (-6, 0, 0)}, STREAM, wing((38, 58, 20), (-74, -34), (-80, -70), (44, 30, 50))),
    31: K(trunk(0, -2.15, 1.35, -4, (-8, 10, 14), look=24, jaw=28, crest=16), air(0, 86, 16, 60, 30, -16), {'tail': (8, 0, 0)}, STREAM, wing((52, 62, 50), (-56, 24), (-74, -62), (22, 16, 16))),
    34: K(trunk(-24, -2.60, .92, 2, (4, 12, 16), look=20, jaw=40, crest=22), air(-24, 82, 40, 66, 44, -22), {'tail': (20, 0, 0)}, STREAM, wing((40, 44, 34), (-62, 28), (-82, -70), (6, 0, -6))),
    38: K(trunk(-20, -2.62, .74, 6, (6, 12, 14), look=22, jaw=34, crest=14), air(-20, 72, 34, 56, 24, 38), {'tail': (12, 0, 0)}, STREAM, wing((16, 4, -8), (-84, 0), (-94, -88), (-26, -42, -54))),
    43: K(trunk(-6, -2.30, 1.0, 4, (-4, 8, 10), look=12, jaw=18, crest=4), air(-6, 74, 4, 54, 6, 24), {'tail': (-8, 0, 0)}, STREAM, wing((38, 38, 26), (-68, 16), (-84, -76), (12, 8, 4))),
    49: K(trunk(10, -1.45, .98, 0, look=8, jaw=6, crest=-6), air(10, 66, -30, 40, -10, 26), {'tail': (-24, 0, 0)}, STREAM, wing((-4, -14, -24), (-98, -20), (-100, -96), (-10, -20, -26))),
    55: K(trunk(8, -.45, .48, -2, look=6, jaw=4, crest=8), air(8, 56, -14, 30, -8, -6), {'tail': (-26, 0, 0)}, wing((48, 50, 36), (-74, 6), (-84, -76), (18, 14, 14))),
    60: K(trunk(17, .06, -.27, 4, look=2, jaw=2, crest=10), feet(17, .06, -.27, 72), {'tail': (-30, 0, 0)}, FALL, wing((38, 62, 20), (-98, -44), (-90, -82), (30, 22, 32))),
    67: K(trunk(5, .06, -.04, -5, look=2, crest=-3), feet(5, .06, -.04, 57), {'tail': (-22, 0, 0)}, PROUD(3)),
}
HIT = 34


def fly(f0, f1, f2, a, b, r0=(0, 0, 0), r1=(0, 0, 0)):
    """Keys that carry an effect from offset a to b while it is visible."""
    mid = (f1 - f0) / (f2 - f0)
    return {f0: dict(loc=tuple(a), rot=r0), f1: dict(loc=tuple(lerp(a, b, mid)), rot=tuple(lerp(r0, r1, mid))), f2: dict(loc=tuple(b), rot=r1)}


def fxkeys(clip, bone, keys):
    for f, v in keys.items():
        v = dict(v) if isinstance(v, dict) else dict(rot=v)
        clip.setdefault(f, {})[bone] = {'scale': 1, **v}      # the clip's fx list hides it at the ends


afx = []
for n, (f0, a, b, big) in {'fx_cut1': (33, (-.1, -.5, .6), (-.2, -1.9, -.5), .9), 'fx_cut2': (36, (.1, -.6, .5), (.2, -2.0, -.6), .95)}.items():
    fxkeys(AT, n, fly(f0, f0 + 2, f0 + 9, a, b))
    afx.append(dict(bone=n, start=f0, peak=f0 + 2, end=f0 + 9, scale=big))
for n, fr in (('fx_boltA', (33, 38)), ('fx_boltB', (35, 40)), ('fx_boltC', (34, 41))):
    for f0 in fr:
        for q in 'LR':
            d = 1 if q == 'R' else 0
            afx.append(dict(bone=f'{n}.{q}', start=f0 + d - 1, peak=f0 + d, hold=f0 + d + 2, end=f0 + d + 3))
afx += [dict(bone='fx_claw', start=32, peak=34, hold=37, end=43), dict(bone='fx_gust', start=10, peak=15, end=23, scale=1.5),
        dict(bone='fx_streak', start=27, peak=30, hold=33, end=38)]
runs(AT, afx, [(5, 4, 'L'), (6, 4, 'R'), (12, 2, 'L'), (13, 3, 'R'), (17, 4, 'R'), (18, 3, 'L'), (22, 1, 'L'), (22, 4, 'L'), (25, 2, 'R'), (27, 3, 'R'), (30, 2, 'L'), (31, 4, 'R'), (32, 4, 'L'), (33, 1, 'R'), (46, 3, 'L'), (48, 2, 'R'), (56, 4, 'L'), (58, 4, 'R')])
fxkeys(AT, 'fx_gust', {10: (0, 0, 0), 15: (0, 0, 70), 23: (0, 0, 130)})
fxkeys(AT, 'fx_claw', {32: dict(loc=(0, -.1, .5)), 34: dict(loc=(0, -.15, .1)), 37: dict(loc=(0, -.2, -.15)), 43: dict(loc=(0, -.25, -.4))})
fxkeys(AT, 'fx_streak', {27: dict(loc=(0, .3, 2.1), rot=(38, 0, 0)), 30: dict(loc=(0, -.4, 1.6), rot=(38, 0, 0)), 33: dict(loc=(0, -1.0, 1.1), rot=(38, 0, 0)), 38: dict(loc=(0, -1.2, .8), rot=(38, 0, 0))})
for i in range(NF):
    s_ = (-1) ** i
    f0 = 34 + i
    fxkeys(AT, f'fx_plume{i + 1}', {f0: dict(loc=(0, 0, 0)), f0 + 4: dict(loc=(s_ * (.3 + .1 * i), -.7 - .12 * i, .5 - .1 * i), rot=(80, 40 * s_, 60)),
                                    f0 + 13: dict(loc=(s_ * (.7 + .1 * i), -1.0 - .1 * i, .1 - .1 * i), rot=(190, 90 * s_, 120)),
                                    f0 + 22: dict(loc=(s_ * (.8 + .12 * i), -1.0, -.7), rot=(280, 60 * s_, 190))})
    afx.append(dict(bone=f'fx_plume{i + 1}', start=f0, peak=f0 + 4, hold=f0 + 13, end=f0 + 22))
hold = {10: 1, 12: 0, 57: 0, 60: 1}
m.clip('attack', 74, AT, wave=trail(9, 3), fx=afx, ik={'foot.L': hold, 'foot.R': hold}, hit=HIT)

# ---------------------------------------------------------------- defend: hop, slam down behind the wings, take the blow, open out


def wrap(k=0., drop=0.):
    """Both wings folded round the front like a cloak, the left one outermost. k presses them in, drop lowers them."""
    a, pr, se = (36 - drop, 30 - drop, -26 - drop), (-104, -72), (-100, -90)
    return {**wing(a, pr, se, (-46 + k, -112 + k, -158 + k), side='.L', pad=-4), **wing(a, pr, se, (-40 + k, -104 + k, -148 + k), side='.R', pad=-4)}


GUARD = (13, 49)
DF = {
    5: K(trunk(8, .06, .10, -4, look=2, jaw=10, crest=12), feet(8, .06, .10, 48), {'tail': (-24, 0, 0)}, wing((54, 60, 44), (-70, 8), (-80, -70), (6, 0, 0))),
    12: K(trunk(15, .1, -.34, 8, (-18, 0, 4), look=8, jaw=0, crest=10), feet(15, .1, -.34, 78), {'tail': (-44, 0, 0)}, wrap(0, 6)),
    16: K(trunk(13, .1, -.28, 8, (-18, 0, 4), look=7, jaw=2, crest=-4), feet(13, .1, -.28, 74), {'tail': (-40, 0, 0)}, wrap()),
    29: K(trunk(13, .08, -.27, 8, (-18, 0, 4), look=6, jaw=2, crest=0), feet(13, .08, -.27, 74), {'tail': (-40, 0, 0)}, wrap()),
    32: K(trunk(3, .25, -.34, 12, (-14, 4, 8), look=16, jaw=0, crest=8), feet(3, .25, -.34, 72), {'tail': (-26, 0, 0)}, wrap(12, 4)),
    35: K(trunk(6, .22, -.32, 10, (-16, 2, 6), look=12, jaw=6, crest=6), feet(6, .22, -.32, 72), {'tail': (-34, 0, 0)}, wrap(8, 3)),
    41: K(trunk(13, .1, -.28, 8, (-18, 0, 4), look=7, jaw=3, crest=0), feet(13, .1, -.28, 74), {'tail': (-40, 0, 0)}, wrap()),
    49: K(trunk(14, .09, -.29, 8, (-18, 0, 4), look=6, jaw=2, crest=-6), feet(14, .09, -.29, 75), {'tail': (-42, 0, 0)}, wrap(0, 3)),
    56: K(trunk(3, .05, -.02, -4, look=0, jaw=22, crest=12), feet(3, .05, -.02, 54), {'tail': (-28, 0, 0)}, wing((52, 66, 42), (-84, -16), (-84, -74), (16, 10, 14))),
}
dfx = []
spin = {}
for i in range(CY):
    sg, st = (1 if i % 2 else -1), 6 + i
    fr = [st, st + 6] + list(range(st + 11, 46, 5)) + [46, 48 + i]
    fxkeys(DF, f'fx_cy{i + 1}', {f: dict(rot=(0, 0, sg * (f - st) * (17 - i))) for f in fr})
    dfx.append(dict(bone=f'fx_cy{i + 1}', start=st, peak=st + 6, hold=46, end=48 + i))
for i in range(3):
    sg = (1, -1, 1)[i]                       # the row of blades rises, one after the other, and breathes with the blow
    fxkeys(DF, f'fx_row{i + 1}', {9 + i: dict(loc=(0, 0, 0)), 14 + i: dict(loc=(0, 0, 0)), 30: dict(loc=(0, 0, .02 * sg)), 32: dict(loc=(0, .10, 0)), 36: dict(loc=(0, 0, 0)), 47: dict(loc=(0, 0, 0)), 52 + i: dict(loc=(0, -.15, .1))})
    dfx.append(dict(bone=f'fx_row{i + 1}', start=9 + i, peak=14 + i, hold=47, end=52 + i))
    for f0 in (14 + 3 * i, 27 + 2 * i, 40 + 2 * i):
        fxkeys(DF, f'fx_zap{i + 1}', {f0: (0, 0, 55 * i + 7 * f0), f0 + 1: (0, 0, 55 * i + 7 * f0), f0 + 3: (0, 0, 55 * i + 7 * f0 + 20), f0 + 4: (0, 0, 55 * i + 7 * f0 + 20)})
        dfx.append(dict(bone=f'fx_zap{i + 1}', start=f0, peak=f0 + 1, hold=f0 + 3, end=f0 + 4))
dfx += [dict(bone='fx_burst', start=30, peak=32, hold=34, end=40, scale=1.0),
        dict(bone='fx_gust', start=10, peak=16, end=23, scale=1.4)]
fxkeys(DF, 'fx_gust', {10: (0, 0, 0), 16: (0, 0, 70), 23: (0, 0, 130)})
runs(DF, dfx, [(6, 4, 'L'), (7, 4, 'R'), (16, 2, 'L'), (20, 4, 'L'), (24, 3, 'R'), (29, 1, 'L'), (33, 4, 'L'), (34, 2, 'R'), (39, 3, 'L'), (44, 4, 'R'), (53, 4, 'L'), (54, 4, 'R')])
m.clip('defend', 64, DF, wave=trail(5, 3), fx=dfx, guard=GUARD)

# ---------------------------------------------------------------- summon: a closed ball of wings in a storm, that bursts open with a scream
SL = 62
SM = {
    0: K(trunk(26, .1, -.38, 12, (-6, 6, 10), look=46, jaw=0, crest=-14), feet(26, .1, -.38, 82), {'tail': (-44, 0, 0)}, wrap(0, 8)),
    11: K(trunk(28, .1, -.40, 12, (-6, 6, 10), look=48, jaw=0, crest=-16), feet(28, .1, -.40, 84), {'tail': (-46, 0, 0)}, wrap(2, 10)),
    16: K(trunk(22, .1, -.34, 8, (-14, 2, 6), look=14, jaw=4, crest=-4), feet(22, .1, -.34, 78), {'tail': (-40, 0, 0)}, wrap(-3, 2)),
    23: K(trunk(-6, .04, .02, -4, (-8, 6, 6), look=-12, jaw=36, crest=20), feet(-6, .04, .02, 54), {'tail': (-22, 0, 0)}, wing((46, 54, 44), (-66, 22), (-80, -68), (10, 6, 4))),
    28: K(trunk(-8, .04, .03, -5, (-8, 6, 6), look=-15, jaw=40, crest=24, yaw=6), feet(-8, .04, .03, 54), {'tail': (-20, 0, 0)}, wing((50, 58, 50), (-60, 28), (-78, -64), (14, 8, 6))),
    36: K(trunk(-6, .04, .02, -4, (-8, 6, 6), look=-12, jaw=34, crest=20, yaw=-6), feet(-6, .04, .02, 54), {'tail': (-22, 0, 0)}, wing((46, 54, 44), (-66, 20), (-80, -68), (12, 8, 6))),
    45: K(trunk(8, .06, -.12, -2, look=6, jaw=6, crest=2), feet(8, .06, -.12, 62), {'tail': (-37, 0, 0)}, wing((44, 70, 28), (-98, -40), (-88, -80), (32, 24, 36))),
    54: K(trunk(5, .06, -.05, -6, look=2, crest=-2), feet(5, .06, -.05, 57), {'tail': (-22, 0, 0)}, PROUD(3)),
}
sfx = []
for i in range(CY):                          # the storm that carries him in: it closes round the ball and is torn open from below
    sg, end = (1 if i % 2 else -1), 21 + i
    fr = [1, 6, 12, 18, end]
    fxkeys(SM, f'fx_cy{i + 1}', {f: dict(rot=(0, 0, sg * f * (17 - i))) for f in fr})
    sfx.append(dict(bone=f'fx_cy{i + 1}', start=1, peak=6, hold=18, end=end, scale=.92))
for i in range(3):
    for f0 in (5 + 4 * i, 17 + 2 * i):
        fxkeys(SM, f'fx_zap{i + 1}', {f0: (0, 0, 55 * i + 7 * f0), f0 + 1: (0, 0, 55 * i + 7 * f0), f0 + 3: (0, 0, 55 * i + 7 * f0 + 20), f0 + 4: (0, 0, 55 * i + 7 * f0 + 20)})
        sfx.append(dict(bone=f'fx_zap{i + 1}', start=f0, peak=f0 + 1, hold=f0 + 3, end=f0 + 4))
fxkeys(SM, 'fx_gust', {18: (0, 0, 0), 24: (0, 0, 70), 34: (0, 0, 130)})
sfx += [dict(bone='fx_gust', start=18, peak=24, end=34, scale=1.7)]
runs(SM, sfx, [(23, 4, 'L'), (24, 4, 'R'), (27, 2, 'L'), (28, 3, 'R'), (31, 3, 'L'), (33, 1, 'R'), (36, 4, 'L'), (38, 2, 'R'), (44, 3, 'L'), (48, 4, 'R')])
m.clip('summon', SL, SM, wave=trail(8, 3), fx=sfx)

if __name__ == '__main__':
    print('tris', COUNT)
    m.finish(ao=.22, ao_dist=.2, ao_tint='#a8763e', card=dict(clip='attack', frame=34, yaw=30, pitch=-2, zoom=1.12, shift=(.04, -.05)))

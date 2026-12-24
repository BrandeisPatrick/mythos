"""Zephrax, Tempest Roc - an armoured storm eagle.

Sections: skeleton, feather and armour builders, body, wings, tail, legs, head, armour, effects, posing, clips.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *
from forge import _norm

m = Monster('zephrax', 'Zephrax, Tempest Roc', attribute='WIND', type='Winged Beast', level=4, atk=1800, defense=1300,
            deck='Myth', range='melee', accent='#8dff5a',
            lore='It nests in the eye of a storm that has never stopped. Sailors count its wing beats, '
                 'for on the ninth the sky comes down.')

NIGHT, EMERALD, TEAL, TURQ, ICE, WHITE = '#0c6048', '#10a262', '#14bda2', '#3cebdc', '#b2fff0', '#f6fff9'
LIME, GOLD0, GOLD1, GOLD2, ETCH = '#8dff5a', '#8a4a10', '#e09a22', '#ffe07a', '#4a2408'
SCALE0, SCALE1, SCALE2 = '#8f4312', '#e8952a', '#ffd070'
INDIGO0, INDIGO1 = '#1d1f5c', '#4757c9'
A3 = lambda *p: np.asarray(p, float)
sin, cos = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))
lerp = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
ray = lambda a: A3(cos(a), 0, sin(a))
RND = np.random.RandomState(7)

# ---------------------------------------------------------------- skeleton
HEAD = A3(0, -.38, 2.56)                     # head joint; the head is modelled around it, then scaled by HS
HS = 1.2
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
NP = 9
PRIM = []                                    # (root, angle above horizontal, length)
for i in range(NP):
    t = i / (NP - 1)
    PRIM.append((lerp(W, T, .02 + .95 * t) + A3(0, 0, -.01), -86 + 76 * t ** 1.05, .94 + .34 * math.sin(math.pi * (.12 + .68 * t))))
for i, (p, a, l) in enumerate(PRIM):
    m.bone(f'prim{i + 1}.L', p, p + ray(a) * .4, 'arm3.L')
NS = 8
SECO = []
for i in range(NS):
    t = i / (NS - 1)
    SECO.append((lerp(E, W, -.02 + .98 * t) + A3(0, 0, -.02), -104 + 16 * t, .74 + .2 * t))
for i in range(4):
    p, a, l = SECO[2 * i]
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
CHC = [A3(0, -.55, 1.68), A3(0, -.56, 1.55), A3(0, -.55, 1.38)]                                  # pendant under the medallion
m.chain('chc', CHC, 'chest')
CHS = [A3(.33, -.19, 1.36), A3(.35, -.21, 1.24), A3(.36, -.21, 1.04)]                            # charms on the belt
m.chain('chs', CHS, 'hips', '.L')
BAN = [A3(.16, .34, 2.08), A3(.24, .62, 1.86), A3(.34, .86, 1.52), A3(.44, 1.02, 1.14)]          # torn war ribbons
m.chain('ban', BAN, 'chest', '.L')

for i in range(4):
    m.bone(f'fx_cut{i + 1}', (0, -2.3, 1.5), (0, -2.3, 1.9), 'root')
BOLTS = {'fx_boltA.L': ((1.5, -2.5, 2.7), (.3, -4.4, .2), 3), 'fx_boltB.L': ((1.0, -2.6, 1.9), (1.2, -4.5, .5), 8),
         'fx_boltC.L': ((.45, -2.4, 3.0), (.12, -4.7, 1.0), 15)}
for n, (a, b, _) in BOLTS.items():
    m.bone(n, a, A3(*a) + A3(0, 0, .3), 'root')
m.bone('fx_claw', (0, -3.7, 1.45), (0, -3.7, 1.85), 'root')
m.bone('fx_gust', (0, 0, .05), (0, 0, .4), 'root')
m.bone('fx_dust', (0, 0, .05), (0, 0, .4), 'root')
m.bone('fx_burst', (0, -1.2, 1.25), (0, -1.2, 1.6), 'root')
m.bone('fx_streak', (0, -1.0, 1.4), (0, -1.0, 1.8), 'root')
NF = 6
for i in range(NF):
    m.bone(f'fx_plume{i + 1}', (.5 * (-1) ** i, -2.4, 1.4), (.5 * (-1) ** i, -2.4, 1.7), 'root')
CY = 7
for i in range(CY):
    m.bone(f'fx_cy{i + 1}', (0, -.1, .22 + .37 * i), (0, -.1, .45 + .37 * i), 'root')
for i in range(3):
    m.bone(f'fx_deb{i + 1}', (0, -.1, .5 + .7 * i), (0, -.1, .8 + .7 * i), 'root')
    m.bone(f'fx_zap{i + 1}', (0, -.1, .6 + .7 * i), (0, -.1, .9 + .7 * i), 'root')
m.mirror_bones()
BODY = ['hips', 'spine', 'chest', 'neck1', 'neck2', 'neck3', 'head', 'arm1.L', 'arm1.R', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R', 'tail']

COUNT = {}


def tally(tag):
    n = sum(len(q) - 2 for g in m.parts for q in g.f)
    COUNT[tag] = n - sum(COUNT.values())


# ---------------------------------------------------------------- feathers
SHAPES = {   # (t along the feather, half width on the leading side, on the trailing side)
    'blade': [(0, .2, .2), (.06, .48, .48), (.22, .76, .95), (.5, .74, 1), (.7, .6, .82), (.87, .38, .42), (1, .3, -.3)],
    'notch': [(0, .35, .35), (.18, .8, .85), (.5, .95, 1), (.8, .8, .85), (.93, .42, .4), (1, .15, -.15)],
    'point': [(0, .4, .4), (.3, .85, .85), (.6, 1, 1), (.83, .66, .66), (1, 0, 0)],
    'scale': [(0, .5, .5), (.4, .95, .95), (.68, 1, 1), (.88, .6, .6), (1, 0, 0)],
    'long': [(0, .45, .45), (.32, 1, 1), (.65, .78, .78), (1, 0, 0)],
    'plume': [(0, .12, .12), (.2, .42, .42), (.5, .62, .62), (.76, 1, 1), (.9, .8, .8), (.97, .36, .36), (1, 0, 0)],
}


def feather(length, width, shape='point', stops=((0, EMERALD), (1, TURQ)), ridge=.018, thick=.012, sweep=0., curve=0.,
            curl=0., twist=0., nicks=(), flat=False, shaft=None, barbs=0, tone=1., rows=0, eye=None, edge=.84):
    """Grows along +Z, front towards -Y, leading edge towards -X.
    stops [(t, colour)]: close t's make a hard band. curve bends it forward evenly, curl only at the tip.
    nicks [(t, side -1/1, depth)]: splits in the vane. shaft: colour of a raised rachis. barbs: dark strokes per vane.
    eye (t, radius): a peacock mark. flat: closed back without a ridge, for feathers seen from one side."""
    tr, lr, rr = [np.array(q, float) for q in zip(*SHAPES[shape])]
    st, sc = [t for t, _ in stops], np.array([rgb(c) for _, c in stops])

    def half(t, side):
        w = np.interp(t, tr, lr if side < 0 else rr) * width / 2
        for tn, sd, dp in nicks:
            if sd == side and tn <= t < tn + .11:
                w *= 1 - dp * (1 - (t - tn) / .11)
        return w

    def at(t, u, lift=0., back=False):
        l, r = half(t, -1), half(t, 1)
        mid, h = float(np.interp(t, tr, rr) - np.interp(t, tr, lr)) * width / 4, ridge * (1 - .85 * t)
        x = mid + (u * (r - mid) if u > 0 else u * (mid + l))
        y = (thick / 2 + h * .6) * (1 - abs(u)) + lift if back else -(thick / 2 + h) * (1 - abs(u)) - lift
        k = math.radians(twist * t)
        return A3(sweep * length * t * t + x * math.cos(k) - y * math.sin(k),
                  -(curve * t * t + curl * t ** 4) * length + x * math.sin(k) + y * math.cos(k), t * length)
    tint = lambda t: np.array([np.interp(t, st, sc[:, q]) for q in range(3)]) * tone
    ts = {t for t in tr if not flat or all(abs(t - q) > .075 or q in (0, 1) for q, _ in stops)} | {t for t, _ in stops if 0 < t < 1} | set(np.linspace(0, 1, rows + 1) if rows else ())
    for tn, _, _ in nicks:
        ts |= {tn - .004, tn + .004, tn + .11}
    ts = sorted(t for t in ts if 0 <= t <= 1)
    ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > 1e-3]
    v, col, f, k = [], [], [], 3 if flat else 4
    for t in ts:
        c = tint(t)
        cs = c * (1 - .3 * (1 - t))
        v += [at(t, -1), at(t, 0), at(t, 1), at(t, 0, back=True)][:k]
        col += [(*c, 1), (*cs, 1), (*(c * edge), 1), (*cs, 1)][:k]
    for i in range(len(ts) - 1):
        a, b = k * i, k * i + k
        f += [(a + j, a + (j + 1) % k, b + (j + 1) % k, b + j) for j in range(k)]
    f += [tuple(range(k))[::-1]]
    sides = (False,) if flat else (False, True)
    if shaft is not None and not flat:       # raised rachis: an open roof along the middle, so it gets no ink line
        s0, s1 = rgb(shaft) * tone, rgb(shaft) * tone * .45
        for back in sides:
            q = len(v)
            tt = [t for t in ts if t <= .94]
            for t in tt:
                w, e = max(.0045, width * .036 * (1 - .7 * t)), .004 + width * .035 * (1 - .6 * t)
                p, sg = at(t, 0, .001, back), 1 if back else -1
                v += [p + A3(-w, 0, 0), p + A3(0, sg * e, 0), p + A3(w, 0, 0)]
                col += [(*s1, 1), (*s0, 1), (*s1, 1)]
            for i in range(len(tt) - 1):
                a, b = q + 3 * i, q + 3 * i + 3
                for j in (0, 1):
                    f.append((a + j, a + j + 1, b + j + 1, b + j)[::-1 if back else 1])
    if barbs and not flat:                   # one thin triangle a stroke, from the shaft out to the edge
        for back in sides:
            for sd in (-1, 1):
                for i in range(barbs):
                    t = .14 + .72 * (i + (.5 if sd > 0 else 0)) / barbs
                    q, c = len(v), tint(min(t + .06, 1)) * .5
                    v += [at(t, sd * .1, .004, back), at(t + .008 / length, sd * .1, .004, back), at(min(t + .1, .97), sd * .9, .004, back)]
                    col += [(*c, 1)] * 3
                    f.append((q, q + 1, q + 2) if (sd > 0) != back else (q, q + 2, q + 1))
    if eye:
        te, re_ = eye
        for j, (r, c) in enumerate(((1, GOLD2), (.8, EMERALD), (.6, LIME), (.4, NIGHT))):
            q, n = len(v), 12
            pts = [(0, 0)] + [(math.cos(a), math.sin(a) * 1.5 - .25 * r) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
            for x, z in pts:
                t = te + z * re_ * r / length
                l, rt = half(t, -1), half(t, 1)
                mid = float(np.interp(t, tr, rr) - np.interp(t, tr, lr)) * width / 4
                u = np.clip(x * re_ * r / max((rt - mid) if x > 0 else (mid + l), 1e-3), -1, 1)
                v.append(at(t, u, .008 + .003 * j))
                col.append((*rgb(c), 1))
            f += [(q, q + 1 + i, q + 1 + (i + 1) % n) for i in range(n)]
    g = Geo(v, f, col, sharp=30).surface('feather', max(.6, min(1.3, width / .2)))
    z = np.clip(g.v[:, 2] / length, 0, 1)    # the baked pattern: straight, with the shaft at x = 0
    g.p0 = np.stack([g.v[:, 0] - sweep * length * z * z - (np.interp(z, tr, rr) - np.interp(z, tr, lr)) * width / 4, g.v[:, 1], g.v[:, 2]], 1)
    return g


def bands(*q):
    """bands('c0', .5, 'c1', .8, 'c2') -> stops with a short, crisp change at .5 and .8."""
    out = [(0, q[0])]
    for i in range(1, len(q), 2):
        out += [(q[i] - .012, q[i - 1]), (q[i] + .012, q[i + 1])]
    return out + [(1, q[-1])]


def wear(n, lo=.35, hi=.85, depth=(.2, .5)):
    """Random splits, alternating sides."""
    return [(RND.uniform(lo, hi), 1 if (i + RND.randint(2)) % 2 else -1, RND.uniform(*depth)) for i in range(n)]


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


def tuft(p, d, n, l, spread, bone, c0=ICE, c1=WHITE, mirror=True, w=.05, seed=0):
    """Loose down: thin curling leaves."""
    rs = np.random.RandomState(seed)
    d = A3(*d) / np.linalg.norm(d)
    for i in range(n):
        q = d + rs.uniform(-1, 1, 3) * spread
        g = feather(l * rs.uniform(.7, 1.2), w * rs.uniform(.8, 1.3), 'long', [(0, c0), (1, c1)], ridge=.01, flat=True,
                    curve=rs.uniform(-.2, .3), curl=rs.uniform(-.3, .3), tone=rs.uniform(.85, 1.05))
        m.add(g.aim(A3(*p) + rs.uniform(-1, 1, 3) * l * .12, q, d + rs.uniform(-.6, .6, 3) + A3(0, -.3, .3)), bone, mirror=mirror)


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
    return g.grad(lo, hi, axis).use('metal')


def strip(P, N, w, lift=.003, closed=False, taper=False):
    """Flat line lying on a surface: engraving, inlay, scratches. Open geometry, so it gets no ink outline."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    n = len(P)
    tg = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    sd = np.cross(N, tg)
    sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-9
    k = np.sin(np.linspace(.08, np.pi - .08, n))[:, None] ** .6 if taper else 1
    v = np.concatenate([P + sd * w / 2 * k + N * lift, P - sd * w / 2 * k + N * lift])
    return Geo(v, [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n if closed else n - 1)], sharp=180)


def tree_of(g):
    return BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)


def etch(tree, pts, w=.012, colour=ETCH, mat='cloth', lift=.003, closed=False, taper=True, res=1):
    """Project a drawing [(x, z), ...] along +Y onto a part and lay a line there."""
    P, N = [], []
    for x, z in (spline(pts, res) if res > 1 else pts):
        h = tree.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
        if h[0] is not None:
            P.append(h[0])
            N.append(h[1] if h[1].y < 0 else -h[1])
    if len(P) < 2:
        return None
    return strip(P, N, w, lift, closed, taper).paint(colour).use(mat)


def stud(p, n, r=.014, c=GOLD2):
    """Rivet: a small open dome with a dark foot."""
    a = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    R = lambda q, z: [(q * r * math.cos(t), q * r * math.sin(t), z * r) for t in a]
    v = R(1.35, .0) + R(1, .35) + R(.6, .85) + [(0, 0, 1.0 * r)]
    f = [(6 * k + j, 6 * k + (j + 1) % 6, 6 * k + 6 + (j + 1) % 6, 6 * k + 6 + j) for k in (0, 1) for j in range(6)]
    f += [(12 + j, 12 + (j + 1) % 6, 18) for j in range(6)]
    col = [(*rgb(ETCH), 1)] * 6 + [(*rgb(GOLD1), 1)] * 6 + [(*rgb(c), 1)] * 7
    return Geo(v, f, col, 'metal', 60).aim(p, n, (.3, .2, 1))


def loop_pts(o, k, n):
    """n points spaced evenly round the outline o scaled by k about its middle."""
    c = o.mean(0)
    q = c + (np.vstack([o, o[:1]]) - c) * k
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    s_ = (np.arange(n) + .5) / n * d[-1]
    return np.stack([np.interp(s_, d, q[:, 0]), np.interp(s_, d, q[:, 1])], 1)


def gplate(outline, thick=.03, bulge=.05, k=.76, studs=0, lines=(), lo=GOLD0, hi=GOLD2, rings=3, w=.011, r=.012, inlay=()):
    """Gold plate with a stepped edge: dark border, raised centre, rivets, engraving and bright filigree (inlay)."""
    o = np.asarray(outline, float)
    c = o.mean(0)
    base = gold(plate(o, thick, bulge, rings=2), lo, GOLD1).surface('metal')
    inner = plate(c + (o - c) * k, .02, bulge * k * k, rings=rings).move(0, -(thick / 2 + bulge * (1 - k * k)) - .006, 0)
    out = Set([base, gold(inner, GOLD1, hi).surface('engraved', .55)])
    tb, ti = tree_of(base), tree_of(inner)
    out.append(etch(tb, [tuple(p) for p in loop_pts(o, k * 1.07, len(o) * 3)], w * 1.2, closed=True, taper=False))
    for x, z in loop_pts(o, (1 + k * 1.05) / 2, studs) if studs else ():
        h = tb.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
        if h[0] is not None:
            out.append(stud(h[0], h[1] if h[1].y < 0 else -h[1], r))
    for l in lines:
        out.append(etch(ti, l, w))
    for l in inlay:
        out.append(etch(ti, l, w * 2, lift=.002))
        out.append(etch(ti, l, w, '#fff6c8', 'metal', lift=.005))
    return Set(g for g in out if g is not None)


def swirl(cx, cz, r, turns=1.4, a0=0, sgn=1, n=12):
    """Spiral drawing for filigree."""
    return [(cx + r * (1 - .85 * t) * math.cos(sgn * (a0 + turns * 2 * math.pi * t)),
             cz + r * (1 - .85 * t) * math.sin(sgn * (a0 + turns * 2 * math.pi * t))) for t in np.linspace(0, 1, n)]


def gplume(l, w, lo=GOLD0, hi=GOLD2, **kw):
    """A feather of beaten gold with an engraved vane."""
    kw = {'shape': 'point', 'ridge': .03, 'thick': .02, 'shaft': '#fff3c0', **kw, 'barbs': 0}
    return feather(l, w, kw.pop('shape'), [(0, lo), (.6, GOLD1), (1, hi)], **kw).use('metal').surface('feather', 1.4)


def faceted(g, c0, c1, light=(-.4, -.6, .7)):
    """Cut gem: every face gets its own flat colour."""
    v, f, col = [], [], []
    L = A3(*light) / np.linalg.norm(light)
    for q in g.f:
        p = g.v[list(q)]
        n = np.cross(p[1] - p[0], p[-1] - p[0])
        n /= np.linalg.norm(n) + 1e-9
        t = np.clip(.5 + .5 * abs(n @ L) * (1 if n @ L > 0 else -.9) + RND.uniform(-.12, .12), 0, 1)
        f.append(tuple(range(len(v), len(v) + len(q))))
        v += list(p)
        col += [(*mix(c0, c1, t), 1)] * len(q)
    return Geo(v, f, col, g.mat, 5)


def jewel(r, prongs=6, c0='#04703a', c1='#8dff6a', seg=8):
    """Faceted wind gem in a pronged setting, facing -Y."""
    gem = lathe([(0, -.2 * r), (r * .95, 0), (r, .16 * r), (r * .62, .5 * r), (0, .56 * r)], seg, sharp=5)
    gem = faceted(gem, c0, c1, (-.4, -.3, .9)).use('glow:' + LIME)
    cup = lathe([(r * 1.32, -.25 * r), (r * 1.36, 0), (r * 1.22, .2 * r), (r * 1.04, .16 * r), (r * .96, 0)], max(12, seg * 2), sharp=35)
    out = Set([gem, gold(cup, GOLD0, GOLD2)])
    for i in range(prongs):                  # claws: open roofs, so they stay free of ink
        a = 360 * (i + .5) / prongs
        d, e = A3(cos(a), sin(a), 0), A3(-sin(a), cos(a), 0)
        v, col = [], []
        for q, z, w in ((1.3, .1, .2), (1.18, .46, .2), (.9, .62, .15), (.62, .66, .02)):
            c = d * r * q + A3(0, 0, z * r)
            v += [c - e * w * r - A3(0, 0, .12 * r), c + d * .1 * r + A3(0, 0, .08 * r), c + e * w * r - A3(0, 0, .12 * r)]
            col += [(*rgb(GOLD0), 1), (*rgb('#fff3c0'), 1), (*rgb(GOLD0), 1)]
        out.append(Geo(v, [(3 * k + j, 3 * k + j + 1, 3 * k + j + 4, 3 * k + j + 3) for k in range(3) for j in (0, 1)], col, 'metal', 40))
    return out.rot(90, 0, 0)


def links(path, n, r=.02, w=.006, c0=GOLD0, c1=GOLD2):
    """Chain along a curve."""
    sp = spline(path, 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))])
    at = lambda x: A3(*[np.interp(x * d[-1], d, sp[:, k]) for k in range(3)])
    out = Set()
    for i in range(n):
        g = ring(r, w, 8, 4, sharp=60).scale(.62, 1, 1).rot(90, 0, 0).rot(90, 0, 90 * (i % 2)).grad(c0, c1).use('metal')
        g.v = g.v[:, [0, 2, 1]] * [1, -1, 1]
        t = (i + .5) / n
        out.append(g.aim(at(t), at(min(t + .03, 1)) - at(max(t - .03, 0)), (.3, -1, .1)))
    return out


def rope(rx, ry, cy, z, r=.028, n=26, tilt=0., seg=54):
    """Twisted rim round the body."""
    g = ring(1, r, seg, 6 if seg > 40 else 5, sharp=50)
    a = np.arctan2(g.v[:, 1], g.v[:, 0])
    rr = np.hypot(g.v[:, 0], g.v[:, 1]) - 1
    b = np.arctan2(g.v[:, 2], rr)
    k = 1 + .28 * np.sin(n * a + 2 * b)
    g.v = np.stack([np.cos(a) * (rx + rr * k), cy + np.sin(a) * (ry + rr * k), z + g.v[:, 2] * k + tilt * np.sin(a)], 1)
    g.col[:, :3] = mix(GOLD0, GOLD2, smoothstep(k, .75, 1.25))
    return g.use('metal')


# ---------------------------------------------------------------- body
torso = tube([(0, .46, 1.07), (0, .26, 1.18), (0, .1, 1.42), (0, -.08, 1.72), (0, -.04, 2.0), (0, -.05, 2.24), (0, -.19, 2.44), (0, -.38, 2.6)],
             [(.12, .09), (.26, .22), (.33, .31), (.46, .44), (.38, .33), (.2, .2), (.15, .155), (.13, .13)], sides=22)
parts = [torso, ball((.21, .24, .33)).rot(-16, 0, 0).move(0, -.41, 1.74)]    # keel
for q in (1, -1):
    parts.append(ball((.2, .2, .22)).move(q * .38, .06, 1.92))              # shoulder
    parts.append(ball((.17, .12, .26)).rot(0, q * 12, 0).move(q * .2, .26, 1.82))      # back muscle
    parts.append(tube([(q * .21, .16, 1.34), HIP1 * [q, 1, 1] + A3(q * .03, -.03, -.06), KNEE * [q, 1, 1] + A3(q * -.01, .1, 0),
                       lerp(KNEE, HOCK, .6) * [q, 1, 1] + A3(0, .03, 0), HOCK * [q, 1, 1] + A3(0, .0, .05)],
                      [.2, .235, .215, .15, .08], sides=14))
    parts.append(tube([(q * .3, .12, 1.95), S * [q, 1, 1] + A3(q * .2, .03, .02), E * [q, 1, 1]], [.17, .13, .09]))
body = fuse(parts, voxel=.03, tris=1600)
body.grad(TEAL, NIGHT, 'y', lo=-.3, hi=.3)
body.tint(ICE, lambda v, n: smoothstep(-n[:, 1], .1, .7) * smoothstep(v[:, 2], 1.1, 1.4))
m.add(body, bones=BODY, power=5)
bvh = tree_of(body)


def surf(c, d, far=.9, tree=None):
    c, d = Vector(c), Vector(d).normalized()
    hit = (tree or bvh).ray_cast(c + d * far, -d, far)
    if hit[0] is None:
        return None
    return hit[0], hit[1] if hit[1].dot(d) > 0 else -hit[1]


def coat(axis, rows, colour, bones=BODY, power=5, shape='scale', keep=lambda p, n: True, lift=.16, seed=1, tree=None, off=(0, 0),
         post=None, worn=.2, ridge=.02):
    """Shingle feathers over a surface. axis: points from the top down.
    rows: (t, count, half angle, length, width, shaft?, barbs). off: middle of the arc, degrees."""
    ax = spline(axis, 12)
    rs = np.random.RandomState(seed)
    out = []
    for k, (t, n, half, l, w, sh, nb) in enumerate(rows):
        x = t * (len(ax) - 1)
        i = min(int(x), len(ax) - 2)
        c = lerp(ax[i], ax[i + 1], x - i)
        down = Vector(ax[min(i + 3, len(ax) - 1)] - ax[max(i - 2, 0)]).normalized()
        full = half > 179
        for j in range(n):
            a = -half + 2 * half * (j + (.5 + .5 * (k % 2) if full else 0)) / (n if full else max(n - 1, 1)) + off[0]
            d = Vector((sin(a), 0, cos(a))) if abs(down.y) > .8 else Vector((0, -cos(a), sin(a))) if abs(down.x) > .7 else Vector((sin(a), -cos(a), 0))
            d = (d - down * d.dot(down)).normalized()
            h = surf(c, d, tree=tree)
            if h is None or not keep(*h):
                continue
            p, nn = h
            tan = (down - nn * down.dot(nn)).normalized()
            jit, siz = rs.uniform(-1, 1), rs.uniform(.86, 1.16)
            st = colour(p, nn)
            nk = [(rs.uniform(.45, .7), rs.choice([-1, 1]), rs.uniform(.3, .6))] if rs.rand() < worn else ()
            g = feather(l * siz, w * (.5 + .5 * siz), shape, st, ridge=ridge, curve=-.05, curl=rs.uniform(-.06, .02), flat=True, nicks=nk,
                        twist=jit * 9, tone=rs.uniform(.86, 1.1), shaft=mix(st[-1][1], '#ffffff', .35) if sh else None, barbs=nb)
            g.aim(p - nn * .004, tan + nn * (lift + rs.uniform(-.03, .05)) + tan.cross(nn) * jit * .07, nn)
            out.append(post(g) if post else g)
    big = out[0]
    n = np.cumsum([0] + [len(g.v) for g in out])
    big = Geo(np.vstack([g.v for g in out]), [tuple(i + o for i in f) for g, o in zip(out, n) for f in g.f], np.vstack([g.col for g in out]), 'skin', 30).surface('feather', out[0].surf[1])
    big.p0 = np.vstack([g._p0() for g in out])
    m.add(big, bones=bones if len(bones) > 1 else None, bone=bones[0] if len(bones) == 1 else None, power=power)


def torso_col(p, n):
    f = -n.y
    if f > .3:
        return bands(ICE, .55, WHITE) if p.z > 1.6 else bands(TURQ, .5, ICE)
    if f > -.15:
        return bands(TEAL, .62, TURQ)
    return bands(NIGHT, .5, EMERALD, .8, TURQ)


coat([(0, -.04, 2.12), (0, -.06, 1.8), (0, .08, 1.5), (0, .24, 1.22), (0, .36, 1.12)],
     [(.06, 18, 180, .19, .15, 1, 0), (.15, 20, 180, .2, .155, 1, 3), (.24, 21, 180, .21, .16, 1, 3), (.33, 22, 180, .21, .165, 1, 3),
      (.42, 21, 180, .21, .16, 1, 3), (.51, 20, 180, .2, .155, 1, 0), (.6, 18, 180, .2, .155, 1, 0), (.7, 17, 180, .19, .15, 0, 0),
      (.8, 15, 180, .18, .15, 0, 0), (.9, 13, 180, .18, .14, 0, 0)],
     torso_col, bones=['hips', 'spine', 'chest', 'neck1', 'arm1.L', 'arm1.R'], lift=.26, keep=lambda p, n: not (abs(p.x) > .34 and 1.8 < p.z and abs(n.x) > .75) and not (abs(p.x) > .3 and p.z < 1.32)
     and not (abs(p.x) < .22 and p.y < -.34 and 1.42 < p.z) and p.z < 1.99)
# Breast shingles down the keel, where the rings above are too far apart.
for k in range(7):
    for x in np.linspace(-.13, .13, 3) if k % 2 else np.linspace(-.2, .2, 4):
        z = 1.86 - .075 * k + abs(x) * .16
        h = surf((x, -.1, z), (0, -1, 0))
        if h is not None:
            dn = Vector((0, 0, -1)) - h[1] * -h[1].z
            m.add(feather(RND.uniform(.17, .2), .155, 'scale', bands(ICE, .55, WHITE) if k < 4 else bands(TEAL, .5, TURQ, .85, ICE), ridge=.022, flat=True, curl=-.03, twist=RND.uniform(-9, 9),
                          tone=RND.uniform(.88, 1.1), shaft=WHITE, nicks=wear(1, .5, .75) if RND.rand() < .3 else ())
                  .aim(h[0] - h[1] * .002, dn.normalized() + h[1] * .24 + Vector((x * .5, 0, 0)), h[1]), 'chest')
# Long scapular feathers hang down the back over the shell, longest in the middle.
coat([(0, .1, 2.12), (0, .12, 1.8), (0, .2, 1.45)],
     [(.05, 7, 62, .34, .17, 1, 4), (.3, 9, 66, .38, .18, 1, 4), (.58, 8, 60, .42, .18, 1, 4)],
     lambda p, n: bands(NIGHT, .42, EMERALD, .72, TEAL, .88, ICE), seed=5, lift=.24, off=(180, 0), shape='point')
# Rump and tail coverts.
coat([(0, .2, 1.42), (0, .36, 1.2), (0, .6, 1.0)],
     [(.15, 7, 70, .3, .16, 1, 3), (.42, 7, 75, .34, .17, 1, 3), (.68, 7, 80, .36, .17, 1, 3)],
     lambda p, n: bands(NIGHT, .5, EMERALD, .76, TURQ), bones=['hips', 'tail'], seed=6, lift=.12, off=(180, 0), shape='point')
tally('body')
# Neck: small and tight under the head, growing into a mane that spills over the collar.
coat([(0, -.42, 2.66), (0, -.3, 2.56), (0, -.17, 2.42), (0, -.05, 2.24), (0, -.03, 2.05), (0, -.03, 1.95)],
     [(.2, 12, 180, .13, .08, 0, 0), (.29, 13, 180, .15, .09, 0, 0), (.38, 14, 180, .17, .1, 0, 0), (.47, 15, 180, .2, .11, 1, 0),
      (.56, 16, 180, .22, .125, 1, 0), (.64, 17, 180, .22, .14, 1, 3), (.71, 17, 180, .16, .15, 1, 3)],
     lambda p, n: bands(TURQ, .3, ICE, .6, WHITE) if n.y < 0 else bands(TEAL, .45, TURQ, .75, ICE) if n.y < .35 else bands(NIGHT, .5, EMERALD, .8, TEAL),
     bones=['chest', 'neck1', 'neck2', 'neck3', 'head'], lift=.26, seed=2, shape='long', keep=lambda p, n: abs(p.x) < .4)
for q, e in ((1, '.L'), (-1, '.R')):
    f = A3(q, 1, 1)
    coat([(q * .22, .14, 1.42), (HIP1 + A3(.03, -.04, -.04)) * f, (KNEE + A3(-.01, .1, 0)) * f, (lerp(KNEE, HOCK, .6) + A3(0, .03, 0)) * f, (HOCK + A3(0, 0, .06)) * f],
         [(.08, 12, 180, .2, .14, 1, 0), (.19, 13, 180, .2, .145, 1, 3), (.3, 14, 180, .2, .145, 1, 3), (.41, 14, 180, .2, .14, 1, 3), (.52, 13, 180, .19, .13, 1, 0),
          (.63, 12, 180, .18, .12, 0, 0), (.74, 10, 180, .18, .1, 0, 0), (.85, 9, 180, .17, .085, 0, 0)],
         lambda p, n: bands(TURQ, .62, ICE) if n.y < -.25 else bands(TEAL, .62, TURQ) if n.y < .3 else bands(NIGHT, .55, EMERALD, .85, TEAL),
         bones=['hips', 'leg1' + e, 'leg2' + e], power=4, seed=3, lift=.2, keep=lambda p, n, q=q: p.x * q > .07)
tuft(HOCK + A3(0, .03, .1), (0, .25, -1), 9, .2, .55, 'leg2.L', TURQ, ICE, seed=1)
for q in (1, -1):
    f = A3(q, 1, 1)
    coat([A3(.24, .1, 1.96) * f, S * f + A3(q * .1, 0, 0), E * f], [(.1, 9, 180, .2, .15, 0, 0), (.3, 9, 180, .2, .15, 0, 0), (.5, 8, 180, .19, .14, 0, 0), (.7, 7, 180, .18, .13, 0, 0)],
         lambda p, n: bands(TEAL, .5, TURQ, .85, ICE) if n.y < 0 else bands(NIGHT, .45, EMERALD, .78, TURQ), bones=['chest', 'arm1.L' if q > 0 else 'arm1.R'], seed=8, lift=.2)
tally('neck, thighs')

# ---------------------------------------------------------------- wings
for i, (p, a, l) in enumerate(PRIM):
    b, y, d = f'prim{i + 1}.L', -.012 * (i - 4), ray(a)
    g = feather(l, .275, 'blade', bands(EMERALD, .34, TEAL, .56, TURQ, .8, WHITE), ridge=.022, sweep=-.06, curve=.02, curl=.05, twist=8,
                nicks=[(.47 + .02 * (i % 3), 1, .34), (.68 + .015 * (i % 4), 1 if i % 3 else -1, .42)],
                shaft='#c8fff0', tone=1.04 - .03 * (i % 3))
    m.add(g.rot(0, 0, 7).aim(p + A3(0, y, 0), d), b, mirror=True)
    for s_, c in ((-1, bands(TEAL, .7, TURQ, .9, ICE)), (1, bands(NIGHT, .45, EMERALD, .8, TURQ))):
        for ln, of, wd in ((.5, .035, .21), (.3, .062, .18)):
            g = feather(l * ln, wd, 'point', c, ridge=.018, flat=True, shaft=TURQ if s_ < 0 else TEAL, barbs=4 if ln > .4 else 0, tone=RND.uniform(.88, 1.1),
                        curl=-.05, nicks=wear(1, .5, .7) if i % 2 else ())
            m.add(g.rot(0, 0, 7).aim(p + A3(0, y + s_ * of, .015), d + A3(0, -s_ * .03, 0), (0, s_, 0)), b, mirror=True)
for i, (p, a, l) in enumerate(SECO):
    b, y, d = f'sec{i // 2 + 1}.L', -.012 * (i - 4), ray(a)
    g = feather(l, .27, 'notch', bands(EMERALD, .4, TEAL, .68, TURQ, .88, WHITE), ridge=.022, sweep=-.03, curve=.02, curl=.04, twist=6,
                nicks=[(.52 + .03 * (i % 3), 1, .32), (.7, -1 if i % 2 else 1, .3)], shaft='#c8fff0', tone=1.04 - .03 * (i % 3))
    m.add(g.rot(0, 0, 7).aim(p + A3(0, y, 0), d), b, mirror=True)
    for s_, c in ((-1, bands(TEAL, .7, TURQ, .9, ICE)), (1, bands(NIGHT, .45, EMERALD, .8, TURQ))):
        for ln, of, wd in ((.58, .045, .23), (.4, .07, .2)):
            g = feather(l * ln, wd, 'point', c, ridge=.018, flat=True, shaft=TURQ if s_ < 0 else TEAL, barbs=4 if ln > .5 else 0, tone=RND.uniform(.88, 1.1),
                        curl=-.05, nicks=wear(1, .5, .7) if i % 2 else ())
            m.add(g.rot(0, 0, 7).aim(p + A3(0, y + s_ * of, .02), d + A3(0, -s_ * .03, 0), (0, s_, 0)), b, mirror=True)
for i in range(5):
    p = lerp(S, E, .1 + .21 * i) + A3(0, 0, -.02)
    g = feather(.6 + .04 * i, .24, 'notch', bands(NIGHT, .5, EMERALD, .8, TEAL), ridge=.022, curve=.03, nicks=wear(1), shaft=TURQ)
    m.add(g.rot(0, 0, 7).aim(p + A3(0, -.01 * i, 0), ray(-110 + 2 * i)), 'ter.L', mirror=True)
# Small coverts over the arm, front and back, each on the bone it sits on.
ARM = spline([S, E, W, T], 10)
for row, (n, drop, l, w, off) in enumerate([(15, .06, .24, .15, .07), (15, .0, .2, .14, .085), (14, -.05, .17, .14, .1)]):
    for i in range(n):
        x = (.3 + 2.66 * (i + .5 * (row % 2)) / (n - .5)) * 10
        k = min(int(x), len(ARM) - 2)
        p = lerp(ARM[k], ARM[k + 1], x - k)
        b = ['arm1.L', 'arm2.L', 'arm3.L'][min(int(x / 10), 2)]
        a = np.interp(x, [3, 10, 20, 27, 30], [-104, -103, -88, -45, -22])
        for s_, c in ((-1, bands(TURQ, .62, ICE)), (1, bands(EMERALD, .6, TURQ))):
            g = feather(l * RND.uniform(.9, 1.12), w, 'scale', c, ridge=.018, flat=True, shaft=WHITE if s_ < 0 else TURQ, tone=RND.uniform(.88, 1.08), twist=RND.uniform(-10, 10))
            m.add(g.aim(p + A3(0, s_ * off * .7, .04 - drop), ray(a + RND.uniform(-5, 5)) + A3(0, s_ * .06, 0), (0, s_, 0)), b, mirror=True)
arm = tube([S, E, W, T, T + A3(.1, -.01, -.04)], [.12, .09, .068, .035, .01], sides=8, res=3).paint(TEAL)
arm.tint(NIGHT, lambda v, n: smoothstep(n[:, 1], -.2, .5))
m.add(arm, bones=['arm1.L', 'arm2.L', 'arm3.L'], power=6, mirror=True)
for i in range(11):                          # marginal feathers along the leading edge
    x = 9.5 + 1.9 * i
    k = min(int(x), len(ARM) - 2)
    p, d = lerp(ARM[k], ARM[k + 1], x - k), ARM[k + 1] - ARM[k]
    b = ['arm1.L', 'arm2.L', 'arm3.L'][min(int(x / 10), 2)]
    m.add(feather(.17, .11, 'scale', bands(EMERALD, .55, TEAL), ridge=.018, flat=True, tone=RND.uniform(.85, 1.1), shaft=TURQ)
          .aim(p + A3(0, 0, .065), d / np.linalg.norm(d) + A3(0, 0, -.1), (0, 0, 1)), b, mirror=True)
tuft(S + A3(.06, .1, -.08), (.3, .5, -1), 7, .22, .6, 'arm1.L', TEAL, TURQ, seed=2)
tuft(E + A3(0, -.05, -.05), (0, -.3, -1), 6, .16, .5, 'arm2.L', ICE, WHITE, seed=3)
# Gold feather-lames on the forearm and a wrist guard with a hooked spur.
for i, t in enumerate((.08, .36, .64)):
    q, d = lerp(E, W, t) + A3(0, -.095, .05), W - E
    m.add(gplume(.36 - .03 * i, .19, GOLD0, GOLD2, nicks=wear(1, .4, .6, (.2, .3))).aim(q, d + A3(0, -.02, .02), (0, -1, .15)), 'arm2.L', mirror=True)
    m.add(stud(q + d * .05 + A3(0, -.045, .025), (0, -1, .55), .018), 'arm2.L', mirror=True)
wg = gplate([(-.08, -.1), (.08, -.1), (.1, .03), (0, .16), (-.1, .03)], .025, .05, studs=5, inlay=[swirl(0, -.01, .035)])
wg.aim(W + A3(.0, -.085, .06), (.35, 0, 1), (0, -1, .3)).add('arm3.L', mirror=True)
spur = tube([W + A3(-.02, 0, .05), W + A3(.05, -.05, .2), W + A3(.2, -.1, .33)], [.06, .045, 0], sides=10, res=6, sharp=30,
            section=[(math.cos(a) * (1 + .14 * (i % 2)), math.sin(a) * (1 + .14 * (i % 2))) for i, a in enumerate(np.linspace(0, 2 * np.pi, 10, endpoint=False))])
m.add(gold(spur, GOLD1, '#fff0a8'), 'arm3.L', mirror=True)
m.add(gold(ring(.066, .014, 14, 5), GOLD0, GOLD2, 'x').aim(W + A3(0, -.01, .08), (.35, -.25, 1)), 'arm3.L', mirror=True)
tally('wings')

# ---------------------------------------------------------------- tail and hip plumes
TCOL = bands(NIGHT, .4, EMERALD, .62, TEAL, .8, TURQ, .93, WHITE)
for i in range(7):                           # short central fan, stepped like roof tiles
    k = i - 3
    path = [A3(.035 * k, .44, 1.08 - .018 * abs(k)), A3(.13 * k, .82 - .02 * abs(k), .9 - .035 * abs(k)), A3(.24 * k, 1.2 - .03 * abs(k), .72 - .03 * abs(k)),
            A3(.31 * k, 1.42 - .03 * abs(k), .68 - .02 * abs(k))]
    g = feather(arclen(path), .27, 'notch', TCOL, ridge=.022, nicks=wear(3), shaft='#c8fff0', rows=6, tone=1.03 - .04 * (i % 2))
    m.add(along(g, path, (.28 * k, .35, 1)), bones=['tail', 'tm1', 'tm2'], power=5)
for j, (off, wd, el, eye) in enumerate(((0, .3, 0, .075), (.55, .26, .12, .06))):      # the fork: two long eyed feathers a side
    q = 1 - off * .42
    path = [TAIL[0] + A3(-.02, 0, .03 * j), TAIL[1] * [q, .97, 1] + A3(0, 0, .02 + el * .4), TAIL[2] * [q, .95, 1] + A3(0, 0, el * .6),
            TAIL[3] * [q, .92, 1] + A3(0, 0, el * .5), TAIL[3] * [q, 1, 1] + A3(.2 * q, .34 - .2 * off, .26)]
    L_ = arclen(path)
    g = feather(L_, wd, 'plume', bands(NIGHT, .3, EMERALD, .5, TEAL, .66, TURQ, .93, WHITE), ridge=.022, shaft='#d9ffef', rows=12,
                nicks=[(.36, 1, .5), (.45, -1, .5), (.55, 1, .4), (.62, -1, .4)], eye=(.8, eye))
    m.add(along(g, path, (-.55, .25, 1)), bones=['tl1.L', 'tl2.L', 'tl3.L'], power=6, mirror=True)
tuft((0, .5, 1.0), (0, .6, -1), 10, .24, .5, 'tail', ICE, WHITE, mirror=False, seed=4)
path = PLUME + [A3(1.6, 1.56, 1.2)]
g = feather(arclen(path), .27, 'plume', bands(EMERALD, .3, TEAL, .6, TURQ, .93, WHITE), ridge=.02, shaft='#d9ffef', rows=11,
            nicks=[(.4, 1, .5), (.5, -1, .5), (.6, 1, .4)], eye=(.8, .062))
m.add(along(g, path, (-.6, -.3, .8)), bones=['pl1.L', 'pl2.L', 'pl3.L'], power=6, mirror=True)
for i, (a, e, l) in enumerate([(8, 2, .82), (22, -13, .78), (36, -28, .7), (50, -42, .6), (64, -55, .5)]):      # small hip wing
    d = A3(cos(a) * .75, sin(a) + .3, sin(e))
    g = feather(l, .21, 'blade', bands(EMERALD, .35, TEAL, .6, TURQ, .82, WHITE), ridge=.02, curve=-.03, curl=-.05, shaft='#c8fff0',
                nicks=[(.5, 1, .4), (.68, -1 if i % 2 else 1, .4)])
    m.add(g.aim(PLUME[0] + A3(.02, .02, -.02 - .03 * i), d, (.6, -.6, .5)), 'pl1.L', mirror=True)
    g = feather(l * .45, .16, 'point', bands(TEAL, .6, TURQ), ridge=.018, flat=True, shaft=WHITE, barbs=3)
    m.add(g.aim(PLUME[0] + A3(.02, .0, .0 - .03 * i), d + A3(0, -.02, .02), (.6, -.6, .5)), 'pl1.L', mirror=True)
tally('tail, plumes')

# ---------------------------------------------------------------- legs
shin = tube([HOCK + A3(0, 0, .08), HOCK, lerp(HOCK, ANK, .5), ANK], [.075, .095, .072, .092], sides=12, res=5)
m.add(shin.grad(SCALE0, SCALE1, lo=.05, hi=.7).use('bone').surface('scales', .8), bones=['leg2.L', 'leg3.L', 'foot.L'], power=6, mirror=True)
m.add(ball((.115, .115, .08), 16, 9).move(*(ANK + A3(0, -.01, -.025))).grad(SCALE0, SCALE1, lo=.02, hi=.14).use('bone').surface('scales', .8), 'foot.L', mirror=True)
SCUTE = [(-.5, -.5), (.5, -.5), (.55, .2), (0, .6), (-.55, .2)]
scute = lambda w, l, b=.02: plate([(x * w, z * l) for x, z in SCUTE], thick=.014, bulge=b, rings=1).grad(SCALE1, SCALE2).use('bone')
gdir = HOCK - ANK
for i in range(7):                           # scutes down the back of the shank, small scales on its sides
    t = .08 + .125 * i
    q = lerp(HOCK, ANK, t)
    m.add(scute(.13, .13, .03).aim(q + A3(0, .078, .03), gdir + A3(0, .06, 0), (0, 1, .4)), 'leg3.L', mirror=True)
    for sd in (1, -1):
        for a in (62,):
            m.add(scute(.085, .1, .014).aim(q + A3(sd * sin(a) * .078, cos(a) * .078, .0 if a > 60 else .03), gdir, (sd * sin(a), cos(a), .2)), 'leg3.L', mirror=True)
m.add(scute(.17, .19, .045).aim(HOCK + A3(0, .085, .02), (0, -.3, 1), (0, 1, .1)), 'leg3.L', mirror=True)        # heel plate


def star(n, k):
    """Ridged cross-section."""
    return [(math.cos(a) * (1 + (k if i % 2 else 0)), math.sin(a) * (1 + (k if i % 2 else 0))) for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False))]


for a, l, b in TOES:
    d, up = A3(sin(a), -cos(a), 0), A3(0, 0, 1)
    root = ANK + d * .05 + A3(0, 0, -.045)
    p = [root, root + d * l * .26 + up * .04, root + d * l * .5 + up * .02, root + d * l * .76 + up * .03, root + d * l + up * .012]
    m.add(tube(p, [.066, .072, .056, .062, .05], sides=8, res=3).grad(SCALE0, SCALE1, lo=0, hi=.15).use('bone').surface('scales', .7), b, mirror=True)
    n = 6 if l > .2 else 4
    for i in range(n):                       # overlapping scutes along the top, pads below the joints
        t = .16 + .84 * i / n
        q = lerp(p[0], p[-1], t) + up * (.078 - .024 * t + .012 * math.sin(t * 12.5))
        m.add(scute(.115 - .03 * t, l * .27, .02).aim(q, d + up * .2, up), b, mirror=True)
    for t in (.26, .76):
        m.add(ball((.05, .05, .026), 8, 4).move(*(root + d * l * t - up * .032)).paint('#c9702a').use('skin').surface('leather'), b, mirror=True)
    e = p[-1]
    tp = [e - d * .03 + up * .015, e + d * .1 + up * .07, e + d * .23 + up * .035, e + d * .28 - up * .06]
    m.add(gold(tube(tp, [.052, .058, .038, 0], sides=10, res=3, section=star(10, .14), sharp=20), GOLD1, '#fff0a8').surface('growth'), b, mirror=True)
    cf = tube([e - d * .035 + up * .01, e + d * .02 + up * .035, e + d * .045 + up * .05], [.064, .07, .06], sides=10, res=1, cap='flat', sharp=30)
    m.add(cf.paint(SCALE0).use('bone'), b, mirror=True)
    for i in range(3):                       # scratches on the talon
        q, sv = lerp(tp[1], tp[2], .15 + .3 * i) + up * .052, np.cross(d, up)
        m.add(strip([q + sv * .03 - up * .02, q, q - sv * .035 - up * .025], [up + sv * .5, up, up - sv * .6], .01, .006, taper=True).paint('#7a4a10').use('bone'), b, mirror=True)

# Greave: engraved shin plate with a winged crest, straps and a gem.
gface = A3(0, -1, -.35)
gpos = lerp(ANK, HOCK, .5) + A3(0, -.065, -.02)
GO = [(-.06, -.2), (.06, -.2), (.105, -.08), (.115, .05), (.095, .18), (0, .37), (-.095, .18), (-.115, .05), (-.105, -.08)]
wingline = lambda q, x, z, l, a: [(q * (x + l * k * cos(a)), z + l * k * sin(a) - .03 * math.sin(math.pi * k)) for k in np.linspace(0, 1, 6)]
gr = gplate(GO, .025, .055, .8, studs=11, w=.009, r=.009, lines=[wingline(q, .012, -.02 - .035 * i, .07, 68 - 14 * i) for q in (1, -1) for i in range(4)] + [[(0, .1), (0, .24)]],
            inlay=[swirl(q * .032, -.12, .024, 1.1, 1.5, q) for q in (1, -1)])
gr.extend(jewel(.03, 4).move(0, -.09, .06))
gr.extend([gplume(l, .09, curve=-.2, barbs=3).rot(0, q * a, 0).move(q * .08, .01, z) for q in (1, -1) for l, a, z in ((.36, 20, .08), (.28, 36, .0), (.2, 52, -.07))])
for g in gr:
    if g.mat == 'metal' or g.mat == 'cloth' or g.mat.startswith('glow'):
        g.bend_z(.14)
gr.aim(gpos, gdir, gface).add('leg3.L', mirror=True)
for t, r in ((.3, .088), (.72, .086)):       # straps and buckles
    q = lerp(ANK, HOCK, t)
    st = ring(1, .02, 18, 4, section=[(-.05, -.024), (.12, -.024), (.12, .024), (-.05, .024)])
    st.v[:, :2] *= r + .004
    m.add(st.paint('#5b2f1a').use('cloth').surface('leather').aim(q + A3(0, .005, 0), gdir), 'leg3.L', mirror=True)
    m.add(gold(ring(.026, .007, 8, 4).scale(1, 1.25, 1).rot(90, 0, 90)).move(*(q + A3(r + .022, .03, 0))), 'leg3.L', mirror=True)
m.add(rope(.1, .1, 0, 0, .022, 8, seg=32).aim(ANK + A3(0, .01, .06), gdir), 'leg3.L', mirror=True)
tally('legs')

# ---------------------------------------------------------------- head, in head units, then scaled
H = lambda g: g.scale(HS).move(*HEAD)
hbox = [ball((.135, .19, .12)).move(0, -.08, .14), ball((.095, .14, .08)).move(0, -.21, .115), ball((.12, .17, .115)).move(0, .05, .1)]
for q in (1, -1):
    hbox += [ball((.045, .1, .035)).rot(12, 0, 0).move(q * .078, -.17, .205), ball((.05, .1, .045)).move(q * .072, -.14, .06), ball((.03, .05, .03)).move(q * .1, -.1, .1)]
skull = fuse(hbox, voxel=.016, tris=2000)
de = np.minimum(np.linalg.norm(skull.v - EYE * [1, 1, 1] - A3(.03, -.01, 0), axis=1), np.linalg.norm(skull.v - EYE * [-1, 1, 1] - A3(-.03, -.01, 0), axis=1))
skull.v -= skull.normals() * (.022 * smoothstep(.062 - de, 0, .03))[:, None]
skull.paint(WHITE).tint('#07201f', smoothstep(.066 - de, 0, .014))
skull.tint(EMERALD, lambda v, n: smoothstep(v[:, 1], .02, .08))
skull.tint('#0a3a34', lambda v, n: smoothstep(-v[:, 1], .2, .23) * smoothstep(v[:, 2], .09, .11))
stree = tree_of(skull)
m.add(H(skull), 'head')


def face_col(p, n):
    if abs(p.z - .15 - .12 * (p.y + .2)) < .032 and p.y > -.19 and abs(p.x) > .05:
        return bands(NIGHT, .6, EMERALD)       # dark stripe behind the eye
    if p.z > .2:
        return bands(TEAL, .5, TURQ, .8, ICE)
    return bands(ICE, .55, WHITE)


far_eye = lambda p, n: (Vector((abs(p.x), p.y, p.z)) - Vector(EYE + A3(.03, 0, 0))).length > .056
coat([(0, -.24, .125), (0, -.1, .125), (0, .06, .115), (0, .16, .1)],
     [(.04, 13, 150, .07, .046, 0, 0), (.16, 15, 155, .08, .05, 0, 0), (.28, 16, 160, .09, .056, 1, 0), (.41, 16, 165, .105, .062, 1, 0), (.55, 16, 170, .12, .07, 1, 0),
      (.69, 15, 170, .14, .08, 1, 0), (.84, 14, 170, .16, .09, 1, 0)],
     face_col, bones=['head'], keep=far_eye, lift=.2, seed=9, tree=stree, post=H, shape='point', ridge=.01)
skull_back = [(az, el) for el, n in ((62, 4), (38, 6), (14, 7), (-10, 6)) for az in np.linspace(-62, 62, n)]
for az, el in skull_back:
    h = surf((0, .06, .11), (sin(az) * cos(el), cos(az) * cos(el), sin(el)), .4, stree)
    if h is not None:
        tan = Vector((0, .5, -1)) - h[1] * h[1].dot(Vector((0, .5, -1)))
        m.add(H(feather(.13, .085, 'point', bands(EMERALD, .5, TEAL, .85, TURQ), ridge=.012, flat=True, tone=RND.uniform(.88, 1.08))
                .aim(h[0] - h[1] * .004, tan.normalized() + h[1] * .25, h[1])), 'head')
for i in range(7):                           # beard under the jaw
    k = i - 3
    m.add(H(feather(.15 - .012 * abs(k), .05, 'long', bands(ICE, .6, WHITE), ridge=.012, flat=True, curl=.1, shaft=WHITE)
            .aim((.018 * k, -.13 + .012 * abs(k), .005), (.12 * k, .25, -1), (.1 * k, -1, -.2))), 'jaw')
# Beak. The section has a keel on top and a sharp lip.
BSEC = [(-1, -.52), (-.97, -.2), (-.86, .2), (-.6, .62), (-.24, .93), (0, 1.08), (.24, .93), (.6, .62), (.86, .2), (.97, -.2), (1, -.52), (.55, -.4), (-.55, -.4)]
BK = [(0, -.21, .125), (0, -.3, .132), (0, -.38, .122), (0, -.45, .082), (0, -.488, .012), (0, -.476, -.068)]
beak = tube(BK, [(.08, .076), (.068, .07), (.055, .06), (.039, .046), (.021, .028), (0, 0)], section=BSEC, res=5, sharp=28)
beak.grad('#ffc62e', '#6a2c10', 'z', lo=.075, hi=-.05)
btree = tree_of(beak)
m.add(H(beak.use('bone').surface('growth', .8)), 'head')


def on_beak(pts, w, c, tree=btree, lift=.0025, taper=True, bone='head', mat='bone', q=1):
    """Line on the side of the beak through [(y, z)...], seen from the side."""
    P, N = [], []
    for y, z in spline(pts, 4):
        h = tree.ray_cast(Vector((q * .5, y, z)), Vector((-q, 0, 0)))
        if h[0] is not None:
            P.append(h[0])
            N.append(h[1] if h[1].x * q > 0 else -h[1])
    if len(P) > 1:
        m.add(H(strip(P, N, w, lift, taper=taper).paint(c).use(mat)), bone)


for q in (1, -1):
    on_beak([(-.24, .096), (-.32, .098), (-.39, .08), (-.44, .04), (-.465, -.01)], .011, '#b5560f', q=q)      # cutting edge
    on_beak([(-.26, .108), (-.33, .11), (-.4, .092), (-.45, .05)], .006, '#ffeaa0', q=q)
    for i in range(4):                       # growth lines
        y = -.335 - .032 * i
        on_beak([(y, .165 - .018 * i ** 1.3), (y - .012, .135 - .02 * i), (y - .004, .104 - .016 * i)], .005, '#c47a14', q=q)
    on_beak([(-.294, .16), (-.312, .15), (-.33, .152)], .02, '#2a0d04', q=q)                                   # nostril
    m.add(H(tube([(q * .052, -.287, .172), (q * .056, -.31, .176), (q * .05, -.336, .168)], [.004, .009, .004], sides=5, res=3).paint(GOLD2).use('bone')), 'head')
cere = tube([(0, -.195, .127), (0, -.25, .137), (0, -.275, .136)], [(.098, .092), (.09, .086), (.08, .078)], section=BSEC, res=3, sharp=28)
m.add(H(gold(cere, GOLD0, GOLD2)), 'head')
ctree = tree_of(cere)
for q in (1, -1):
    on_beak([(-.262, .19), (-.268, .14), (-.26, .1)], .007, ETCH, ctree, q=q, mat='cloth')
    for z in (.105, .138, .168):
        h = ctree.ray_cast(Vector((q * .5, -.235, z)), Vector((-q, 0, 0)))
        if h[0] is not None:
            m.add(H(stud(h[0], h[1] if h[1].x * q > 0 else -h[1], .009)), 'head')
    m.add(H(tube([(q * .078, -.235, .098), (q * .092, -.17, .062), (q * .088, -.12, .038), (q * .078, -.17, .02), (q * .066, -.23, .024)], [.004, .012, .014, .012, .004], sides=6, res=3)
            .paint('#e06a2a')), 'head')      # gape flange, the soft corner of the mouth
m.add(H(ball((.062, .12, .02), 12, 6).move(0, -.24, .085).paint('#7a1524')), 'head')                           # palate
low = tube([(0, -.11, .02), (0, -.2, .016), (0, -.3, .022), (0, -.4, .04)], [(.07, .032), (.064, .036), (.044, .034), (.008, .008)], res=5, sharp=28,
           section=[(-1, .55), (-.92, .1), (-.6, -.55), (0, -1), (.6, -.55), (.92, .1), (1, .55), (.8, .5), (-.8, .5)])
ltree = tree_of(low)
m.add(H(low.grad('#ffc62e', '#b3560f', 'y', lo=-.4, hi=-.13).use('bone')), 'jaw')
for q in (1, -1):
    on_beak([(-.2, .024), (-.3, .03), (-.37, .038)], .008, '#ffeaa0', ltree, q=q, bone='jaw')
m.add(H(ball((.054, .13, .016), 12, 6).move(0, -.22, .034).paint('#8e1a2b')), 'jaw')
ton = tube([(0, -.13, .045), (0, -.22, .056), (0, -.31, .058), (0, -.355, .064)], [(.03, .014), (.034, .014), (.022, .01), (0, 0)], sides=8, res=4).paint('#ff6f7d')
ton.tint('#b52c48', lambda v, n: (np.abs(v[:, 0]) < .009) * (n[:, 2] > .3) * 1.)
m.add(H(ton), 'tongue')
# Eyes: ball with iris rings, slit pupil and spark, deep in the socket, with lids and wrinkles.
for q, e in ((1, '.L'), (-1, '.R')):
    C, n = EYE * [q, 1, 1], A3(q * .76, -.64, .04)
    n = n / np.linalg.norm(n)
    a = np.array([0, 10, 20, 31, 42, 52, 70, 95, 130, 180])
    eb = lathe([(.046 * sin(x) if 0 < x < 180 else 0, .046 * cos(x)) for x in a], 16, sharp=180)
    lat = np.degrees(np.arccos(np.clip(eb.v[:, 2] / .046, -1, 1)))
    for lo_, c in ((0, '#ffffe0'), (15, '#f6ff6a'), (32, LIME), (45, '#1c7a34'), (56, '#052017'), (66, '#04110f')):
        eb.tint(c, (lat > lo_) * 1.)
    eb.aim(C, n)
    m.add(H(eb.use('glow:' + LIME)), 'head')
    m.add(H(ball((.0065, .006, .026), 8, 6).aim(C + n * .0455, (0, 0, 1), n).paint('#03140c').use('glow:#000000')), 'head')
    m.add(H(ball(.0055, 6, 4).move(*(C + n * .046 + A3(0, -.012, .014))).paint('#ffffff').use('glow:#ffffff')), 'head')
    for up_, th, r, c, bn in ((A3(q * .1, -.42, 1), .5, .051, '#0d5a4c', 'lid' + e), (A3(q * .1, .3, -1), .6, .0505, '#c97b2a', 'head')):
        sh = ball(r, 18, 14)
        u = up_ / np.linalg.norm(up_)
        fc = np.array([sh.v[list(f)].mean(0) for f in sh.f])
        sh.f = [f for f, k in zip(sh.f, fc @ u / r > th) if k]
        rim = smoothstep(th + .2 - sh.v @ u / r, 0, .12)
        m.add(H(sh.paint(c).tint(GOLD2 if bn != 'head' else '#5a2a10', rim).move(*C)), bn)
    for i in range(3):                       # crow's feet
        P = [EYE * [q, 1, 1] + A3(q * (.036 - .006 * k), .052 + .02 * k, .012 - .022 * i + (.006 - .008 * i) * k) for k in range(4)]
        hits = [surf((0, p_[1], .12), (p_[0], 0, p_[2] - .12), .4, stree) for p_ in P]
        if all(hits):
            m.add(H(strip([h[0] for h in hits], [h[1] for h in hits], .007, .004, taper=True).paint('#0c2f2c')), 'head')
# Brow mask: heavy ridges that sweep into horns, engraved and riveted.
DIA = [(1, 0), (.55, .75), (0, 1), (-.7, .6), (-1, 0), (0, -.8)]
BR = [(.012, -.32, .18), (.08, -.285, .208), (.148, -.18, .256), (.19, -.0, .33), (.262, .22, .45)]
brow = tube(BR, [(.03, .034), (.046, .038), (.047, .043), (.034, .042), (0, 0)], section=DIA, res=6, sharp=30)
m.add(H(gold(brow, GOLD1, GOLD2, 'y')), 'head', mirror=True)
brow2 = tube([A3(*p) + A3(-.012, .02, .032) for p in BR[:-1]] + [A3(.2, .13, .42)], [(.018, .02), (.03, .026), (.032, .03), (.022, .026), (0, 0)], section=DIA, res=5, sharp=30)
m.add(H(gold(brow2, GOLD0, GOLD1, 'y')), 'head', mirror=True)
ringv = lambda i, j, u_: lerp(brow.v[(3 + i) * 6 + j % 6], brow.v[(3 + i) * 6 + (j + 1) % 6], u_)
axis = HEAD + spline(BR, 6) * HS          # the brow is already in its place on the head
for j, u_, w, c, mt in ((0, .5, .008, ETCH, 'cloth'), (1, .5, .006, '#fff6c8', 'metal'), (5, .5, .007, ETCH, 'cloth'), (3, .5, .007, ETCH, 'cloth')):      # lines along the ridge
    P = [ringv(i, j, u_) for i in range(3, 21)]
    m.add(strip(P, [p - a_ for p, a_ in zip(P, axis[3:21])], w * HS, .003, taper=True).paint(c).use(mt), 'head', mirror=True)
for i in range(4, 20, 2):                    # chevrons and rivets
    for j in (0, 5):
        P = [ringv(i, j, .2), ringv(i + 1, j, .5), ringv(i, j, .8)]
        m.add(strip(P, [p - axis[i] for p in P], .007, .004).paint(ETCH).use('cloth'), 'head', mirror=True)
    if i % 4 == 0:
        p = ringv(i, 0, 0)
        m.add(stud(p, p - axis[i], .01), 'head', mirror=True)
fore = gplate([(0, -.16), (.045, -.07), (.082, .07), (.05, .15), (0, .23), (-.05, .15), (-.082, .07), (-.045, -.07)], .02, .03, .74, w=.006, r=.007, studs=7,
              inlay=[swirl(q * .026, .11, .016, 1.1, 1.5, q, 9) for q in (1, -1)])
fore.extend(jewel(.027, 5).move(0, -.034, .02))
fore.extend(jewel(.013, 3, seg=6).move(0, -.03, -.075))
H(fore.aim((0, -.21, .238), (0, .82, .42), (0, -.42, .85))).add('head')
for l, w, d, z in ((.28, .1, (.2, 1, .02), .062), (.22, .08, (.24, 1, -.3), .038)):         # cheek guards
    m.add(H(gplume(l, w, GOLD1, barbs=5).aim((.1, -.24, z), d, (1, -.25, -.1))), 'head', mirror=True)
H(jewel(.02, 4, seg=6).aim((.122, -.215, .058), (0, 0, 1), (1, -.35, -.1))).add('head', mirror=True)


def bolt(l, w):
    """Lightning-shaped blade growing along +Z."""
    o = [(-.3, 0), (-.24, .3), (-.62, .27), (-.34, .6), (-.62, .57), (.1, 1), (.05, .62), (.36, .65), (.2, .32), (.6, .35), (.34, 0)]
    return [(x * w, z * l) for x, z in o]


CRESTS = [((.03, .0, .22), .74, .25, (.2, .9, .42), (.8, -.42, .3), ['crest1', 'crest2']), ((.05, .02, .2), .62, .21, (.36, .86, .46), (.8, -.45, .35), ['crestS.L']),
          ((.075, .04, .17), .54, .19, (.6, .8, .26), (.6, -.5, .6), ['crestS.L']), ((.09, .05, .14), .42, .16, (.74, .7, .02), (.5, -.5, .7), ['crestS.L']),
          ((.09, .06, .1), .3, .12, (.72, .72, -.2), (.6, -.4, .6), ['crestS.L'])]
for p, l, w, d, fc, bn in CRESTS:
    kw = dict(bones=bn, power=4) if len(bn) > 1 else dict(bone=bn[0])
    for th, sc, sl, c0, c1, mat in ((.022, 1, 1, NIGHT, TURQ, 'skin'), (.032, .66, .86, '#0b4a2c', '#0b4a2c', 'skin'), (.04, .42, .76, LIME, '#f0ffe0', 'glow:' + LIME)):
        g = extrude(bolt(l * sl, w * sc), th, bevel=.004 if sc == 1 else 0)
        if sc != 1:
            g.move(0, 0, l * (.05 if sc > .5 else .09))
        g.grad(c0, c1).use(mat).surface('feather')
        if sc == 1:
            g.tint(WHITE, smoothstep(g.v[:, 2], l * .8, l))
        g.v[:, 0] += .22 * g.v[:, 2] ** 2 / l
        m.add(H(g.aim(p, d, fc)), mirror=True, **kw)
    gold_clasp = tube([A3(*p) - A3(*d) * .02, A3(*p) + A3(*d) * .045], [(w * .3, .026), (w * .36, .03)], sides=8, res=1, cap='flat', up=fc, sharp=30)
    m.add(H(gold(gold_clasp, GOLD0, GOLD2, 'y')), 'crest1' if len(bn) > 1 else bn[0], mirror=True)
for i in range(7):                           # soft feathers at the root of the crest
    a = (i - 3) * 24
    m.add(H(feather(.2, .07, 'point', bands(EMERALD, .5, TEAL, .8, TURQ), ridge=.014, flat=True, shaft=ICE, curl=-.1)
            .aim((.07 * sin(a), -.02, .2 + .04 * cos(a)), (sin(a) * .5, 1, .35 * cos(a)), (sin(a), -.3, cos(a)))), 'head')
tally('head')

# ---------------------------------------------------------------- collar, pauldrons, belt, charms, ribbons
CY0 = -.05
for k, (n, l, w, r, z, half) in enumerate(((15, .24, .18, .43, 2.0, 180), (14, .17, .15, .415, 2.045, 168))):
    for i in range(n):
        a = -half + 2 * half * (i + .5) / n
        p = A3(sin(a) * r, CY0 - cos(a) * r, z + .05 * (1 - cos(a)) / 2)
        h = surf((0, CY0, p[2] - .04), (sin(a), -cos(a), 0))              # sit on the breast, never under it
        r_ = math.hypot(h[0].x, h[0].y - CY0) + .035 if h is not None and abs(h[0].x) < .45 else 0
        p[:2] = [sin(a) * max(r, r_), CY0 - cos(a) * max(r, r_)]
        nn = A3(sin(a), -cos(a), .5)
        m.add(gplume(l, w, GOLD0 if k == 0 else GOLD1, GOLD2, flat=True, barbs=3).aim(p - nn * .03, A3(sin(a) * .42, -cos(a) * .42, -1), nn), 'chest')
        m.add(stud(p + nn * .012 + A3(sin(a), -cos(a), 0) * .014 - A3(0, 0, .03), nn, .013), 'chest')
m.add(rope(.385, .385, CY0, 2.1, .032, 30, -.03), 'chest')
m.add(rope(.355, .355, CY0, 2.14, .02, 40, -.03, 42), 'chest')
CP, CU, CF = A3(0, -.53, 1.95), A3(0, .22, 1), A3(0, -1, .22)
cen = gplate([(-.12, .15), (0, .21), (.12, .15), (.18, .05), (.17, -.07), (.08, -.21), (0, -.38), (-.08, -.21), (-.17, -.07), (-.18, .05)], .03, .05, .8, studs=14, w=.009,
             lines=[[(0, -.2), (0, -.29)]], inlay=[swirl(q * .05, -.165, .028, 1.2, 1.2, q) for q in (1, -1)])
cen.extend(jewel(.085, 8, '#04703a', '#7dff70', 10).move(0, -.07, .02))
sw = [(.055 * (1 - t) * cos(620 * t), .055 * (1 - t) * sin(620 * t)) for t in np.linspace(0, .86, 12)]
sw = tube([(x, -.122, .02 + z) for x, z in sw], np.interp(np.linspace(0, 1, 12), [0, .5, 1], [.002, .009, .007]), sides=5, res=2, up=(0, 1, 0))
cen.append(sw.paint('#f4ffe0').use('glow:' + LIME))
cen.extend([gplume(l, .1, GOLD1).rot(0, q * a, 0).move(q * .08, -.025, .04) for q in (1, -1) for l, a in ((.36, 56), (.34, 76), (.28, 98))])
cen.aim(CP, CU, CF).add('chest')
for q in (1, -1):                            # swagged chains from the medallion to the shoulders
    links([A3(q * .13, -.68, 1.84), A3(q * .22, -.68, 1.71), A3(q * .37, -.54, 1.7), A3(q * .47, -.36, 1.9)], 11, .026, .008).add('chest')
links([CHC[0] + A3(0, -.03, 0), CHC[1] + A3(0, -.02, 0)], 4, .02, .006).add('chc1')
drop = Set([faceted(crystal(.036, .17, 6, tip=.62), '#0a6b3c', '#d8ffb0').rot(180, 0, 0).use('glow:' + LIME), gold(lathe([(0, .045), (.02, .035), (.046, .0), (.04, -.03), (.0, -.03)], 8, sharp=30)),
            *[gplume(.13, .05, barbs=0).rot(0, 180 + a, 0).move(0, .0, .01) for a in (-34, 34)]])
drop.move(*(CHC[1] + A3(0, -.02, -.03))).add('chc2')

PP, PU, PF = A3(.52, -.1, 2.08), A3(-.5, .1, .85), A3(.42, -.75, .5)
for l, w, a, y in ((.44, .16, 136, .035), (.5, .18, 154, .03), (.54, .19, 172, .02), (.52, .19, 190, .01), (.47, .18, 208, .005), (.38, .16, 226, 0)):
    m.add(gplume(l, w, GOLD0, GOLD2, curve=-.12, barbs=6, nicks=wear(1, .45, .65, (.2, .4))).rot(0, a, 0).move(0, y, 0).aim(PP, PU, PF), 'pad.L', mirror=True)
cap = gplate([(-.15, -.14), (0, -.25), (.15, -.14), (.19, .03), (.12, .16), (0, .23), (-.12, .16), (-.19, .03)], .03, .09, .78, studs=12, rings=4,
             lines=[wingline(q, .055, -.05 - .035 * i, .07, 40 - 26 * i) for q in (1, -1) for i in range(3)], inlay=[swirl(q * .06, .09, .03, 1.2, 1.5, q) for q in (1, -1)])
cap.extend(jewel(.042, 6).move(0, -.108, .01))
cap.aim(PP, PU, PF).add('pad.L', mirror=True)
for r0, l in ((0, .44), (.09, .32), (-.08, .26)):
    b0 = PP + A3(-.02 + r0, .04, .1 - r0 * .4)
    m.add(gold(tube([b0, b0 + A3(.05, -.01, l * .5), b0 + A3(.19, .03, l)], [.06, .045, 0], sides=6, section=star(12, .16), res=5, sharp=25), GOLD1, '#fff0a8').surface('growth'), 'pad.L', mirror=True)
    m.add(rope(.062, .062, 0, 0, .014, 6, seg=24).aim(b0 + A3(.01, 0, .05), (.12, 0, 1)), 'pad.L', mirror=True) if l > .3 else None

for k, (a, sc) in enumerate(((12, .8), (36, 1), (60, 1), (84, .85), (112, .75), (145, .7), (170, .7))):
    p = A3(sin(a) * .385, .1 - cos(a) * .385, 1.36)
    m.add(gplume(.34 * sc, .2, GOLD0, GOLD2, flat=True, barbs=5).aim(p, (.36 * sin(a), -.36 * cos(a), -1), (sin(a), -cos(a), .2)), 'hips', mirror=True)
    m.add(stud(p + A3(sin(a), -cos(a), 0) * .045 - A3(0, 0, .05), (sin(a), -cos(a), .2), .015), 'hips', mirror=True)
m.add(rope(.375, .37, .1, 1.39, .026, 30, -.05), 'hips')
bb = gplate([(-.09, 0), (0, .1), (.09, 0), (0, -.13)], .025, .035, .74, studs=4)
bb.extend(jewel(.035, 4, seg=6).move(0, -.045, -.005))
bb.aim((0, -.31, 1.42), (0, 0, 1), (0, -1, .1)).add('hips')
links([CHS[0], CHS[1]], 4, .02, .006).add('chs1.L', mirror=True)
m.add(gplume(.24, .09, barbs=4).aim(CHS[1] + A3(0, 0, -.01), (.03, 0, -1), (.4, -1, 0)), 'chs2.L', mirror=True)
m.add(faceted(crystal(.022, .09, 5, tip=.6), '#0a6b3c', '#d8ffb0').rot(180, 0, 0).use('glow:' + LIME).move(*(CHS[1] + A3(.05, -.02, -.02))), 'chs2.L', mirror=True)
m.add(gold(ball(.02, 8, 5)).move(*CHS[1]), 'chs2.L', mirror=True)
# Torn war ribbons from the back of the collar.
RW = .2
u = np.linspace(0, 1, 15)
edge = lambda k, sd: RW / 2 * (1 - .12 * k) * (1 - (.35 if RND.rand() < .28 and k > .3 else 0) * RND.uniform(.4, 1))
rows, cols = [], []
sp = spline(BAN + [A3(.5, 1.14, .92)], 12)
for i, t in enumerate(u):
    c = sp[int(round(t * (len(sp) - 1)))]
    wl, wr = edge(t, 0), edge(t, 1)
    wob = .03 * math.sin(t * 9)
    cc = mix(INDIGO0, INDIGO1, .25 + .5 * (i % 2) * .4 + .4 * t)
    rows.append([c + A3(-wl, 0, -wl * .15), c + A3(-wl * .74, wob, 0), c + A3(0, wob + .02, 0), c + A3(wr * .74, wob, 0), c + A3(wr, 0, wr * .15)])
    cols.append([(*rgb(GOLD1), 1), (*cc, 1), (*(cc * 1.15), 1), (*cc, 1), (*rgb(GOLD1), 1)])
rows, cols = np.array(rows), np.array(cols)
f = [(i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j, i * 5 + 5 + j) for i in range(len(u) - 1) for j in range(4)]
rb = Geo(rows.reshape(-1, 3), f, cols.reshape(-1, 4), 'cloth', 60)
n = len(rb.v)
rag = [rows[-1][j] for j in range(5)]
tips = [lerp(rag[j], rag[j + 1], .5) + A3(.02, .05, -.16 - .1 * (j % 2)) for j in range(4)]       # ragged end
rb = Geo(np.vstack([rb.v, tips]), f + [((len(u) - 1) * 5 + j, (len(u) - 1) * 5 + j + 1, n + j) for j in range(4)], np.vstack([rb.col, [(*rgb(INDIGO1), 1)] * 4]), 'cloth', 60)
m.add(rb.solidify(.012), bones=['ban1.L', 'ban2.L', 'ban3.L'], power=6, mirror=True)
rt = tree_of(rb)
for z0, k in ((1.7, 1.1), (1.42, 1), (1.16, .8)):       # storm sigils on the cloth, seen from behind
    c = sp[np.argmin(np.abs(sp[:, 2] - z0))]
    P, N = [], []
    for x, z in ((-.03, .07), (.02, .02), (-.02, .01), (.03, -.07)):
        h = rt.ray_cast(Vector(c + A3(x * k, 1, z * k + .3)), Vector((0, -1, -.3)).normalized())
        if h[0] is not None:
            P.append(h[0]), N.append(h[1] if h[1].y > 0 else -h[1])
    if len(P) > 1:
        m.add(strip(P, N, .018, .004).paint('#c9fff0').use('cloth'), bones=['ban1.L', 'ban2.L', 'ban3.L'], power=6, mirror=True)
jw = jewel(.035, 5, seg=8).rot(0, 0, 180)
jw.move(*(BAN[0] + A3(0, .06, .0))).add('chest', mirror=True)
tally('armour')

# ---------------------------------------------------------------- effects, all see-through and on fx_ bones
FXC = {'t': TURQ, 'g': '#3ff0a0', 'l': LIME, 'w': '#ffffff', 'p': '#d8ffb0'}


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


for i, (R, w, roll) in enumerate(((1.35, .58, 38), (1.5, .62, -34), (1.25, .5, 4), (1.0, .42, -72))):
    gale(R, w, streaks=9, seed=i).rot(8, 0, 0).rot(0, roll, 0).move(0, -2.3, 1.5).add(f'fx_cut{i + 1}')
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


CYR = [.95, 1.08, 1.18, 1.28, 1.36, 1.46, 1.58]
TILT = [(7, 5), (-10, 6), (9, -9), (-7, -10), (12, 7), (-11, 9), (8, -12)]
rs = np.random.RandomState(4)
for i in range(CY):
    sg = 1 if i % 2 else -1                  # neighbours turn against each other
    for k, (h, r, sp, w3) in enumerate(((.3, 0, 210, 'g'), (.13, .13, 160, 'l'), (.06, -.12, 200, 'w'), (.05, .24, 120, 't'))):
        a0 = 97 * k + 50 * i
        m.add(ribbon(CYR[i] + r, h, a0, a0 + sg * sp, rise=.1, flare=.35, seg=16 if k == 0 else 12, cols=(('t', 0), (w3, .35), ('l', .65), ('w', .9), ('l', 0)) if k == 0 else (('t', 0), (w3, .95), ('t', 0)))
              .move(0, 0, .07 * (k - 1.5)).rot(*TILT[i], 0).move(0, -.1, .22 + .37 * i), f'fx_cy{i + 1}')
for i in range(3):                           # debris: leaves, feathers and stone chips; arcs of lightning in the wall
    for k in range(7):
        a, r, z = 360 * k / 7 + rs.uniform(-15, 15), rs.uniform(1.05, 1.6) + .08 * i, .5 + .7 * i + rs.uniform(-.3, .3)
        g = [leaf(.17, .09, .01, .01, seg=4).grad('#c8ff70', '#2f9a4a'), feather(.24, .08, 'long', bands(TURQ, .5, WHITE), flat=True), crystal(.04, .09, 5, seed=k).paint('#b9c7bd')][k % 3]
        m.add(g.use('fx').rot(*rs.uniform(-180, 180, 3)).move(r * cos(a), r * sin(a) - .1, z), f'fx_deb{i + 1}')
    for k in range(3):
        a, z = 120 * k + 40 * i, .6 + .7 * i
        P = [A3(math.cos(math.radians(a + 13 * j)) * (1.25 + .1 * i + .07 * (-1) ** j), math.sin(math.radians(a + 13 * j)) * (1.25 + .1 * i + .07 * (-1) ** j) - .1, z + .11 * (-1) ** j + .03 * j) for j in range(6)]
        spark(P, .022, False).add(f'fx_zap{i + 1}')
for k in range(6):
    m.add(ribbon(.7 + .1 * k, .09, 60 * k, 60 * k + 130, flare=2.5, seg=10).move(0, 0, .05), 'fx_gust')
for k in range(12):                          # dust: soft puffs thrown outwards along the floor
    a, r = 30 * k + rs.uniform(-8, 8), rs.uniform(.75, 1.15)
    for q in (0, 90):
        m.add(disc(rs.uniform(.2, .34), '#e6f5ee', .6).rot(0, 0, a + q).move(r * cos(a), r * sin(a), .12), 'fx_dust')
    m.add(fade([A3(cos(a), sin(a), 0) * q + A3(0, 0, .04) for q in np.linspace(.5, r + .75, 5)], .035, (-sin(a), cos(a), 0), 'p', .8), 'fx_dust')
for k in range(22):                          # impact flash on the feather shield
    a, l = 360 * k / 22 + rs.uniform(-7, 7), rs.uniform(.45, 1.25)
    d = A3(cos(a), 0, sin(a))
    P = [A3(0, -1.2 - .25 * t * l, 1.25) + d * (.12 + l * t) for t in np.linspace(0, 1, 4)]
    m.add(fade(P, rs.uniform(.03, .075), (-sin(a), 0, cos(a)), 'wlpw'[k % 4], 1, .7), 'fx_burst')
m.add(disc(.55, '#ffffff', .95, 14).move(0, -1.24, 1.25), 'fx_burst')
m.add(disc(1.0, LIME, .5, 14).move(0, -1.2, 1.25), 'fx_burst')
gale(.62, .16, 359, 24).rot(90, 0, 0).move(0, -1.25, 1.25).add('fx_burst')
gale(.92, .08, 359, 24).rot(90, 0, 0).move(0, -1.15, 1.25).add('fx_burst')
for k in range(16):                          # speed lines of the dive
    a, r = 360 * k / 16 + rs.uniform(-10, 10), rs.uniform(.6, 1.5)
    p = A3(r * cos(a), -1.2 + rs.uniform(-.4, .4), 1.4 + r * .75 * sin(a))
    m.add(fade([p + A3(0, q, .12 * q) for q in np.linspace(0, rs.uniform(1.1, 1.9), 5)], .024, (-sin(a), 0, cos(a)), 'wpt'[k % 3], .85), 'fx_streak')
for i in range(NF):                          # feathers shaken loose
    g = feather(.4, .13, 'notch', bands(EMERALD, .4, TURQ, .8, WHITE), curl=.25, shaft=ICE, barbs=4)
    m.add(g.use('fx').rot(40 * i, 30, 60 * i).move(.5 * (-1) ** i, -2.4, 1.4), f'fx_plume{i + 1}')
tally('fx')

# ---------------------------------------------------------------- posing helpers: absolute angles
FOLD = -84


def wing(a1, a2, a3, fold=0., sec=0., side=None, spread=2.2, twist=0.):
    """Wing pose in absolute angles (left side values). fold 0 = fan as modelled, 1 = primaries closed, below 0 = wider."""
    p = {**both('arm1', *a1), **both('arm2', *a2), **both('arm3', *a3), **both('ter', 0, sec * .6, 0),
         **both('pad', a1[0] * .3, a1[1] * .5, a1[2] * .4)}
    for i, (_, a, _) in enumerate(PRIM):
        p.update(both(f'prim{i + 1}', 0, fold * (a - (FOLD + spread * i)), twist * i))
    for i in range(4):
        p.update(both(f'sec{i + 1}', 0, sec * (1 - .2 * i), 0))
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
    return {'hips': dict(loc=(x, y, z), rot=(lean, roll, hip)), 'spine': (bend * .5, 0, 0), 'chest': (bend * .5, 0, 0),
            'neck1': (n1, 0, yaw * .25), 'neck2': (n2, 0, yaw * .2), 'neck3': (n3, 0, yaw * .2),
            'head': (look - lean - bend - n1 - n2 - n3, 0, yaw * .4), 'jaw': (jaw, 0, 0), 'tongue': (-jaw * .3, 0, 0),
            'crest1': (crest, 0, 0), 'crest2': (crest * .6, 0, 0), **both('crestS', crest * .7, 0, crest * .5)}


FY = {'L': -.2, 'R': .12}                    # left foot forward, right foot back
feet = lambda lean, y, z, a=62: {**plant('L', lean, y, z, a + 6, FY['L']), **plant('R', lean, y, z, a - 4, FY['R'])}
STANCE = {**trunk(17, .06, -.12, 4, look=5), **feet(17, .06, -.12), 'tail': (-26, 0, 0), 'tm1': (-4, 0, 0), 'tm2': (6, 0, 0),
          **both('pl1', -12, 0, 0), **both('tl1', -6, 0, 0), **both('ban1', -10, 0, 0), 'chc1': (-20, 0, 0), **both('chs1', -17, 0, 0),
          **wing((-22, -27, 8), (0, -12, -16), (0, 14, -12), -.05)}
m.stance(STANCE)
for q in 'LR':
    m.ik('foot.' + q, ('leg2.' + q, 'leg3.' + q, 'foot.' + q))
quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()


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
    out = [dict(bones=['tm1', 'tm2'], axis='x', amp=amp * .5, cycles=cycles, lag=.12, phase=phase),
           dict(bones=['chc1', 'chc2'], axis='x', amp=amp * .8, cycles=cycles + 1, lag=.1, phase=phase)]
    for b in CHAINS:
        out += [dict(bones=b, axis='x', amp=amp * (1.3 if 'ban' in b[0] else 1), cycles=cycles, lag=.14, phase=phase),
                dict(bones=b, axis='z', amp=amp * .5, cycles=max(1, cycles - 1), lag=.12, phase=phase + (.25 if b[0].endswith('L') else 0))]
    for q in 'LR':
        out.append(dict(bones=['chs1.' + q, 'chs2.' + q], axis='x', amp=amp * .9, cycles=cycles + 1, lag=.12, phase=phase))
    return out


# ---------------------------------------------------------------- idle: standing, slow heavy wing beats
IL = 84
idle = {}
for f in range(0, IL, 4):
    t = f / IL
    o = lambda amp, cyc=2, lag=0.: amp * (math.sin(2 * math.pi * (cyc * t - lag)) + math.sin(2 * math.pi * lag))
    turn = 22 * (smoothstep(t, .1, .2) - smoothstep(t, .38, .5)) - 18 * (smoothstep(t, .58, .68) - smoothstep(t, .84, .97))
    idle[f] = {'hips': dict(loc=(0, 0, -o(.035, 2, .06))), 'spine': (o(1.5, 2, .1), 0, 0), 'chest': dict(rot=(-o(2.5, 2, .1), 0, turn * .15)),
               'neck1': (o(2, 2, .15), 0, turn * .3), 'neck2': (0, 0, turn * .3), 'neck3': (0, 0, turn * .2), 'head': (o(2, 2, .2), turn * .3, turn * .5),
               'jaw': (o(2.5, 1, .1), 0, 0), 'crest1': (o(4, 2, .3), 0, 0), 'crest2': (o(4, 2, .4), 0, 0), **both('crestS', o(4, 2, .35), 0, 0),
               'tail': (o(4, 2, .2), 0, o(3, 1)), 'tm1': (o(4, 2, .3), 0, 0), 'tm2': (o(4, 2, .4), 0, 0),
               'chc1': (o(5, 3), 0, o(4, 2)), 'chc2': (o(6, 3, .1), 0, 0), **both('chs1', o(4, 3), o(3, 2), 0), **both('chs2', o(6, 3, .1), o(4, 2, .1), 0),
               **both('arm1', o(5, 2, .1), o(-15), o(6, 2, .05)), **both('arm2', 0, o(-9, 2, .1), o(5, 2, .1)), **both('arm3', 0, o(-13, 2, .18), o(-8, 2, .18)),
               **both('pad', 0, o(-6, 2), 0), **both('ter', o(5, 2, .1), 0, 0)}
    for i in range(NP):
        idle[f].update(both(f'prim{i + 1}', 0, o(-.9 * (i - 2), 2, .24), o(1.2 * i, 2, .24)))
    for i in range(3):
        idle[f].update(both(f'tl{i + 1}', o(7, 2, .25 + .12 * i), 0, o(5, 1, .1 * i)))
        idle[f].update(both(f'pl{i + 1}', o(7, 2, .2 + .12 * i), 0, o(4, 1, .1 * i)))
        idle[f].update({f'ban{i + 1}.L': (o(6, 2, .1 + .13 * i), 0, o(5, 2, .1 * i)), f'ban{i + 1}.R': (o(6, 2, .16 + .13 * i), 0, o(-5, 1, .1 * i))})
for f0 in (30, 62):                          # blinks
    f0 = f0 // 4 * 4
    for df, a in ((-4, 0), (0, 62), (4, 0)):
        idle[f0 + df].update(both('lid', 0, a, 0))
m.clip('idle', IL, idle, loop=True)

# ---------------------------------------------------------------- attack: crouch, wing raise, leap, dive, strike, back-flap, landing
air = lambda lean, a, b, c, pitch=0, toes=0, d=8: {**leg('L', lean, a, b, c, pitch, toes, 4), **leg('R', lean, a - d, b - d, c, pitch, toes, 4)}
AT = {
    8: K(trunk(27, .12, -.3, 6, look=-6, jaw=0, crest=-8), feet(27, .12, -.3, 74), {'tail': (-34, 0, 0)}, wing((-18, -20, 26), (0, 0, -10), (0, 20, 0), .1)),
    15: K(trunk(31, .16, -.36, 8, look=-10, jaw=0, crest=-12), feet(31, .16, -.36, 78), {'tail': (-40, 0, 0)}, wing((4, -52, 40), (0, -26, 6), (0, -8, 6), -.1)),
    18: K(trunk(30, .14, -.36, 8, look=-12, jaw=6, crest=-10), feet(30, .14, -.36, 78), {'tail': (-38, 0, 0)}, wing((6, -57, 42), (0, -28, 8), (0, -12, 8), -.12)),
    23: K(trunk(26, -.24, .74, -4, (-20, 2, 6), look=0, jaw=12, crest=6), air(26, 6, -34, -4, -46, 24), {'tail': (-20, 0, 0)}, wing((-8, 14, 4), (0, 10, -10), (0, 14, -10), -.02)),
    28: K(trunk(4, -.75, .9, 2, (-16, 4, 8), look=18, jaw=10, crest=14), air(4, 98, -14, 64, 10, 30), {'tail': (4, 0, 0)}, wing((4, -50, 34), (0, -20, 4), (0, -14, 6), -.12)),
    31: K(trunk(-28, -1.45, .74, -6, (-4, 10, 14), look=14, jaw=28, crest=18), air(-28, 92, 36, 78, 40, -14), {'tail': (14, 0, 0)}, wing((2, -46, 14), (0, -18, 0), (0, -14, 0), -.16)),
    34: K(trunk(-38, -2.05, .4, 4, (6, 14, 16), look=8, jaw=38, crest=22), air(-38, 90, 62, 86, 50, -20), {'tail': (24, 0, 0)}, wing((-10, -24, -40), (0, -8, -22), (0, -4, -14), -.16)),
    38: K(trunk(-34, -2.15, .3, 8, (8, 14, 14), look=12, jaw=34, crest=14), air(-34, 86, 64, 80, 30, 36), {'tail': (14, 0, 0)}, wing((-10, 12, -60), (0, 6, -34), (0, 8, -24), -.08)),
    43: K(trunk(-10, -1.85, .42, 4, (-4, 8, 10), look=8, jaw=20, crest=4), air(-10, 86, 10, 64, 10, 24), {'tail': (-6, 0, 0)}, wing((-10, 14, -36), (0, 6, -22), (0, 12, -16), .05)),
    49: K(trunk(16, -1.15, .64, 2, look=8, jaw=8, crest=-6), air(16, 84, -30, 46, -10, 26), {'tail': (-24, 0, 0)}, wing((-10, -50, 16), (0, -22, -4), (0, -6, -4), -.08)),
    55: K(trunk(16, -.24, .3, 0, look=6, jaw=4, crest=8), air(16, 62, -12, 30, -8, -6), {'tail': (-14, 0, 0)}, wing((-14, 12, -10), (0, 6, -14), (0, 12, -12), -.02)),
    60: K(trunk(24, .06, -.27, 6, look=2, jaw=2, crest=10), feet(24, .06, -.27, 74), {'tail': (-34, 0, 0)}, wing((-20, -16, 2), (0, -8, -16), (0, 12, -12), -.02)),
    66: K(trunk(18, .06, -.15, 4, look=5, crest=-3), feet(18, .06, -.15, 64), {'tail': (-24, 0, 0)}, wing((-22, -31, 9), (0, -13, -16), (0, 13, -12), -.06)),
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
for n, (f0, a, b, big) in {'fx_cut1': (33, (-.1, .1, .1), (-.3, -3.4, -.2), 1), 'fx_cut2': (35, (.1, .0, .1), (.4, -3.6, -.1), 1.05),
                           'fx_cut3': (37, (0, .1, -.1), (0, -3.6, -.3), 1.15), 'fx_cut4': (38, (0, -.1, .1), (0, -3.2, 0), 1)}.items():
    fxkeys(AT, n, fly(f0, f0 + 3, f0 + 13, a, b))
    afx.append(dict(bone=n, start=f0, peak=f0 + 3, end=f0 + 13, scale=big))
for n, fr in (('fx_boltA', (33, 38)), ('fx_boltB', (35, 40)), ('fx_boltC', (34, 41))):
    for f0 in fr:
        for q in 'LR':
            d = 1 if q == 'R' else 0
            afx.append(dict(bone=f'{n}.{q}', start=f0 + d - 1, peak=f0 + d, hold=f0 + d + 2, end=f0 + d + 3))
afx += [dict(bone='fx_claw', start=33, peak=35, hold=38, end=43), dict(bone='fx_gust', start=17, peak=23, end=30, scale=1.5),
        dict(bone='fx_dust', start=18, peak=23, end=30, scale=1.25), dict(bone='fx_dust', start=58, peak=62, end=68, scale=1.0),
        dict(bone='fx_streak', start=28, peak=31, hold=34, end=39)]
fxkeys(AT, 'fx_gust', {17: (0, 0, 0), 23: (0, 0, 70), 30: (0, 0, 130)})
fxkeys(AT, 'fx_streak', {28: dict(loc=(0, .4, .6)), 31: dict(loc=(0, -.3, .5)), 34: dict(loc=(0, -.9, .2)), 39: dict(loc=(0, -1.1, .2))})
for i in range(NF):
    s_ = (-1) ** i
    f0 = 34 + i
    fxkeys(AT, f'fx_plume{i + 1}', {f0: dict(loc=(0, 0, 0)), f0 + 4: dict(loc=(s_ * (.3 + .1 * i), -.7 - .12 * i, .5 - .1 * i), rot=(80, 40 * s_, 60)),
                                    f0 + 13: dict(loc=(s_ * (.7 + .1 * i), -1.0 - .1 * i, .1 - .1 * i), rot=(190, 90 * s_, 120)),
                                    f0 + 22: dict(loc=(s_ * (.8 + .12 * i), -1.0, -.7), rot=(280, 60 * s_, 190))})
    afx.append(dict(bone=f'fx_plume{i + 1}', start=f0, peak=f0 + 4, hold=f0 + 13, end=f0 + 22))
hold = {20: 1, 22: 0, 56: 0, 59: 1}
m.clip('attack', 74, AT, wave=trail(9, 3), fx=afx, ik={'foot.L': hold, 'foot.R': hold}, hit=HIT)

# ---------------------------------------------------------------- defend: hop, slam down behind the wings, take the blow, open out


def wrap(k=0., drop=0.):
    """Both wings folded across the front, the left one outermost. k presses them in, drop lowers them."""
    return {**wing((-10, 10 + drop, -60 + k), (0, 4, -74 + k), (0, 4, -40), .86, 0, '.L', 3.4), **wing((-10, 10 + drop, -50 + k), (0, 4, -70 + k), (0, 4, -36), .86, 0, '.R', 3.4)}


GUARD = (13, 49)
DF = {
    6: K(trunk(14, .06, .22, -2, look=4, jaw=10, crest=12), air(14, 52, -34, 24, -10, 0), {'tail': (-14, 0, 0)}, wing((-6, -46, 4), (0, -20, -10), (0, -6, -6), -.12)),
    12: K(trunk(20, .1, -.36, 10, (-20, 0, 4), look=8, jaw=0, crest=10), feet(20, .1, -.36, 80), {'tail': (-36, 0, 0)}, wrap(0, 6)),
    16: K(trunk(18, .1, -.32, 10, (-20, 0, 4), look=8, jaw=2, crest=-4), feet(18, .1, -.32, 76), {'tail': (-32, 0, 0)}, wrap()),
    29: K(trunk(18, .08, -.31, 10, (-20, 0, 4), look=7, jaw=2, crest=0), feet(18, .08, -.31, 76), {'tail': (-32, 0, 0)}, wrap()),
    32: K(trunk(6, .27, -.38, 14, (-14, 4, 8), look=18, jaw=0, crest=8), feet(6, .27, -.38, 74), {'tail': (-14, 0, 0)}, wrap(13, 4)),
    35: K(trunk(9, .24, -.36, 12, (-16, 2, 6), look=14, jaw=6, crest=6), feet(9, .24, -.36, 74), {'tail': (-24, 0, 0)}, wrap(8, 3)),
    41: K(trunk(18, .1, -.32, 10, (-20, 0, 4), look=8, jaw=3, crest=0), feet(18, .1, -.32, 76), {'tail': (-32, 0, 0)}, wrap()),
    49: K(trunk(20, .09, -.33, 10, (-20, 0, 4), look=6, jaw=2, crest=-6), feet(20, .09, -.33, 77), {'tail': (-34, 0, 0)}, wrap(0, 3)),
    56: K(trunk(11, .05, -.08, 0, look=2, jaw=22, crest=12), feet(11, .05, -.08, 60), {'tail': (-16, 0, 0)}, wing((-16, -44, 0), (0, -18, -14), (0, 0, -8), -.12)),
}
dfx = []
spin = {}
for i in range(CY):
    sg, st = (1 if i % 2 else -1), 6 + i
    fr = [st, st + 6] + list(range(st + 11, 46, 5)) + [46, 48 + i]
    fxkeys(DF, f'fx_cy{i + 1}', {f: dict(rot=(0, 0, sg * (f - st) * (17 - i))) for f in fr})
    dfx.append(dict(bone=f'fx_cy{i + 1}', start=st, peak=st + 6, hold=46, end=48 + i))
for i in range(3):
    fr = [9 + i, 16] + list(range(21, 46, 5)) + [46, 51 + i]
    fxkeys(DF, f'fx_deb{i + 1}', {f: dict(rot=(0, 0, (f - 9) * (13 + 3 * i)), loc=(0, 0, .1 * math.sin(f * .3 + i))) for f in fr})
    dfx.append(dict(bone=f'fx_deb{i + 1}', start=9 + i, peak=16, hold=46, end=51 + i))
    for f0 in (14 + 3 * i, 27 + 2 * i, 40 + 2 * i):
        fxkeys(DF, f'fx_zap{i + 1}', {f0: (0, 0, 55 * i + 7 * f0), f0 + 1: (0, 0, 55 * i + 7 * f0), f0 + 3: (0, 0, 55 * i + 7 * f0 + 20), f0 + 4: (0, 0, 55 * i + 7 * f0 + 20)})
        dfx.append(dict(bone=f'fx_zap{i + 1}', start=f0, peak=f0 + 1, hold=f0 + 3, end=f0 + 4))
dfx += [dict(bone='fx_burst', start=30, peak=32, hold=34, end=40, scale=1.1), dict(bone='fx_dust', start=10, peak=15, end=22, scale=1.2),
        dict(bone='fx_gust', start=10, peak=16, end=23, scale=1.4)]
fxkeys(DF, 'fx_gust', {10: (0, 0, 0), 16: (0, 0, 70), 23: (0, 0, 130)})
hold = {2: 1, 5: 0, 9: 0, 12: 1}
m.clip('defend', 64, DF, wave=trail(6, 3), fx=dfx, ik={'foot.L': hold, 'foot.R': hold}, guard=GUARD)

if __name__ == '__main__':
    print('tris', COUNT)
    m.finish(ao=.22, ao_dist=.2, ao_tint='#5aa9a4', card=dict(clip='attack', frame=32, yaw=28, pitch=-6, zoom=1.44, shift=(.023, -.025)))

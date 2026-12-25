"""Sylvagrand, Heart of the Old Forest: the forest as an armoured giant. Twisted old roots carry plates of dark bark, laid over each other like a samurai's
armour and mended with gold where they broke; moss and ferns grow in the gaps. A closed helm carved out of one stump, two amber lights in it, and on it a
living crown in blossom; wisteria and ivy hang down his back. The left arm has grown into a shield of plaited roots, the right swings a hammer of knotted wood.

`bark` makes every plate (ridges, a ragged lower edge, gold on the break), `root` every root, `leaf_`, `flower` and `tuft` are closed little bodies, so that
nothing shows a black back. The plaited shield is modelled where it stands in front of him and then laid into the hand (`into`).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import forge as _kit

m = Human('sylvagrand', 'Sylvagrand, Heart of the Old Forest', H=3.25, build=dict(mix=1.18, wide=1.95, legs=.80, jaw=1.0, heads=6.6, arm=1.16), deck='Garden', role='ace', attribute='EARTH',
          type='Plant', level=8, atk=2800, defense=2900, range='ranged', accent='#ffc83a',
          lore='The old forest had one heart, and in the year of the axes it stood up and walked. '
               'Where it slept there are villages now, and none of them owns a saw.')
m.budget = 120000
_ring = ring
ring = lambda R, r, seg=32, sides=6: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(R, r, seg, sides))
U = m.U
RND = np.random.default_rng(7)
K0, K1, K2, K3 = '#1a130f', '#33251c', '#54402f', '#8a7058'              # bark, dark to light
R0, R1, R2 = '#25241a', '#413d2b', '#6f6a4c'                             # old roots, greyer
MO0, MO1, MO2 = '#26401f', '#4c6e33', '#8aa257'                          # moss
LE0, LE1, LE2 = '#1f4a30', '#3c7a4d', '#83b074'                          # leaves, deep green
GO0, GO1, GO2 = '#7a521c', '#c9973c', '#ffe3a0'                          # the gold of the mending
RO0, RO1, RO2 = '#a04a6a', '#e093aa', '#f7d3da'                          # dusky rose
WH, WI0, WI1, WI2 = '#fff3f0', '#7d5f9e', '#b79ad2', '#eadcf2'           # white, wisteria
AM, HOT = '#ffb136', '#fff0c6'
GL, GH = 'glow:' + AM, 'glow:#ffe2a0'
SIDES = ((1, '.L'), (-1, '.R'))
col_ = lambda cs: (lambda k: ramp([(i / (len(cs) - 1), c) for i, c in enumerate(cs)], np.clip(k, 0, 1)))
bark_c, root_c = col_((K0, K1, K2, K3)), col_((R0, R1, R2))


def add(g, bone=None):
    return m.add(g, bone) if bone else m.add(g)


# ---------------------------------------------------------------- the matter he is made of
def bark(o, d, nr, L, W, bone, cup=.22, bend=.10, seed=0, ridges=5, gold=True, crack=0, moss=0.0, thick=.045, cols=None, nt=9, nu=11, flare=.0, top=.80, w=None):
    """A plate of bark from o along d, its outside towards nr: ridges that wander, a ragged end, gold on the break; crack = how many mended cracks."""
    d = unit(d); nr = unit(np.asarray(nr, float) - d * (np.asarray(nr, float) @ d)); s = np.cross(d, nr); q = np.random.default_rng(seed + 100); ph = q.uniform(0, 6, 5)
    rag = lambda u: 1 - .17 * np.abs(u) ** 2.4 + .030 * sin(4.2 * u + ph[0]) + .022 * sin(8.1 * u + ph[1])
    wf = lambda t: np.interp(t, [0, .12, .40, .80, 1], [top, top + .12, 1, .97 + flare, .86 + flare])
    rd = lambda u, t: np.abs(cos(pi * ridges / 2 * (u + .11 * sin(2.6 * t + ph[2]) + .05 * sin(6 * t + ph[3])))) ** .75
    fade = lambda u, t: np.clip((1 - np.abs(u)) * 5, 0, 1) * np.clip((1 - t) * 6, .25, 1)

    def surf(u, t, h=0.0):
        u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float)); k = t * rag(u)
        y = -cup * W * u ** 2 + bend * L * (4 * k * (1 - k)) * .6 + .055 * W * rd(u, t) * fade(u, t) - thick * .55 * np.abs(u) ** 6 + h
        return np.asarray(o, float) + np.multiply.outer(k * L, d) + np.multiply.outer(u * wf(t) * W / 2, s) + np.multiply.outer(y, nr)
    T, u_ = np.linspace(0, 1, nt), np.linspace(-1, 1, nu); ub = np.array([.9, 0, -.9]); rows = []
    for t in np.concatenate([T, [1.0]]):
        last = len(rows) == nt
        f = surf(u_, np.full(nu, t if not last else .985), -thick * (.9 if last else 0)); b = surf(ub, np.full(3, min(t, .97)), -thick * 1.5 - .055 * W * rd(ub, t) * fade(ub, t)); rows.append(np.vstack([f, b]))
    g = _kit._stitch(rows, True, 180); n = nu + 3; tt = np.concatenate([np.repeat(np.concatenate([T, [1]]), n), [0, 1]]); uu = np.concatenate([np.tile(np.concatenate([u_, ub]), nt + 1), [0, 0]]); front = np.concatenate([np.tile(np.concatenate([np.ones(nu, bool), np.zeros(3, bool)]), nt + 1), [True, False]])
    c = cols or bark_c; tone_ = q.uniform(-.06, .06)
    g.col[:, :3] = c(np.where(front, .16 + .52 * rd(uu, tt) + .16 * tt + .10 * sin(9 * uu + ph[4]) * sin(5 * tt) + tone_, .12))
    if moss:
        g.tint(MO1, np.clip((moss - tt) / max(moss, .01) * 1.6, 0, .85) * front * (.55 + .45 * rd(uu, tt)))
    if w is None:
        add(g.use('bone'), bone)
    else:
        g.w = ('map', w, 0); add(g.use('bone'))
    if gold:
        P = np.vstack([surf(np.full(3, -1.0), np.array([.70, .82, .93]), .004), surf(np.linspace(-1, 1, 11), np.full(11, 1.0), .004), surf(np.full(3, 1.0), np.array([.93, .82, .70]), .004)])
        g = cord(P, nr, .011 if W > .3 else .009, 1.0, False, None, GO1, 3, 'metal'); add(g, bone)
    for j in range(crack):                                                # a crack that was mended: a gold line with one fork
        u0, t0, sg = q.uniform(-.5, .5), 1.0, q.choice([-1, 1]); pts = [(u0, 1.0)]
        for x in range(4):
            u0 += sg * q.uniform(.06, .24); sg = -sg if q.random() < .75 else sg; t0 -= q.uniform(.12, .19); pts.append((np.clip(u0, -.85, .85), t0))
        for pp in (pts, [pts[2], (np.clip(pts[2][0] - .34 * sg, -.9, .9), pts[2][1] - .06), (np.clip(pts[2][0] - .52 * sg, -.92, .92), pts[2][1] - .20)]):
            pp = np.array(pp); x = np.linspace(0, len(pp) - 1, len(pp) * 2 - 1); uu_, tt_ = np.interp(x, range(len(pp)), pp[:, 0]), np.interp(x, range(len(pp)), pp[:, 1])
            P = surf(uu_, tt_, .005); wd = .013 * np.interp(np.linspace(0, 1, len(x)), [0, .5, 1], [1, .75, .15]); add(sweep(P, nr, wd, .007, 0, 4, 0, True, .7).paint(GO1).use('metal'), bone)
    return surf


def root(P, r, bone=None, cols=None, sides=9, seed=0, k0=.30, k1=.75, res=2, W=None):
    """A smooth old root along P; r = radii along it. Lighter on its upper side."""
    P = spline(np.asarray(P, float), res); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) * (1 + .07 * sin(np.linspace(0, 9, len(P)) + seed))
    g = tube(P, r, sides, 1, sharp=180); c = P[np.argmin(np.linalg.norm(g.v[:, None, ::1] - P[None], axis=2), axis=1)]; n_ = (g.v - c); n_ /= np.linalg.norm(n_, axis=1, keepdims=True) + 1e-9
    g.col[:, :3] = (cols or root_c)(k0 + (k1 - k0) * (.5 + .5 * n_[:, 2] - .25 * n_[:, 1])); g.use('bone')
    if W is not None:
        g.w = ('map', W(g), 0); return add(g)
    return add(g, bone)


def limb_(a, b, R, bone, n=5, twist=1.5, core=.62, seed=0, sides=7, over=(0.0, 1.0)):
    """A limb of n roots wound round each other, from a to b; R = [(t, radius)] of the whole."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); f = unit(FRONT - d * (FRONT @ d)); s = np.cross(d, f); t = np.linspace(over[0], over[1], 7); R = np.array(R, float); rr = np.interp(t, R[:, 0], R[:, 1])
    for i in range(n):
        an = 2 * pi * i / n + twist * t + seed; P = a + np.outer(t, b - a) + (np.outer(cos(an), s) + np.outer(sin(an), f)) * (rr * core)[:, None]; root(P, rr * (.60 if n < 6 else .50) * (1 + .12 * (i % 2)), bone, None, sides, i + seed)
    g = tube(a + np.outer(t, b - a), rr * core * .9, 10, 1, sharp=180).paint(R0).use('bone'); add(g, bone)


def lens_(o, d, nr, L, W, c0, c1, thick=.10, fold=.0):
    """A leaf as a closed lens: six rim points, a ridge above and a keel below. 12 triangles, right from both sides."""
    d = unit(d); nr = unit(np.asarray(nr, float) - d * (np.asarray(nr, float) @ d)); s = np.cross(d, nr); o = np.asarray(o, float)
    rim = [o, o + d * L * .30 + s * W * .46 - nr * L * fold, o + d * L * .66 + s * W * .36 - nr * L * fold * 1.2, o + d * L - nr * L * fold * 1.8, o + d * L * .66 - s * W * .36 - nr * L * fold * 1.2, o + d * L * .30 - s * W * .46 - nr * L * fold]
    v = np.array(rim + [o + d * L * .42 + nr * W * thick, o + d * L * .42 - nr * W * thick]); f = [(6, i, (i + 1) % 6) for i in range(6)] + [(7, (i + 1) % 6, i) for i in range(6)]
    g = Geo(v, f, mat='cloth', sharp=180)
    if g.normals()[6] @ nr < 0:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = [rgb(c0)] + [rgb(c1)] * 2 + [tuple(mix(c1, '#ffffff', .12))] + [rgb(c1)] * 2 + [rgb(c0), tuple(mix(c0, c1, .5))]
    return g


def flower(o, n, R, c, face=UP):
    """Five cupped petals, each a closed lens, and a gold heart."""
    n = unit(n); x = unit(np.cross(n, face if abs(unit(face) @ n) < .95 else A(1, 0, 0))); y = np.cross(n, x); out = []
    for i in range(5):
        a = 2 * pi * i / 5; d = x * cos(a) + y * sin(a); out.append(lens_(np.asarray(o) + d * R * .08, d + n * .42, n - d * .42, R, R * .98, c[0], c[1], .12))
    out.append(ball((R * .20, R * .20, R * .16), 5, 3).aim(np.asarray(o) + n * R * .14, n).paint(GO1)); return many([g.use('cloth') for g in out])


def tuft(P, N, bone, L=.10, w=.016, seed=0, cols=(MO0, MO1, MO2), lean=(0, 0, -.5)):
    """Moss: closed little blades on the points P with normals N."""
    q = np.random.default_rng(seed); v, f, c = [], [], []; pal = col_(cols)
    for p, n in zip(P, N):
        d = unit(n * .75 + A(*lean) + q.normal(0, .28, 3)); s = unit(np.cross(d, n) + A(1e-4, 0, 0)); e = np.cross(d, s); l = L * q.uniform(.65, 1.25); i = len(v); k = q.uniform(.35, 1.0)
        v += [p + s * w - n * .012, p - s * w * .5 + e * w * .9 - n * .012, p - s * w * .5 - e * w * .9 - n * .012, p + d * l]; f += [(i, i + 1, i + 3), (i + 1, i + 2, i + 3), (i + 2, i, i + 3)]; c += [pal(np.array([k * .45]))[0]] * 3 + [pal(np.array([k]))[0]]
    g = Geo(np.array(v), f, mat='cloth', sharp=180); g.col[:, :3] = np.array(c)
    a, b, c_ = (g.v[[x[j] for x in g.f]] for j in range(3)); mid = np.repeat(np.array([(g.v[i] + g.v[i + 1] + g.v[i + 2]) / 3 for i in range(0, len(v), 4)]), 3, 0); bad = (np.cross(b - a, c_ - a) * ((a + b + c_) / 3 - mid * .5 - g.v[[x[2] for x in g.f]] * .5)).sum(1) < 0
    g.f = [x[::-1] if y else x for x, y in zip(g.f, bad)]; add(g, bone)


def fern(o, d, nr, L, bone, n=6, seed=0):
    """A frond: a bowed stem with pairs of leaflets that grow smaller."""
    d = unit(d); nr = unit(np.asarray(nr, float) - d * (np.asarray(nr, float) @ d)); t = np.linspace(0, 1, 9); P = np.asarray(o) + np.outer(t * L, d) + np.outer(L * (.50 * t - .62 * t ** 2.2), nr); s = np.cross(d, nr)
    out = [tube(P, np.linspace(.011, .003, 9), 5, 1, sharp=180).paint(LE1).use('cloth')]
    for i in range(n):
        k = .14 + .80 * i / n; p = np.array([np.interp(k, t, P[:, j]) for j in range(3)]); T = unit(np.array([np.interp(min(k + .06, 1), t, P[:, j]) for j in range(3)]) - p)
        for q in (1, -1):
            out.append(lens_(p, s * q + T * .45, np.cross(T, s) if np.cross(T, s) @ nr > 0 else -np.cross(T, s), L * .36 * (1 - k * .70), L * .15 * (1 - k * .55), LE1, '#9cc488', .12))
    add(many([g.use('cloth') for g in out]), bone)


# ---------------------------------------------------------------- the body: roots from foot to neck
m.hands(left=215, right=215)
P_ = m.P; J = {q: {k: P_[k] * [q, 1, 1] for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle', 'toe', 'palm')} for q in (1, -1)}
for i in range(11):                                                       # the trunk
    a = 2 * pi * i / 11 + .1; tw = .5; zs = np.array([1.12, 1.40, 1.72, 2.05, 2.38, 2.62]); rx = np.array([.30, .37, .30, .42, .46, .24]); ry = np.array([.24, .28, .23, .31, .33, .20]); an = a + tw * (zs - 1.1)
    P = np.stack([rx * sin(an), -.05 - ry * cos(an), zs], 1)
    W = lambda g: (lambda z: {'hips': 1 - smoothstep(z, 1.52, 1.76), 'spine': smoothstep(z, 1.52, 1.76) * (1 - smoothstep(z, 1.88, 2.10)), 'chest': smoothstep(z, 1.88, 2.10)})(g.v[:, 2])
    root(P, np.array([.10, .125, .105, .13, .13, .09]), None, None, 7, i, W=W)
g = rings([np.stack([rx * .86 * sin(t_), -.05 - ry * .86 * cos(t_), np.full(20, z)], 1) for z, rx, ry in ((1.10, .24, .20), (1.40, .36, .27), (1.72, .29, .22), (2.05, .42, .31), (2.38, .46, .33), (2.62, .22, .19)) for t_ in [np.linspace(0, 2 * pi, 20, endpoint=False)]], True).paint(R0).use('bone'); z = g.v[:, 2]
weigh(g, hips=1 - smoothstep(z, 1.52, 1.76), spine=smoothstep(z, 1.52, 1.76) * (1 - smoothstep(z, 1.88, 2.10)), chest=smoothstep(z, 1.88, 2.10)); add(g)
for q, n in SIDES:
    j = J[q]
    limb_(j['shoulder'] * [.85, 1, 1], j['elbow'], [(0, .20), (.35, .215), (.75, .17), (1, .15)], 'upper' + n, 5, 1.5 * q, seed=q)
    limb_(j['thigh'], j['knee'], [(0, .26), (.35, .27), (.8, .21), (1, .19)], 'thigh' + n, 6, 1.1 * q, seed=q + 2, over=(-.05, 1.04))
    limb_(j['knee'], j['ankle'], [(0, .19), (.35, .225), (.8, .185), (1, .20)], 'shin' + n, 6, -1.2 * q, seed=q + 4, over=(-.05, .93))
    add(ball((.185, .20, .185), 14, 9).move(*j['knee']).paint(R1).use('bone'), 'shin' + n); add(ball((.165,) * 3, 14, 9).move(*j['elbow']).paint(R1).use('bone'), 'fore' + n)
    # feet: roots that grip the ground
    an, tw = j['ankle'], unit((j['toe'] - j['ankle']) * [1, 1, 0]); sd = np.cross(UP, tw)
    for i, (x, L) in enumerate(((-1.05, .42), (-.42, .54), (.12, .58), (.62, .50), (1.25, .38), (2.5, .36), (-2.4, .36))):
        d = tw * cos(x) + sd * sin(x); P = [an + UP * .16 + d * .02, an * [1, 1, 0] + d * .17 + UP * .135, an * [1, 1, 0] + d * L * .68 + UP * .085, an * [1, 1, 0] + d * L + UP * .035]; root(P, [.12, .115, .085, .028], 'foot' + n, None, 9, i, .35, .85)

# ---------------------------------------------------------------- the armour of bark
def row(z0, L, W, n, rx, ry, y, bone, out=.10, a0=0.0, span=2 * pi, seed=0, crack=(), lean=.0, **kw):
    """A row of plates round the body."""
    R = []
    for i in range(n):
        a = a0 + (span * i / n if span > 6 else span * (i / (n - 1) - .5)); r = unit(A(sin(a) / rx, -cos(a) / ry, 0)); o = A(rx * sin(a), y - ry * cos(a), z0) + r * (.022 * (i % 2))
        R.append(bark(o, -UP + r * out, r, L, W, bone, seed=seed + i, crack=1 if i in crack else 0, **kw))
    return R


row(1.86, .36, .37, 8, .385, .325, -.06, 'spine', .02, .17, seed=10, crack=(1, 4, 7), cup=.24)
row(2.10, .40, .43, 9, .445, .375, -.055, 'chest', -.10, 0, seed=20, crack=(0, 3, 7), cup=.24)
for q, n in SIDES:                                                        # two broad plates over the breast, two over the shoulder blades
    bark(A(q * .30, -.33, 2.57), A(q * .02, -.12, -1), A(q * .42, -1, .22), .60, .62, 'chest', .17, .16, 30 + q, 7, crack=2, moss=.16, thick=.06, nu=15)
    bark(A(q * .30, .32, 2.58), A(q * .02, .10, -1), A(q * .42, 1, .22), .62, .62, 'chest', .17, .14, 34 + q, 7, crack=1, moss=.30, thick=.06, nu=15)
bark(A(0, -.43, 2.46), A(0, -.06, -1), FRONT, .46, .34, 'chest', .20, .10, 38, 3, thick=.06, crack=0)
row(2.70, .30, .27, 11, .27, .24, -.02, 'chest', .95, .15, seed=44, thick=.035, crack=(3, 8), cup=.18)       # a collar
a = np.linspace(-1.25, 1.25, 26); a = np.concatenate([a, a + .03, a + .06, a + pi, a + pi + .04]); r = np.stack([sin(a), -cos(a), 0 * a], 1); tuft(np.stack([.47 * sin(a), -.02 - .37 * cos(a), 2.555 - .05 * np.abs(sin(a)) + .012 * sin(a * 40)], 1), r + UP * .5, 'chest', .075, .017, 60)
# the heart: an amber stone under the middle plate, held by small roots
hp = A(0, -.505, 2.13); add(ball((.105, .065, .135), 18, 12).move(*hp).paint(AM).use(GL), 'chest'); add(ball((.055, .040, .080), 14, 8).move(*(hp + A(0, -.040, .01))).paint(HOT).use(GH), 'chest')
for i in range(7):
    a = 2 * pi * i / 7 + .2; d = A(sin(a), 0, cos(a) * 1.15); root([hp + d * .30 + A(0, .10, 0), hp + d * .22 + A(sin(a + 1) * .02, .035, 0), hp + d * .155 + A(0, -.012, 0), hp + d * .095 + A(sin(a + .6) * .02, -.050, 0)], [.006, .030, .026, .005], 'chest', col_((K1, K3)), 7, i, .3, 1.0)
t = np.linspace(0, 2 * pi, 30, endpoint=False); add(cord(hp + np.stack([.128 * sin(t), .012 + 0 * t, .158 * cos(t)], 1), FRONT, .015, 1, True, None, GO1, 6, 'metal'), 'chest')
# the belt: a plaited root with a gold knot, and long plates over hips and thighs
t = np.linspace(0, 2 * pi, 60, endpoint=False)
for j in range(3):
    ph = 2 * pi * j / 3; P = np.stack([(.425 + .030 * cos(9 * t + ph)) * sin(t), -.06 - (.345 + .030 * cos(9 * t + ph)) * cos(t), 1.515 + .040 * sin(9 * t + ph)], 1); add(cord(P, P * [1, 1, 0] - A(0, -.06, 0), .036, 1, True, None, (R1, R2, K2)[j], 7, 'bone'), 'hips')
add(ball((.095, .055, .095), 16, 9).move(0, -.445, 1.515).paint(GO1).use('metal'), 'hips'); add(ball((.045, .035, .045), 12, 7).move(0, -.490, 1.515).paint(AM).use(GL), 'hips')
SK = []
for k_, (n_, z0, L, W, out, seed) in enumerate(((7, 1.46, .74, .43, .24, 50), (7, 1.50, .46, .40, .36, 60))):       # two layers: long below, short above
    for i in range(n_):
        a = 2 * pi * (i + (.5 if k_ == 0 else 0)) / n_; r = unit(A(sin(a) / .44, -cos(a) / .36, 0)); o = A(.435 * sin(a), -.06 - .355 * cos(a), z0) + r * (.03 * k_); b = f'sk0{i}x0'
        if k_ == 0:
          m.bone(b, o, o + (-UP + r * out) * L * .5, 'hips'); m.bone(b + 'b', o + (-UP + r * out) * L * .5, o + (-UP + r * out) * L, b); m._sk.append((b[:-1], [a % (2 * pi)], 12)); m.soft.append(dict(bones=[b], w=.62, gain=.22, amp=.8, phase=i, axis=(cos(a), sin(a), 0), most=14))
        bark(o, -UP + r * out, r, L, W, b, .20, .10, seed + i, 5, crack=1 if i in (1, 3, 5) else 0, moss=.20 * k_)

# ---------------------------------------------------------------- shoulders, arms, shins
MOSS = []
for q, n in SIDES:
    j = J[q]; Sh = j['shoulder']; pad = m.bone('pad' + n, Sh, Sh + A(q * .3, 0, 0), 'chest')
    C = Sh + A(q * .17, .01, .17)
    for k_, (r_, zz, L, W, tilt, nn, sp) in enumerate(((.12, .24, .54, .60, 1.75, 5, 2.8), (.31, .14, .54, .62, .92, 5, 2.7), (.43, -.07, .56, .60, .38, 5, 2.5))):       # three rows that lie over each other like a sode
        for i in (0, 4, 1, 3, 2):
            a = (i - 2) / 2 * sp / 2; r = A(q * cos(a), sin(a) * .92, 0); o = C + r * r_ + UP * (zz - .10 * k_ * 0); d = unit(r * tilt - UP)
            bark(o, d, unit(r + UP * tilt), L, W * (1 - .10 * abs(i - 2) / 2), pad if k_ < 2 else 'upper' + n, .16, .16, 70 + 10 * k_ + i + (5 if q < 0 else 0) * 20, 5, crack=1 if (i + k_) % 3 == 0 else 0, moss=(.9, .25, .0)[k_], thick=.05)
    # moss on the top of the shoulder
    pp = fib(520, .3 * q); pp = pp[pp[:, 2] > .10]; nn_ = pp * [1.0, 1.0, 1]; tuft(C + pp * [.41, .41, .250] + A(q * .06, 0, .055), nn_, pad, .075, .017, 5 + q, lean=(q * .35, 0, -.25))
    g = ball((.39, .39, .235), 18, 10).move(*(C + A(q * .06, 0, .05))); g.col[:, :3] = col_((MO0, MO1))(.3 + .7 * np.clip((g.v[:, 2] - C[2]) / .3, 0, 1)); add(g.use('cloth'), pad)
    for i, a in enumerate((-1.15, 2.6, 1.3)):
        r = A(q * cos(a), sin(a), 0); fern(C + r * .25 + UP * .24, r * .50 + UP, UP - r * .3, .52, pad, 6, i)
    for i, (a, rr) in enumerate(((-.5, .32), (.8, .30), (-1.5, .26))):
        r = A(q * cos(a), sin(a), 0); add(flower(C + A(q * .06, 0, .05) + r * rr + UP * .21, r * .5 + UP, .115, ((RO0, RO1), (RO1, WH), (RO0, RO1))[i]), pad)
    # upper arm and shin
    ua = unit(j['elbow'] - Sh)
    kf = unit(A(q * .16, -1, .05)); sh = unit(j['ankle'] - j['knee'])
    for i, a in enumerate((-.95, .95, 0)):
        c, s_ = cos(a), sin(a); r = unit(A(c * kf[0] - s_ * kf[1], s_ * kf[0] + c * kf[1], 0)); bark(j['knee'] - sh * (.02 if i < 2 else .06) + r * (.195 if i < 2 else .225), sh + r * .06, r, .50 if i < 2 else .56, .34 if i < 2 else .36, 'shin' + n, .20, .10, 130 + i + q, 4, crack=1 if i == 2 else 0)
    r = A(q * .25, 1, 0); bark(j['knee'] + r * .19 + UP * -.03, sh + r * .05, r, .50, .36, 'shin' + n, .22, .08, 136 + q, 4)
    bark(j['knee'] + kf * .17 + UP * .17, -UP + kf * .10, kf, .30, .34, 'shin' + n, .24, .22, 140 + q, 5, moss=.35, crack=1)     # the knee
    th = unit(j['knee'] - j['thigh']); r = unit(A(q * .75, -1, 0)); bark(j['thigh'] + th * .22 + r * .22, th + r * .02, r, .42, .40, 'thigh' + n, .22, .10, 144 + q, 5)
    pp = fib(150, q); pp = pp[(pp[:, 2] > .1)]; tuft(j['knee'] + pp * [.15, .15, .10] + UP * .16 + kf * .10, pp, 'shin' + n, .05, .013, 20 + q)
# the right forearm: thick roots under three plates; a fist
j = J[-1]; fd = unit(j['wrist'] - j['elbow'])
limb_(j['elbow'], j['wrist'], [(0, .155), (.35, .20), (.8, .175), (1.05, .15)], 'fore.R', 5, -1.3, seed=9, over=(0, 1.06))
ref = unit(np.cross(fd, A(0, 1, 0))); r1_ = unit(np.cross(ref, fd))
for i in range(4):
    a = 2 * pi * i / 4 + .4; r = ref * cos(a) + r1_ * sin(a); bark(j['elbow'] + fd * .06 + r * .165, fd + r * .10, r, .50, .33, 'fore.R', .20, .10, 150 + i, 4, crack=1 if i == 1 else 0)
m.shell(lambda c: lo(c.arm + 1.5, (c.fo - .8) * 30), .010, R1, None, mat='skin', relax=1)
g_, ax, pn = m.grip[-1]
for i in range(4):                                                        # knuckles of root
    p = g_ - pn * .115 + fd * .02 + ax * (i - 1.5) * .070; root([p - fd * .10, p - pn * .03, p + fd * .085 - pn * .005, p + fd * .10 + pn * .07], [.036, .044, .040, .026], 'hand.R', None, 7, i)

# ---------------------------------------------------------------- the hammer: a shaft of three roots, a head of knotted wood round an amber stone
at_ = lambda x, h, y: g_ + pn * x + ax * h + np.cross(ax, pn) * y       # in the fist: across, along the shaft, out of the hand
T_ = np.linspace(-.78, .86, 12)
for i in range(3):
    a = 2 * pi * i / 3 + 4.2 * T_; root(np.array([at_(.030 * cos(x), t, .030 * sin(x)) for x, t in zip(a, T_)]), [.042, .036, .036, .044], 'hand.R', (bark_c, root_c, bark_c)[i], 7, i, res=2)
add(ball((.085, .085, .075), 12, 8).aim(at_(0, -.80, 0), ax).paint(GO1).use('metal'), 'hand.R')
HC_ = 1.05                                                                # height of the head on the shaft
for i in range(9):                                                        # a barrel of roots that lies across the shaft and bulges round the stone
    a = 2 * pi * i / 9; tt = np.linspace(-1, 1, 7); r_ = .205 * (1 - .10 * tt ** 2) + .02 * (i % 2); an = a + .75 * tt
    root(np.array([at_(r * cos(x) * 1.0, HC_ + r * sin(x), t * .37) for r, x, t in zip(r_, an, tt)]), [.060, .088, .094, .088, .060], 'hand.R', bark_c, 8, i, .25, .80, 2)
for s_ in (1, -1):                                                        # its faces: rings of the year, bound in gold
    c = at_(0, HC_, s_ * .395); y_ = np.cross(ax, pn) * s_
    pf = [(0, -.03), (.262, -.03), (.272, .02), (.255, .055), (.20, .070), (0, .080)]; g = lathe(pf, 30, 2, 180).aim(c, y_, ax); rr = np.linalg.norm((g.v - c) - np.outer((g.v - c) @ y_, y_), axis=1); g.col[:, :3] = col_((K2, K3, '#c9a473'))(.5 + .42 * sin(rr * 150)); add(g.use('bone'), 'hand.R')
    add(ring(.268, .020, 34, 6).aim(c + y_ * .020, y_).paint(GO1).use('metal'), 'hand.R')
    for x in range(3):
        a = 2.1 * x + s_; P = np.array([c + y_ * .078 + (ax * cos(a + b) + pn * sin(a + b)) * r for r, b in ((.03, 0), (.09, .15), (.15, -.05), (.21, .12), (.25, .05))]); add(sweep(P, y_, .008 * np.array([.4, 1, 1, 1, 1.2]), .006, 0, 6, 0, True, .7).paint(GO1).use('metal'), 'hand.R')
for s_ in (1, -1):                                                        # the stone looks out on both sides
    c = at_(s_ * .275, HC_, 0); add(ball((.135, .135, .085), 18, 10).aim(c, pn * s_).paint(AM).use(GL), 'hand.R'); add(ball((.070, .070, .040), 12, 7).aim(c + pn * s_ * .055, pn * s_).paint(HOT).use(GH), 'hand.R'); add(ring(.142, .020, 26, 6).aim(c - pn * s_ * .005, pn * s_).paint(GO1).use('metal'), 'hand.R')
top_ = at_(0, HC_ + .26, 0); pp = fib(200, .2); pp = pp[pp @ ax > .05]; tuft(top_ + pp * .13, pp, 'hand.R', .055, .014, 31, lean=tuple(-ax * .1)); add(flower(top_ + ax * .10 - pn * .06, ax - pn * .6, .085, (RO0, RO1)), 'hand.R')

# ---------------------------------------------------------------- the shield: the left arm has grown into it. Modelled in front of him, then laid into the arm
SP = A(.40, -.92, 1.42)                                                   # where the fist stands behind it
gl, al, pl = m.grip[1]; Nl = np.cross(al, pl)


def into(g, bone='hand.L'):
    r = g.v - SP; g.v = gl + np.outer(-r[:, 0], pl) + np.outer(-r[:, 1], Nl) + np.outer(r[:, 2], al); return m.add(g, bone)


def sroot(P, r, cols=None, sides=9, seed=0, k0=.25, k1=.80, res=3):
    n0 = len(m.parts); root(P, r, 'hand.L', cols, sides, seed, k0, k1, res); g = m.parts.pop(); assert len(m.parts) == n0; into(g)


SW, SH_, SY = .56, .98, -1.10                                             # half width, half height, its front
sh_ = lambda x, z, y=0.0: A(SP[0] + x * SW, SY + .30 * (np.abs(x) ** 2.2) * SW + .06 * z * z - y, SP[2] + z * SH_)     # a curved wall: x, z in -1..1
wd_ = lambda z: np.interp(z, [-1, -.6, 0, .55, .85, 1], [.10, .60, .95, 1.0, .78, .30])
for i, x0 in enumerate(np.linspace(-.86, .86, 7)):                         # seven roots stand side by side
    zz = np.linspace(-1, 1, 9); P = [sh_(x0 * wd_(z) + .035 * sin(4 * z + i), z * (1.0 - .10 * abs(x0)), .02 * (i % 2)) for z in zz]; sroot(P, [.030, .078, .094, .098, .090, .060], (bark_c, root_c)[i % 2], 9, i)
for i, (z0, z1, sg) in enumerate(((-.66, .02, 1), (-.02, .62, 1), (-.62, .10, -1), (.06, .74, -1))):          # four that are plaited through them
    t = np.linspace(-1, 1, 11); P = [sh_(x * wd_(z0 + (z1 - z0) * (x * sg + 1) / 2) * .98, z0 + (z1 - z0) * (x * sg + 1) / 2, .085 + .045 * cos(x * .86 * 7 * pi / 2 * 1.0 + i * pi)) for x in t]; sroot(P, [.036, .058, .060, .058, .034], bark_c, 8, i + 3, .35, .95, 2)
k = np.linspace(-pi, pi, 40, endpoint=False); O = np.array([sh_(wd_(cos(a)) * np.sign(sin(a)) * min(1, abs(sin(a)) * 2.2) * 1.06, cos(a) * 1.0, .03) for a in k])
into(cord(O, np.tile(FRONT, (40, 1)), .050, 1, True, None, K2, 8, 'bone')); into(cord(O + A(0, -.045, 0), np.tile(FRONT, (40, 1)), .017, 1, True, None, GO1, 5, 'metal'))
c = sh_(0, .10, .13); into(ball((.215, .085, .235), 22, 12).move(*c).paint(K2).use('bone')); into(ball((.135, .080, .150), 18, 10).move(*(c + A(0, -.055, 0))).paint(AM).use(GL)); into(ball((.068, .045, .080), 12, 7).move(*(c + A(0, -.105, .01))).paint(HOT).use(GH))
t = np.linspace(0, 2 * pi, 30, endpoint=False); into(cord(c + np.stack([.150 * sin(t), -.060 + 0 * t, .168 * cos(t)], 1), FRONT, .017, 1, True, None, GO1, 6, 'metal'))
for i in range(8):                                                        # gold in the cracks, from the stone outwards
    a = 2 * pi * i / 8 + .25; P = np.array([c + A(sin(a + b) * r, -.02 + .05 * (r > .3) + .16 * max(0, r - .22), cos(a + b) * r * 1.2) for r, b in ((.17, 0), (.23, .10), (.30, -.05), (.37, .09), (.43, .02))]); into(sweep(P, FRONT, .010 * np.array([1.2, 1, .9, .6, .2]), .008, 0, 6, 0, True, .7).paint(GO1).use('metal'))
n0 = len(m.parts); q = np.random.default_rng(3); X = q.uniform(-.85, .85, 170); Z = q.uniform(.62, 1.0, 170) ; tuft(np.array([sh_(x * wd_(z), z, .09) for x, z in zip(X, Z)]), np.tile(unit(A(0, -1, .35)), (170, 1)), 'hand.L', .065, .015, 41)
for x, z, L in ((-.35, .92, .36), (.45, .95, .32)):
    fern(sh_(x, z, .08), A(x * .8, -.5, .8), A(0, -1, .5), L, 'hand.L', 7)
for x, z, r, c_ in ((.10, .86, .10, (RO0, RO1)), (.52, .70, .085, (RO1, WH)), (-.62, -.30, .08, (RO0, RO1))):
    m.add(flower(sh_(x * wd_(z), z, .13), A(x * .3, -1, .3), r, c_), 'hand.L')
for g in m.parts[n0:]:                                                    # what was made in front of him goes along
    r = g.v - SP; g.v = gl + np.outer(-r[:, 0], pl) + np.outer(-r[:, 1], Nl) + np.outer(r[:, 2], al)
j = J[1]; fl = unit(j['wrist'] - j['elbow'])                              # the forearm runs into the back of the shield
limb_(j['elbow'], gl + fl * .02, [(0, .155), (.4, .20), (.8, .19), (1, .20)], 'fore.L', 6, 1.3, seed=12)
for i in range(6):
    a = 2 * pi * i / 6; P = [SP + A(0, .16, 0), SP + A(.09 * cos(a), .06, .11 * sin(a)), SP + A(.20 * cos(a), -.04, .30 * sin(a)), sh_(.62 * cos(a), .52 * sin(a), -.07)]; sroot(P, [.095, .085, .065, .040], root_c, 8, i)
ref = unit(np.cross(fl, A(0, 1, 0))); r1_ = unit(np.cross(ref, fl))
for i in range(3):
    a = 2 * pi * i / 3 + .4; r = ref * cos(a) + r1_ * sin(a); bark(j['elbow'] + fl * .05 + r * .165, fl + r * .10, r, .46, .33, 'fore.L', .20, .10, 160 + i, 4, crack=1 if i == 2 else 0)

# ---------------------------------------------------------------- the helm: one stump, carved
HO = A(0, -.10, 2.90)                                                     # its middle
hel = lambda a, z: (lambda w: A(sin(a) * w[0], -cos(a) * (w[1] if cos(a) > 0 else w[2]), z))([np.interp(z, [-.36, -.24, -.05, .14, .30, .40], x) for x in ((.185, .225, .272, .290, .285, .300), (.225, .285, .305, .300, .280, .285), (.24, .28, .295, .295, .29, .30))])


def hsurf(a, z, h=0.0):
    p = hel(a, z); e = 1e-3; n = unit(np.cross(hel(a + e, z) - hel(a - e, z), hel(a, z + .01) - hel(a, z - .01))); n = n if n @ (p * [1, 1, 0]) > 0 else -n; return HO + p + n * h, n


def helm_part(field, a0, a1, z0, z1, h, na, nz, ridges=0.0, cols=bark_c, k=(.25, .85), edge=None, mat='bone', back=.05):
    """A piece of the helm: angles a0..a1 (functions of height allowed), heights z0..z1 (functions of the angle), thickness h."""
    U_, V_ = np.linspace(0, 1, na), np.linspace(0, 1, nz); rows = []; kk = []
    for v in V_:
        f = []; b = []
        for u in U_:
            a = a0 + (a1 - a0) * u; za, zb = z0(a) if callable(z0) else z0, z1(a) if callable(z1) else z1; z = za + (zb - za) * v; e = min(1, 6 * min(u, 1 - u) + .25, 7 * min(v, 1 - v) + .25)
            rr = ridges * abs(cos(a * 9 + .5 * sin(7 * z))) ** .7 * e; f.append(hsurf(a, z, h * e ** .5 + rr)[0]); kk.append((rr / max(ridges, 1e-6)) if ridges else v)
        for u in U_[::-3]:
            a = a0 + (a1 - a0) * u; za, zb = z0(a) if callable(z0) else z0, z1(a) if callable(z1) else z1; b.append(hsurf(a, za + (zb - za) * v, -back)[0]); kk.append(0)
        rows.append(np.array(f + b))
    g = _kit._stitch(rows, True, 180); kk = np.concatenate([kk, [0, 0]]); g.col[:, :3] = cols(k[0] + (k[1] - k[0]) * kk + field(g.v)); return add(g.use(mat), 'head')


zero = lambda v: 0 * v[:, 2]
g = rings([np.array([HO + hel(a, z) * .93 * [1, 1, 1] for a in np.linspace(0, 2 * pi, 28, endpoint=False)]) for z in (-.34, -.2, 0, .15, .27)], True).paint('#0f0a07').use('bone'); add(g, 'head')         # the dark inside
helm_part(zero, .98, 2 * pi - .98, -.36, .30, .018, 36, 8, .020)          # the stump round the back
helm_part(zero, -1.02, 1.02, lambda a: .055 + .10 * min(abs(a), .8) - .035 * np.exp(-(a / .16) ** 2), .30, .046, 23, 7, .020, k=(.30, .90))      # the brow, low in the middle: a stern look
for q in (1, -1):                                                         # cheeks, cut away to a slit under the brow, and a jaw in two layers
    helm_part(zero, q * .13, q * 1.02, lambda a: -.36 + .06 * abs(a), lambda a: -.062 + .115 * min(abs(a), .8), .032, 13, 8, .014, k=(.22, .75))
    helm_part(zero, q * .30, q * 1.10, lambda a: -.40 + .05 * abs(a), lambda a: -.16 + .05 * abs(a), .062, 11, 6, .012, k=(.30, .85))
    P = np.array([hsurf(q * a, .046 + .10 * min(a, .8) - .035 * math.exp(-(a / .16) ** 2), .046)[0] for a in np.linspace(.02, .98, 12)]); add(cord(P, FRONT, .013, 1, False, None, GO1, 5, 'metal'), 'head')         # gold under the brow
    P = np.array([hsurf(q * a, -.16 + .05 * a, .070)[0] for a in np.linspace(.31, 1.08, 9)]); add(cord(P, FRONT, .011, 1, False, None, GO1, 4, 'metal'), 'head')
helm_part(zero, -.15, .15, -.40, .10, .055, 7, 9, 0, k=(.45, .85))        # the ridge of the nose, one piece down to the chin
P = np.array([hsurf(0, z, .062)[0] for z in np.linspace(.06, -.36, 7)]); add(sweep(P, FRONT, .012 * np.array([.3, 1, 1.1, 1, 1, .8, .3]), .008, 0, 6, 0, True, .7).paint(GO1).use('metal'), 'head')
for pts in ([(-.55, .29), (-.47, .24), (-.56, .20), (-.46, .16)], [(.75, .10 - .24), (.82, -.20), (.74, -.26), (.80, -.32)], [(2.2, .27), (2.35, .20), (2.2, .12), (2.4, 0), (2.25, -.12)], [(-2.6, .26), (-2.45, .16), (-2.62, .05)]):
    x = np.linspace(0, len(pts) - 1, len(pts) * 3); a = np.interp(x, range(len(pts)), [p[0] for p in pts]); z = np.interp(x, range(len(pts)), [p[1] for p in pts]); PN = [hsurf(u, v, .062 if abs(u) < 1 else .040) for u, v in zip(a, z)]
    add(sweep(np.array([p[0] for p in PN]), np.array([p[1] for p in PN]), .010 * np.interp(np.linspace(0, 1, len(x)), [0, 1], [1.2, .3]), .007, 0, 6, 0, True, .7).paint(GO1).use('metal'), 'head')
for q, n in SIDES:                                                        # two deep amber lights
    ps = np.array([hsurf(q * a, -.004 + .105 * a, .010)[0] for a in np.linspace(.20, .74, 9)]); c = ps[4]; m.bone('eye' + n, c, c + UP * .08, 'head')
    add(sweep(ps, FRONT, .040 * np.array([.35, .75, .95, 1, .95, .82, .62, .40, .15]), .012, 0, 10, 0, True, .8).paint(AM).use(GL), 'eye' + n); add(sweep(ps[1:6] + FRONT * .010, FRONT, .018 * np.array([.4, 1, 1, .8, .3]), .008, 0, 8, 0, True, .8).paint(HOT).use(GH), 'eye' + n)
for n in ('mouth', 'shout'):
    m.bone(n, HO + A(0, -.3, -.15), HO + A(0, -.3, -.10), 'head')
for k_, (R_, z0, L, nn_) in enumerate(((.265, -.22, .27, 9), (.29, -.30, .26, 9))):    # the neck guard: two rows of bark, open in front
    for i in range(nn_):
        a = pi + (i / (nn_ - 1) - .5) * 4.1; r = A(sin(a), -cos(a), 0); bark(HO + A(0, .04, 0) + r * R_ + UP * z0 - A(0, 0, 0), -UP + r * (.62 + .2 * k_), r + UP * .5, L, .27, 'head', .16, .10, 180 + 10 * k_ + i, 3, crack=0, thick=.035, nt=6, nu=9)
pp = [(a, .31 - .012 * j) for j in range(3) for a in np.linspace(.05 * j, 2 * pi, 70)] + [(a, z) for z in (.25, .20, .14) for a in np.linspace(1.7 + z, 4.6 - z, 44)]; PN = [hsurf(a, z, .035) for a, z in pp]; tuft(np.array([p[0] for p in PN]), np.array([unit(p[1] + UP * .4) for p in PN]), 'head', .060, .015, 50)

# ---------------------------------------------------------------- the crown: living branches in blossom, small lanterns under them
CRB = HO + UP * .25; m.bone('crown', CRB, CRB + UP * .3, 'head'); q = np.random.default_rng(11); BL = []; LAN = []
g = lathe([(0, -.02), (.27, -.02), (.29, .03), (.20, .09), (0, .11)], 24, 2, 180).move(*(HO + UP * .27)).paint(K1).use('bone'); add(g, 'crown')
for i in range(12):
    ring_ = 0 if i < 7 else 1 if i < 11 else 2; a = 2 * pi * i / 7 + .25 if ring_ == 0 else 2 * pi * (i - 7) / 4 + .6; b = f'br{i}'; r = A(sin(a), -cos(a) * .80, 0) if ring_ < 2 else A(.05, .1, 0)
    out, hi_ = ((.92, .72), (.52, 1.08), (.06, 1.24))[ring_]; out *= 1 + .07 * sin(3 * i); hi_ *= 1 + .07 * cos(5 * i); p0 = CRB + r * (.19, .11, .0)[ring_]; w_ = np.cross(UP, r) * .05 * (-1) ** i; L = 1.0
    pts = np.array([p0, p0 + r * out * .16 + UP * hi_ * .28 + w_, p0 + r * out * .42 + UP * hi_ * .58 - w_, p0 + r * out * .72 + UP * hi_ * .82 + w_ * .6, p0 + r * out * .98 + UP * hi_])
    m.bone(b, p0, pts[2], 'crown'); m.soft.append(dict(bones=[b], w=.8, gain=.25, amp=1.1, phase=i * 1.3, axis=(cos(a), sin(a), 0), most=9)); root(pts, [.066, .050, .036, .023, .010], b, bark_c, 7, i, .35, .85, 2); C_ = spline(pts, 6)
    for x, sg in ((.46, 1), (.72, -1)):                          # side twigs
        p = C_[int(x * (len(C_) - 1))]; T = unit(C_[min(len(C_) - 1, int(x * len(C_)) + 2)] - p); s_ = unit(np.cross(T, UP) * sg + UP * .55 + T * .5 + q.normal(0, .18, 3)); e = p + s_ * .27 * (1.15 - x * .4); root([p, (p + e) / 2 + UP * .025, e], [.020, .014, .006], b, bark_c, 6, i, .4, .9, 2); BL += [(b, e, s_), (b, (p + e) / 2 + UP * .02, unit(s_ + UP)), (b, p + UP * .05, unit(UP - s_ * .5))]
    BL += [(b, pts[-1], unit(pts[-1] - pts[-2])), (b, pts[3] + UP * .03, UP)]
    if i in (0, 1, 3, 4, 6):
        LAN.append((b, C_[int(.66 * len(C_))], i))
mid = CRB + UP * .15
for i, (b, p, d) in enumerate(BL):                                        # at every end a flower and dark leaves round it
    o_ = unit(p - mid); c = ((RO0, RO1), (RO1, WH), (RO1, '#f3c3cf'))[i % 3]; L_ = []
    if i % 5 != 2:
        add(flower(p + o_ * .07, unit(o_ + d * .2 + q.normal(0, .15, 3)), q.uniform(.120, .175), c), b)
    for x in range(3):
        e = unit(o_ * .55 + q.normal(0, .75, 3)); L_.append(lens_(p - d * .03 + e * .025, e, unit(o_ + UP * .6 + q.normal(0, .3, 3)), q.uniform(.23, .32), q.uniform(.13, .17), LE0, (LE1, LE2, LE1)[x % 3], .10, .06))
    add(many(L_), b)
for i, (b, p, i_) in enumerate(LAN):                                      # lanterns: a gold cage round a drop of light
    n = f'lan{i}'; m.bone(n, p, p - UP * .3, b); m.soft.append(dict(bones=[n], w=.35, gain=.8, amp=3.0, phase=i * 1.7, axis=(1, .3, 0), most=30)); c = p - UP * .25; add(tube(np.array([p, c + UP * .07]), .006, 5, 1, sharp=180).paint(GO0).use('metal'), n)
    add(ball((.044, .044, .058), 12, 8).move(*c).paint(AM).use(GL), n); add(lathe([(0, .085), (.020, .080), (.058, .050), (.052, .044), (0, .050)][::-1], 14, 1, 180).move(*c).paint(GO1).use('metal'), n); add(lathe([(0, -.075), (.030, -.066), (.044, -.045), (0, -.040)], 12, 1, 180).move(*c).paint(GO1).use('metal'), n)
    for x in range(3):
        t = 2 * pi * x / 3; e = A(cos(t), sin(t), 0); add(tube(np.array([c + e * .050 + UP * .046, c + e * .062, c + e * .038 - UP * .050]), .006, 3, 1, sharp=180).paint(GO1).use('metal'), n)

# ---------------------------------------------------------------- the cape: wisteria and ivy down his back
VN = []
for i in range(9):
    x = (i - 4) / 4; o = A(x * .78, .30 + .12 * (1 - x * x), 2.66 - .13 * x * x); L = (1.55, 1.95, 1.75, 2.10, 1.90)[abs(i - 4)] * (1 if i % 2 else .94); sp = A(x * .16, .22, 0)
    t = np.linspace(0, 1, 13); P = o + np.outer(-t * L, UP) + np.outer(1 - (1 - t) ** 2.2, sp) + np.outer(.03 * sin(5 * t + i), A(1, 0, 0)); bs = [f'vn{i}{c}' for c in 'ab']; m.bone(bs[0], P[0], P[6], 'chest'); m.bone(bs[1], P[6], P[-1], bs[0]); m.soft.append(dict(bones=bs, w=.42, gain=.55, amp=1.6, phase=i * .9, axis=(1, 0, 0), most=26)); VN.append(bs)
    bn = lambda k: bs[0] if k < .5 else bs[1]
    k = np.concatenate([np.repeat(np.linspace(0, 1, 13), 5), [0, 1]]); g = tube(P, np.linspace(.024, .008, 13), 5, 1, cap='flat', sharp=180).paint(R1).use('bone'); u1 = smoothstep(k[:len(g.v)], .42, .58); g.w = ('map', {bs[0]: 1 - u1, bs[1]: u1}, 0); add(g)
    G_ = {bs[0]: [], bs[1]: []}
    for j_ in range(24):                                                  # ivy: broad dark leaves like tiles
        k = (j_ + .5) / 24; p = np.array([np.interp(k, t, P[:, c]) for c in range(3)]); sg = (-1) ** j_; out = A(x * .35, 1, .15); G_[bn(k)].append(lens_(p + out * .02, A(sg * q.uniform(.5, 1.0), .22, -.75), out + q.normal(0, .16, 3), q.uniform(.17, .23), q.uniform(.13, .17), LE0, (LE1, LE2, LE1, LE1)[j_ % 4], .09, .05))
    for b in bs:
        add(many(G_[b]), b)
    if i % 2 == 0 or i in (3, 5):                                         # racemes of wisteria hang over the ivy
        for k0, LL, dx in ((.10, .52, .06), (.46, .46, -.05)) + (((.74, .40, .03),) if i % 2 == 0 else ()):
            p = np.array([np.interp(k0, t, P[:, c]) for c in range(3)]) + A(dx + x * .02, .085, 0); fl_ = []; pal = col_((WI2, WI1, WI0))
            for y in range(26):
                h = (y + .5) / 26; a = 2.4 * y; rr = .085 * (1 - h) ** .8 + .010; e = A(cos(a), sin(a), 0); c_ = '#%02x%02x%02x' % tuple(int(max(0, min(1, v)) * 255) for v in (np.array(pal(np.array([h]))[0]) ** (1 / 2.2) if False else [np.interp(h, [0, .5, 1], [int(z[s:s + 2], 16) / 255 for z in (WI2, WI1, WI0)]) for s in (1, 3, 5)]))
                fl_.append(lens_(p + e * rr * .35 - UP * h * LL, e + A(0, 0, -.55), e * .5 + UP, .062 * (1.15 - .6 * h), .052 * (1.15 - .6 * h), WI1 if h < .6 else WI0, c_, .22))
            add(many(fl_), bn(k0 + .1))


# ---------------------------------------------------------------- how he stands
def stand_(deep=.05, lean=4, at=(0, 0), turn=0, feet=((.56, -.22, 14), (-.62, .20, -26)), head=(0, 0), twist=0, side=0, up=0.0):
    p = {'hips': dict(rot=(lean * .4, side, turn), loc=(at[0], at[1], up - deep)), 'spine': (lean * .3, 0, twist * .4), 'chest': (lean * .3, 0, twist * .6), 'neck': (0, 0, 0), 'head': (-lean * .7 + head[0], 0, -(turn + twist) * .8 + head[1]), 'shout': dict(scale=.001)}
    z = P_['ankle'][2]
    for (x, y, w), n, q_ in zip(feet, ('.L', '.R'), (1, -1)):
        m.place(p, 'leg' + n, (x, y, z + up), (q_ * .55, -1, .1), w)
    return p


def arms(p, sh=(.94, -.64, 1.42), face=46, tilt=4, ham=(-.93, -.62, 1.58), shaft=(-.05, .10, 1), palm=(1, .25, 0), lpole=(1, .3, -.5), rpole=(-1, .4, -.6)):
    """The shield: place of the fist, where its front looks (degrees from forward, + = to his left), how far its top leans back. The hammer: fist, shaft, palm."""
    x, t_ = math.radians(face), math.radians(tilt); N = A(sin(x), -cos(x), 0); up_ = unit(UP * cos(t_) - N * sin(t_)); m.hold(p, 1, A(*sh), up_, A(-cos(x), -sin(x), 0), lpole); m.hold(p, -1, A(*ham), unit(A(*shaft)), A(*palm), rpole)
    return p


READY = arms(stand_())
m.stance(READY)
m._dress()
def lighten(g, k):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    if g.w[0] != 'map' or sum(len(q) - 2 for q in g.f) < 420:
        return
    v0, w0 = g.v.copy(), g.w[1]
    g.decimate(int(sum(len(q) - 2 for q in g.f) * k))
    kd = KDTree(len(v0))
    for i, p in enumerate(v0):
        kd.insert(p, i)
    kd.balance()
    near = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)



def trim_(g, k):
    """lighten() for small parts too."""
    v0, w0 = g.v.copy(), g.w[1]; g.decimate(int(sum(len(q) - 2 for q in g.f) * k)); kd = KDTree(len(v0)); [kd.insert(p, i) for i, p in enumerate(v0)]; kd.balance(); near = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)


for g in m.parts:
    c_ = sum(len(q) - 2 for q in g.f)
    if g.mat == 'skin' and g.w[0] == 'map':
        lighten(g, .22)
    elif g.mat == 'bone' and g.w[0] == 'map' and 'spine' in g.w[1] and c_ > 180:
        trim_(g, .50)
    elif g.mat == 'bone' and g.w[0] != 'map' and c_ > 150 and g.w[1][0][:2] not in ('br', 'ey'):
        g.decimate(int(c_ * (.56 if c_ > 240 else .74)))
    elif g.mat == 'metal' and c_ > 240:
        g.decimate(int(c_ * .6))

# ---------------------------------------------------------------- effects: roots and bark that are really there, leaves and lines of light
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float); return m.bone(n, p, p + unit(d) * L, 'root')


def plume(p, d, nr, L, W, c0=HOT, c1=AM, al=1.0):
    """A flat leaf of light."""
    d = unit(d); s_ = unit(np.cross(d, nr)); t = np.linspace(0, 1, 7); w = W * np.array([.06, .62, 1, .92, .66, .34, .0]); P = np.asarray(p) + np.outer(t * L, d)
    v = np.vstack([P - s_ * w[:, None], P, P + s_ * w[:, None]]); col = np.vstack([np.column_stack([np.tile(rgb(c), (7, 1)), np.full(7, a)]) for c, a in ((c1, al * .60), (c0, al), (c1, al * .60))])
    return Geo(v, [(r * 7 + j, r * 7 + j + 1, (r + 1) * 7 + j + 1, (r + 1) * 7 + j) for r in range(2) for j in range(6)], col, 'fx', 180)


def crackle(P, w, c0=HOT, c1=AM):
    """A line of light that lies on the ground along P."""
    P = np.asarray(P, float); n_ = len(P); T = np.gradient(P, axis=0); S_ = np.cross(T, UP); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-9; w = w * np.interp(np.linspace(0, 1, n_), [0, .15, .8, 1], [.4, 1, .8, 0])[:, None]
    v = np.vstack([P - S_ * w, P - S_ * w * .3, P + S_ * w * .3, P + S_ * w]); col = np.vstack([np.column_stack([np.tile(rgb(c), (n_, 1)), np.full(n_, a)]) for c, a in ((c1, 0), (c0, 1), (c0, 1), (c1, 0))])
    return Geo(v, [(r * n_ + j, r * n_ + j + 1, (r + 1) * n_ + j + 1, (r + 1) * n_ + j) for r in range(3) for j in range(n_ - 1)], col, 'fx', 180)


qf = np.random.default_rng(21); HITP = A(-.30, -1.78, .02); END = A(0, -6.0, 0); UPF = unit(A(0, -.65, .76))
fxb('fx_slam', HITP); m.add(disc_ring(.95, .26, 48, HOT, AM, 1, 0).move(*(HITP + UP * .02)), 'fx_slam'); fxb('fx_burst', HITP + UP * .3); m.add(star(1.15, 8, .16, '#ffffff', AM).aim(HITP + UP * .35, UPF, UP), 'fx_burst')
way = lambda t: HITP + (END - HITP) * t + A(.42 * sin(t * 7.5) * sin(pi * min(1, t * 1.02)), 0, 0)
HUMP = []
for i in range(3):                                                        # the ground glows where the roots run
    t = np.linspace(i / 3, min(1, (i + 1.15) / 3), 14); n = fxb(f'fx_run{i}', way(i / 3), END - HITP); m.add(crackle(np.array([way(x) + UP * .025 for x in t]), .16), n); HUMP.append(n)
ARCH = []
for i in range(8):                                                        # roots that leap from the floor like the back of a snake
    t = .06 + .80 * i / 7; c = way(t); d = unit(way(t + .05) - way(t - .03)); s_ = np.cross(UP, d) * (.12 if i % 2 else -.12); h = (.34, .46, .40, .52)[i % 4]; n = fxb(f'fx_arch{i}', c * [1, 1, 0]); ARCH.append(n)
    for k_, (dx, r_) in enumerate(((0, .115), (.16, .070))):
        sd_ = np.cross(UP, d) * dx * (1 if i % 2 else -1); root([c - d * .46 + s_ + sd_ - UP * .12, c - d * .26 + s_ * .5 + sd_ + UP * h * .72, c + sd_ + UP * h * (1 - .25 * k_), c + d * .26 - s_ * .5 + sd_ + UP * h * .66, c + d * .48 - s_ + sd_ - UP * .12], [r_ * .8, r_, r_ * 1.05, r_ * .9, r_ * .5], n, bark_c, 6, i + k_, .3, .9)
    m.add(lens_(c + UP * h * 1.05, unit(d * .3 + UP + np.cross(UP, d) * .4), d, .22, .12, LE0, LE2), n)
THORN = []
for i in range(9):                                                        # the ring of thorns closes over the enemy
    a = 2 * pi * i / 9 + .2; r = A(sin(a), -cos(a), 0); tw = np.cross(UP, r); R_ = 1.12; h = (1.85, 1.45, 2.10)[i % 3]; n = fxb(f'fx_thorn{i}', END + r * R_); THORN.append((n, r)); c = END + r * R_
    root([c - UP * .15 + r * .10, c + UP * h * .28 + r * .16 + tw * .06, c + UP * h * .62 - r * .06 + tw * .14, c + UP * h * .88 - r * .42 + tw * .16, c + UP * h - r * .80 + tw * .10], [.17, .155, .115, .066, .012], n, bark_c, 8, i, .25, .85, 3)
    for k in (.36, .58, .78):                                             # prickles on its back, golden
        p = c + UP * h * k + r * (.24 - .44 * max(0, k - .4)) + tw * .10; m.add(lathe([(0, 0), (.036, .0), (.022, .08), (0, .19)], 7, 1, 180).aim(p, r + UP * .5).paint(GO1).use('metal'), n)
    m.add(flower(c + UP * h * .52 + r * .16 - tw * .02, r + UP * .4 - tw * .5, .12, ((RO0, RO1), (RO1, WH), (RO0, '#e3a3b4'))[i % 3]), n)
E0 = END + UP * 1.15
fxb('fx_star', E0); m.add(star(2.1, 8, .13, '#ffffff', AM).aim(E0, UPF, UP), 'fx_star'); fxb('fx_ring0', END + UP * .04); m.add(disc_ring(1.75, .30, 64, HOT, AM, 1, 0).move(*(END + UP * .04)), 'fx_ring0'); fxb('fx_ring1', E0); m.add(disc_ring(1.20, .16, 56, '#ffffff', RO1, 1, 0).aim(E0, UPF, UP), 'fx_ring1')
FLY = []
for i in range(12):                                                       # blossoms fly off
    d = unit(A(cos(2.4 * i), -.1 + .6 * sin(2.4 * i), .55 + .9 * ((i * 7) % 5) / 5)); n = fxb(f'fx_fly{i}', E0, d); c = ((RO0, RO1), (RO1, WH), (RO0, '#e3a3b4'))[i % 3]
    m.add(flower(E0, d + A(0, -.4, .3), .13, c) if i % 2 == 0 else lens_(E0, d, A(.2, -1, .5), .26, .15, LE0 if i % 4 == 1 else RO0, LE2 if i % 4 == 1 else RO2, .10, .08), n); FLY.append((n, d))
# the wall of plaited trunks (defend), on a bow before him; leaves of light hang in its meshes
WR, WC = 1.72, A(.10, .30, 0); wa = lambda a, z, r=0.0: WC + A((WR + r) * sin(a), -(WR + r) * cos(a), z)
WALL = [fxb(f'fx_wall{i}', wa((0, -.62, .62)[i], 0)) for i in range(3)]; grp = lambda a: WALL[0 if abs(a) < .36 else 1 if a < 0 else 2]
for i in range(7):
    a0 = (i - 3) * .31; H_ = 2.75 - .13 * abs(i - 3) + .12 * (i % 2); zz = np.linspace(-.12, H_, 9)
    for sg in (1, -1):
        root([wa(a0 + sg * .165 * sin(zz_ * 2.35 + .4), zz_, sg * .055 * cos(zz_ * 2.35 + .4)) for zz_ in zz], [.115, .100, .092, .084, .072, .030], grp(a0), (bark_c, root_c)[(i + (sg > 0)) % 2], 7, i, .3, .9, 2)
    p = wa(a0 + .165 * sin(H_ * 2.35 + .4), H_ + .03); m.add(flower(p, A(sin(a0), -cos(a0), .8), .13, ((RO0, RO1), (RO1, WH))[i % 2]), grp(a0))
    for x in range(3):
        e = unit(A(sin(a0) + qf.normal(0, .5), -cos(a0) + qf.normal(0, .5), qf.uniform(-.2, .9))); m.add(lens_(p - UP * .05, e, UP + e * .3, .25, .13, LE0, LE2, .1, .05), grp(a0))
LIT = [fxb(f'fx_lit{i}', wa((0, -.62, .62)[i], 1.4)) for i in range(3)]
for i in range(7):
    for z in (.62, 1.95) if i % 2 else (1.28, 2.45):
        a0 = (i - 3) * .31; a_ = a0 + (.155 if i % 2 else 0); r = A(sin(a_), -cos(a_), 0); m.add(plume(wa(a_, z - .22, .02), UP + A(.15 * (-1) ** i, 0, 0), r, .48, .125, HOT, AM), LIT[0 if abs(a_) < .36 else 1 if a_ < 0 else 2])
WP = wa(0, 1.55, .16); fxb('fx_ping', WP); m.add(star(1.25, 8, .15, '#ffffff', AM).aim(WP, UPF, UP), 'fx_ping'); fxb('fx_wave', WP); m.add(disc_ring(1.0, .20, 56, HOT, AM, 1, 0).aim(WP, UPF, UP), 'fx_wave')
fxb('fx_plant', A(.62, -1.05, .03)); m.add(disc_ring(1.0, .24, 48, HOT, AM, .95, 0).move(.62, -1.05, .03), 'fx_plant')
# the sapling and the bark that closes over it (summon)
fxb('fx_sap', A(0, 0, 0)); root([(0, 0, -.05), (.03, -.02, .35), (-.02, .01, .75), (.02, 0, 1.15)], [.060, .045, .032, .012], 'fx_sap', bark_c, 8, 0, .4, .95)
for i in range(7):
    a = 2.4 * i; z = .45 + .11 * i; e = A(cos(a), sin(a), .65); m.add(lens_(A(0, 0, z), e, UP - e * .4, .34 - .025 * i, .17, LE1, '#9cc27a', .1, .08), 'fx_sap')
m.add(flower(A(.02, 0, 1.16), A(0, -.5, 1), .14, (RO1, WH)), 'fx_sap'); fxb('fx_halo', A(0, 0, .75), FRONT); m.add(star(1.3, 10, .12, HOT, AM, .85).aim(A(0, .12, .8), unit(A(0, -.9, .4)), UP), 'fx_halo')
SLAB = []
for i in range(8):
    a = 2 * pi * (i + .5) / 8; r = A(sin(a), -cos(a), 0); n = fxb(f'fx_slab{i}', r * 1.36); SLAB.append((n, a)); n0 = len(m.parts); bark(r * (1.36 + .05 * (i % 2)) - UP * .05, UP - r * .10, r, 3.15 + .2 * (i % 3), 1.34, n, .22, .10, 300 + i, 7, crack=i % 2, moss=.12, thick=.09, nt=9, nu=11, top=.96)
fxb('fx_dirt', A(0, 0, .04)); m.add(disc_ring(1.85, .34, 64, HOT, AM, .95, 0).move(0, 0, .04), 'fx_dirt')
SPI = []
for i in range(2):                                                        # two ribbons of light wind up round the trunk
    t = np.linspace(0, 1, 34); a = 2 * pi * (1.35 * t) + pi * i; P = np.stack([1.62 * sin(a), -1.62 * cos(a), .15 + 3.1 * t], 1); w = .085 * sin(pi * np.clip(t * .96 + .02, 0, 1)); v = np.vstack([P - np.outer(w, UP), P, P + np.outer(w, UP)]); n = fxb(f'fx_spi{i}', A(0, 0, .1)); SPI.append(n)
    m.add(Geo(v, [(r_ * 34 + j, r_ * 34 + j + 1, (r_ + 1) * 34 + j + 1, (r_ + 1) * 34 + j) for r_ in range(2) for j in range(33)], np.vstack([np.column_stack([np.tile(rgb(c), (34, 1)), np.full(34, al)]) for c, al in ((AM, 0), (HOT, 1), (AM, 0))]), 'fx', 180), n)


# ---------------------------------------------------------------- moves
def live(a, f):
    for n in ('.L', '.R'):                                                # the shoulders turn a part of the way with the arms
        a.turn('pad' + n, a.d('chest').to_quaternion().slerp(a.d('upper' + n).to_quaternion(), .20))


eyes = lambda K, *k: [show(K, 'eye' + n, *[(f, (1, 1, v)) if np.isscalar(v) else (f, v) for f, v in k]) for _, n in SIDES]
BREATH = arms(stand_(.075, 5.5, head=(1.5, 3)), (.945, -.65, 1.40), 45, 4, (-.94, -.63, 1.555), (-.045, .09, 1))
K = {}; eyes(K, (0, 1), (40, 1), (43, .1), (46, 1), (96, 1))
m.play('idle', 96, {0: READY, 48: BREATH}, K, live, loop=True, step=3)

SLAM, HIT, ATT = 29, 44, 90
RAISE = arms(stand_(.02, -7, (0, .10), -10, twist=-16, head=(-4, 0)), (.86, -.72, 1.52), 40, 4, (-1.18, -.05, 2.62), (-.30, .52, .80), (.8, .6, 0), rpole=(-1, .3, -.2))
TOP = arms(stand_(-.02, -10, (0, .14), -14, twist=-20, head=(-6, 0)), (.88, -.66, 1.56), 46, 4, (-1.12, .02, 2.82), (-.24, .62, .74), (.8, .6, 0), rpole=(-1, .3, -.2))
SLM = arms(stand_(.32, 30, (0, -.42), 10, ((.62, -.62, 14), (-.66, .32, -30)), twist=16, head=(6, 0)), (.98, -.62, 1.10), 62, 0, (-.42, -1.18, .92), (.12, -.62, -.72), (.9, .1, .2), rpole=(-1, .2, .3))
REST_ = arms(stand_(.27, 25, (0, -.38), 8, ((.62, -.62, 14), (-.66, .32, -30)), twist=13, head=(-10, 0)), (1.00, -.62, 1.15), 60, 0, (-.42, -1.14, .95), (.12, -.62, -.70), (.9, .1, .2), rpole=(-1, .2, .3))
LIFT = arms(stand_(.10, 8, (0, -.12), -2, ((.60, -.45, 14), (-.64, .24, -28))), (.80, -.78, 1.38), 36, 4, (-1.00, -.78, 1.45), (-.05, -.35, .93), (1, .25, 0))
K = {}; eyes(K, (0, 1), (16, 1.25), (SLAM, 1.7), (HIT, 1.7), (62, 1.1), (ATT, 1))
show(K, 'fx_slam', (SLAM - 1, .2), (SLAM + 5, 1.15), (SLAM + 10, 1.5), (SLAM + 13, 0)); show(K, 'fx_burst', (SLAM - 1, .3), (SLAM + 2, 1.2), (SLAM + 6, .7), (SLAM + 10, 0))
for i, n in enumerate(HUMP):
    f = SLAM + 1 + 4 * i; show(K, n, (f, (1, .05, 1)), (f + 5, (1, 1, 1)), (56, (1, 1, 1)), (64, (.05, 1, .05)))
for i, n in enumerate(ARCH):
    f = SLAM + 1 + round(1.45 * i); show(K, n, (f, (.7, .05, .7)), (f + 4, (1, 1.18, 1)), (f + 7, 1), (60 + i, 1), (68 + i, (.8, .04, .8)))
for i, (n, r) in enumerate(THORN):
    f = HIT - 4 + i % 3; ax_ = np.cross(UP, r); o = lambda d: tuple(np.degrees(ax_ * math.radians(d)))
    show(K, n, (f, (.7, .05, .7), (0, 0, 0), o(24)), (f + 5, (1, 1.14, 1), (0, 0, 0), o(6)), (f + 9, 1, (0, 0, 0), o(0)), (64 + i % 3, 1, (0, 0, 0), o(0)), (74 + i % 3, (.7, .04, .7), (0, 0, 0), o(18)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.25), (HIT + 6, .8), (HIT + 12, 0)); show(K, 'fx_ring0', (HIT - 3, .2), (HIT + 5, 1.15), (HIT + 11, 1.4), (HIT + 14, 0)); show(K, 'fx_ring1', (HIT, .2), (HIT + 7, 1.25), (HIT + 12, 1.6), (HIT + 15, 0))
for i, (n, d) in enumerate(FLY):
    s_ = 1.15 + .3 * (i % 3); f = HIT + i % 4; sw = .22 * (-1) ** i
    show(K, n, (f, .4, (0, 0, 0), (0, 0, 0)), (f + 7, 1.2, tuple(d * s_), (60, 60 * i, 90)), (f + 17, 1.1, tuple(d * 1.3 * s_ + A(sw, 0, -.25)), (130, 60 * i + 80, 200)), (f + 28, 1, tuple(d * 1.4 * s_ + A(-sw, 0, -.95)), (190, 60 * i + 160, 300)), (f + 33, 0, tuple(d * 1.45 * s_ + A(0, 0, -1.3)), (220, 60 * i + 190, 340)))
m.play('attack', ATT, {12: RAISE, 20: TOP, 22: TOP, SLAM: SLM, SLAM + 4: SLM, 50: REST_, 58: REST_, 74: LIFT}, K, live, step=1, hit=HIT)

DEF, GA, GB = 76, 15, 52
HEAVE = arms(stand_(.02, -4, (0, .10), -6, twist=-8), (.62, -.86, 1.78), 12, 6, (-1.10, -.42, 1.62), (-.22, .10, .97))
SETP = arms(stand_(.26, 15, (0, -.05), 4, ((.60, -.30, 14), (-.66, .36, -28)), twist=4, head=(-3, 0)), (.42, -1.00, 1.00), 6, 0, (-1.10, -.38, 1.42), (-.22, .20, .95))
PRESS = arms(stand_(.33, 10, (0, .12), 4, ((.60, -.30, 14), (-.66, .36, -28)), twist=4, head=(2, 0)), (.42, -.93, 1.00), 6, 5, (-1.12, -.26, 1.34), (-.22, .22, .95))
K = {}; eyes(K, (0, 1), (GA, 1.3), (33, 1.2), (36, 1.8), (44, 1.2), (DEF, 1))
show(K, 'fx_plant', (GA - 4, .3), (GA + 2, 1.1), (GA + 7, 1.45), (GA + 10, 0))
for i, n in enumerate(WALL):
    f = GA - 4 + 2 * (i > 0); show(K, n, (f, (.9, .03, .9)), (f + 7, (1, 1.07, 1)), (f + 10, 1), (34, 1), (36, (1, .97, 1), (0, .07, 0)), (42, 1, (0, 0, 0)), (GB + 1, 1), (GB + 10, (.9, .03, .9)))
for i, n in enumerate(LIT):
    f = GA + 4 + 2 * i; show(K, n, (f, .15), (f + 5, 1.1), (f + 8, 1), (34, 1), (37, 1.35), (44, 1), (GB - 2, 1), (GB + 3, 0))
show(K, 'fx_ping', (33, .2), (36, 1.25), (40, .8), (45, 0)); show(K, 'fx_wave', (34, .2), (40, 1.2), (44, 1.6), (47, 0))
m.play('defend', DEF, {7: HEAVE, GA - 3: SETP, 32: SETP, 36: PRESS, 44: SETP, GB: SETP}, K, live, step=1, guard=(GA, GB))

SUM = 80
CURL = arms(stand_(.34, 14, (0, .06), 0, ((.42, -.10, 10), (-.46, .14, -16)), head=(14, 0)), (.40, -.78, 1.30), 4, 0, (-.62, -.62, 1.35), (.10, .10, 1))
OPEN = arms(stand_(-.02, -9, (0, .04), 0, ((.62, -.24, 14), (-.66, .20, -26)), head=(-8, 0)), (1.02, -.52, 1.72), 52, 4, (-1.22, -.40, 1.95), (-.30, .10, .95), rpole=(-1, .4, -.3))
K = {}
for f, v in ((0, .004), (19, .004), (20, 1), (SUM, 1)):
    K.setdefault(f, {})['hips'] = dict(scale=(v,) * 3, loc=(0, 0, 0 if v == 1 else -4))
show(K, 'crown', (0, 1), (19, 1), (20, .05), (21, .06), (34, 1.10), (39, .97), (44, 1), (SUM, 1)); eyes(K, (0, .02), (48, .02), (51, 2.0), (56, 1.2), (60, 1.6), (SUM, 1))
show(K, 'fx_sap', (1, (.3, .05, .3)), (7, (.8, .75, .8)), (10, (.85, .72, .85)), (16, (1.35, 1.55, 1.35)), (21, (1.5, 1.9, 1.5)), (22, 0)); show(K, 'fx_halo', (3, .2), (9, .8), (15, 1.15), (20, 0)); show(K, 'fx_dirt', (0, .1), (6, .45), (10, .5), (17, 1.0), (22, 1.35), (25, 0))
for i, (n, a) in enumerate(SLAB):
    r = A(sin(a), -cos(a), 0); ax_ = np.cross(UP, r); o = lambda d: tuple(ax_ * d); f = 9 + i % 4; g_f = 44 + (i * 3) % 5
    show(K, n, (f, (.75, .03, .9), (0, 0, 0), o(12)), (f + 9, (1, 1.03, 1), (0, 0, 0), o(0)), (f + 12, 1, (0, 0, 0), o(0)), (g_f, 1, (0, 0, 0), o(0)), (g_f + 4, 1, (0, 0, 0), o(16)), (g_f + 12, (1, .96, 1), (0, 0, 0), o(82)), (g_f + 15, (.9, .9, .9), (0, 0, 0), o(84)), (g_f + 22, (.3, .03, .3), (0, 0, 0), o(86)))
for i, n in enumerate(SPI):
    show(K, n, (22, (1, .05, 1), (0, 0, 0), (0, 0, 0)), (32, (1, 1, 1), (0, 0, 0), (0, 0, 110)), (40, (1.05, 1, 1.05), (0, 0, 0), (0, 0, 200)), (46, (1.25, 1, 1.25), (0, 0, 0), (0, 0, 260)), (48, 0, (0, 0, 0), (0, 0, 280)))
show(K, 'fx_plant', (56, .2, (-.62, 1.05, 0)), (62, 1.5, (-.62, 1.05, 0)), (66, 2.0, (-.62, 1.05, 0)), (69, 0, (-.62, 1.05, 0)))
m.play('summon', SUM, {0: CURL, 45: CURL, 55: OPEN, 63: OPEN}, K, live, step=1)

CARD = dict(clip='idle', frame=0, yaw=16, pitch=-6, zoom=1.09, shift=(0, 0))
if '--count' in sys.argv:
    t_ = sorted(((sum(len(f_) - 2 for f_ in g.f), g.mat, list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])
    print(sum(x[0] for x in t_), t_[:45]); sys.exit()
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', -16, 4), ('body', 165, 8), ('head', 22, 3), ('chest', 10, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#241a12', ao=0 if '--draft' in sys.argv else .38, soft=1)

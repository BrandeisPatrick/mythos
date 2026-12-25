"""Embrath, Ash-Wing Squire: a lean figure in a long coat of overlapping red scales, sealed in a helmet shaped like a young dragon's head with
embers behind the visor. The blade of the glaive is a folded dragon wing: five fingers on one wrist. It opens when it strikes and when it guards.

* `H` is the dragon head as one surface (station s along the skull, angle p round it); every helmet plate is a `pan` cut from it.
* `web` stretches skin between ribs: glaive wing, ear fins, crest. `fan(a, f)` turns the five fingers: 0 folded blade, 1 open wing.
* `clasp` keeps the second hand on the shaft.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human
from forge import _stitch

m = Human('embrath', 'Embrath, Ash-Wing Squire', H=1.9, build=dict(BUILD['m'], wide=.95, heads=7.5), deck='Dragon', role='small', attribute='FIRE',
          type='Dragon', level=4, atk=1800, defense=1200, accent='#ff7a2e', range='melee', reach=2.9,
          lore='The wing on the glaive belonged to the dragon this squire was sworn to serve, and it still opens at the scent of an enemy. '
               'Those who drove the two of them back that day went home victorious, and burned in their beds.')
U = m.U
m.budget = 120000
D0, D1, D2, D3 = '#4a0a12', '#96161f', '#cf2f2c', '#ff7d58'               # crimson, dark to light
W0, W1 = '#5a2029', '#7c2a30'                                             # wine cloth under the scales
K0, K1, K2 = '#2a2126', '#4d3f45', '#85747a'                              # ash horn
S0, S1 = '#8d7f7c', '#e6dad0'                                             # ash silver, the trim
E0, E1, E2 = '#ff5a14', '#ff9a2e', '#ffe08a'                              # embers
TRIM = '#dccbbd'

m.hands(left=88, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet


def add(g, bone, mirror=False):
    m.add(g, bone)
    if mirror:
        m.add(g.mirrored(), bone.replace('.L', '.R') if bone.endswith('.L') else bone)


def table(xs, ys):
    return lambda x: np.interp(x, np.linspace(xs[0], xs[-1], 200), pchip(xs, ys, np.linspace(xs[0], xs[-1], 200)))


def pan(S, nu, nv, t, out, sink=.02, us=None, vs=None, e=.012):
    """A smooth plate: the patch S(u, v), u and v from 0 to 1, lifted by t, its rim rolled down to -sink. out = a point inside (normals look away
    from it). -> Geo with .uu, .vv and .edge(side) = (points, normals) of a border."""
    pad = lambda n: np.concatenate([[0, 0, e], np.linspace(0, 1, n + 2)[1:-1], [1 - e, 1, 1]])
    u, v = pad(nu) if us is None else us, pad(nv) if vs is None else vs
    lift = lambda n: np.concatenate([[-sink, t * .45, t * .85], np.full(n - 6, t), [t * .85, t * .45, -sink]])
    G, Q = np.meshgrid(u, v, indexing='ij')
    O = np.minimum.outer(lift(len(u)), lift(len(v)))
    P = S(G, Q)
    h = 2e-3
    g, q = np.clip(G, h, 1 - h), np.clip(Q, h, 1 - h)
    N = np.cross(S(g + h, q) - S(g - h, q), S(g, q + h) - S(g, q - h))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    flip = (N * (P - out)).sum() < 0
    N = -N if flip else N
    a, b = len(u), len(v)
    i = np.arange(a * b).reshape(a, b)
    F = [(i[x, y], i[x + 1, y], i[x + 1, y + 1], i[x, y + 1]) for x in range(a - 1) for y in range(b - 1)]
    r = Geo((P + N * O[..., None]).reshape(-1, 3), [f[::-1] for f in F] if flip else F, sharp=180, mat='bone')
    r.uu, r.vv = G.ravel(), Q.ravel()
    T = P + N * t * .8

    def edge(side):
        k = slice(1, -1)
        return dict(u0=(T[1, k], N[1, k]), u1=(T[-2, k], N[-2, k]), v0=(T[k, 1], N[k, 1]), v1=(T[k, -2], N[k, -2]))[side]
    r.edge = edge
    return r


def web(ribs, scallop=.22, cross=7, thick=.010, nq=11, sag=0.0, qs=None):
    """Wing skin between ribs (each a function q 0..1 -> points). -> Geo with .r (place between the ribs, 0 .. n-1) and .q (root to rim)."""
    n = len(ribs)
    q = np.linspace(0, 1, nq) if qs is None else qs
    rr = np.linspace(0, n - 1, (n - 1) * cross + 1)
    rows, R, Q = [], [], []
    for x in rr:
        i = min(int(x), n - 2); t = x - i
        s = sin(pi * t)
        e = q * (1 - scallop * s ** .8)
        rows.append(ribs[i](e) * (1 - t) + ribs[i + 1](e) * t); R.append(np.full(nq, x)); Q.append(e)
    P = np.array(rows)
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1) + 1e-9)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    P = P + N * (sag * sin(pi * (rr % 1)))[:, None, None] * q[None, :, None]
    a, b = P.shape[:2]
    i = np.arange(a * b).reshape(a, b); j = i + a * b
    F = [(i[x, y], i[x + 1, y], i[x + 1, y + 1], i[x, y + 1]) for x in range(a - 1) for y in range(b - 1)]
    F += [tuple(k + a * b for k in f[::-1]) for f in F]
    F += [(i[x + 1, -1], i[x, -1], j[x, -1], j[x + 1, -1]) for x in range(a - 1)]
    g = Geo(np.vstack([(P + N * thick / 2).reshape(-1, 3), (P - N * thick / 2).reshape(-1, 3)]), F, mat='skin', sharp=180)
    g.r, g.q = np.tile(np.concatenate(R), 2), np.tile(np.concatenate(Q), 2)
    g.rim = np.tile(np.tile(q, a), 2)
    g.between = sin(pi * (g.r % 1))
    return g


def horn(P, r, cols, sides=12, res=6, rings_=0):
    f = spline(np.asarray(P, float), res)
    q = np.linspace(0, 1, len(f))
    rr = pchip(np.linspace(0, 1, len(r)), r, q) if len(r) != len(f) else np.asarray(r)
    if rings_:
        rr = rr * (1 + .045 * np.clip(cos(q * rings_ * 2 * pi), -.3, 1) * smoothstep(q, .0, .1) * smoothstep(q, .8, .5))
    g = tube(f, rr, sides, 1, sharp=180)
    k = (g.p0[:, 2] - g.p0[:, 2].min()) / np.ptp(g.p0[:, 2])
    g.col[:, :3] = ramp(cols, k)
    return g.use('bone')


def scale_(o, d, n, L, W, cols, edge=None, bend=6, thick=.016, sides=8, rows=6, curl=12, crest=.010, cup=-.16, pointed=.35):
    """One round dragon scale, dark at the root, bright towards its free end."""
    g = petal(o, d, n, L, W, bend, bud(rows, pointed, .70, .50), thick * U, cup, sides, curl, crest * U)
    return tone(g, [(0, cols[0]), (.45, cols[1]), (1, cols[2])], cols[0], edge, .10, None).use('skin').surface('smooth')


def stud(o, n, r0, bone, col=E1, deep='#9a2400'):
    """A small ember in a rolled setting."""
    n = unit(n); f = UP if abs(n[2]) < .9 else FRONT; R = r0 * U
    add(lathe([(0, -.3 * R), (1.30 * R, -.25 * R), (1.40 * R, .10 * R), (1.18 * R, .30 * R), (.98 * R, .12 * R)], 22, 2, 180).aim(o, n, f).paint(TRIM).use('metal'), bone)
    g = lathe([(1.0 * R, .10 * R), (.74 * R, .50 * R), (0, .68 * R)], 18, 3, 180).grad(deep, col, 'y')
    add(g.aim(o, n, f).use('gem'), bone)


_dress = m._dress


def light_():
    """The suit is the finest net of all and mostly covered: thin it once it is cut, and give it its weights back from the nearest points."""
    _dress()
    for g in m.parts:
        if g.mat == 'skin' and g.w[0] == 'map' and len(g.f) > 8000:
            v, w = g.v.copy(), g.w[1]
            g.decimate(5600)
            kd = KDTree(len(v))
            for i, x in enumerate(v):
                kd.insert(x, i)
            kd.balance()
            k = [kd.find_n(x, 3) for x in g.v]
            I = np.array([[q[1] for q in r] for r in k]); D = 1 / (np.array([[q[2] for q in r] for r in k]) + 1e-5)
            D /= D.sum(1, keepdims=True)
            g.w = ('map', {b: (a[I] * D).sum(1) for b, a in w.items()}, 0)


m._dress = light_
# ---------------------------------------------------------------- suit: wine cloth, ash gloves
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37), .006,
        lambda c: mix(W0, K1, smoothstep(c.fo, .86, .94) * (c.arm > 0)), None, mat='skin', relax=1)

# ---------------------------------------------------------------- the helmet: a young dragon's head
_s = np.arange(12)
_T = [table(_s, v) for v in ((-.52, -.50, -.40, -.20, .05, .28, .47, .64, .80, .915, .965, .975),       # how far forward
                             (.02, .19, .345, .435, .455, .430, .355, .268, .218, .168, .10, .01),            # half width
                             (.06, .06, .05, .04, .02, -.01, -.06, -.115, -.155, -.18, -.19, -.19),         # height of the axis
                             (.03, .20, .36, .475, .505, .465, .365, .262, .196, .148, .09, .01),              # crown above it
                             (.03, .20, .36, .47, .50, .46, .37, .280, .215, .150, .08, .01))]              # throat below it
brow_ = table((0, 3.5, 4.0, 4.4, 4.8, 5.2, 5.7, 6.2, 6.8, 7.4, 11), (118, 118, 111, 88, 66, 59.5, 61, 67, 75.5, 81, 84))
cheek_ = table((3.9, 4.4, 4.8, 5.2, 5.7, 6.2, 6.8, 7.4, 11), (106, 88, 74, 71.5, 75.5, 79.5, 79.5, 82, 85))
lip_ = table((3.9, 5.2, 6, 7, 8, 11), (127, 124, 116, 107, 101, 96))
jaw_ = table((3.3, 5.2, 6, 7, 8, 11), (138, 133, 125, 116, 110, 104))
HEADO = m.HC + A(0, 0, -.02) * U


def H(s, p, o=0.0, fx=1.0):
    """The dragon head: station s (0 nape .. 11 nose), angle p in degrees from the crown (+ her left)."""
    f, w, zc, top, bot = (t(s) for t in _T)
    a = np.radians(p)
    e = 1 - .13 * smoothstep(s, 5.5, 8)
    c, d = cos(a), sin(a)
    x = np.sign(d) * np.abs(d) ** e * (w + o)
    z = np.sign(c) * np.abs(c) ** e * (np.where(c > 0, top, bot) + o)
    return HEADO + np.stack(np.broadcast_arrays(x, -f * fx, zc + z), -1) * U


def crown(u, v):
    s = 11 * (1 - (1 - u) ** 1.25)
    pa = brow_(s)
    p = (2 * v - 1) * pa
    ridge = .060 * np.exp(-((np.abs(p) - pa + 7) / 14) ** 2) * smoothstep(s, 4.3, 5.0) * smoothstep(s, 7.6, 6.4)
    keel = .022 * np.exp(-(p / 13) ** 2) * smoothstep(s, 1, 4) * smoothstep(s, 10.6, 9.4)
    nos = .026 * np.exp(-((np.abs(p) - 47) / 20) ** 2 - ((s - 9.2) / .75) ** 2)
    return H(s, p, ridge + keel + nos)


MID = HEADO + A(0, -.25, -.05) * U
g = pan(crown, 32, 32, .030 * U, MID)
s_ = 11 * (1 - (1 - g.uu) ** 1.25); p_ = np.abs(2 * g.vv - 1)
g.col[:, :3] = ramp([(0, D1), (.45, D2), (1, '#d8392f')], s_ / 11)
g.tint(D0, .75 * smoothstep(p_, .62, 1.0) * smoothstep(s_, 5.2, 3.4))
g.tint(D3, .55 * np.exp(-((p_ * brow_(s_)) / 9) ** 2) * smoothstep(s_, 4, 6))
add(g, 'head')
for sd_ in ('v0', 'v1'):
    P, N = g.edge(sd_)
    add(cord(P, N, .013 * U * np.minimum(1, .3 + 6 * np.linspace(1, 0, len(P))), .9, False, None, TRIM, 7), 'head')


def side_(lo_, hi_, s0, s1, q, off=0.0, fx=1.0):
    def S(u, v):
        s = s0 + (s1 - s0) * (1 - (1 - u) ** 1.2)
        a, b = lo_(s), hi_(s)
        return H(s, q * (a + (b - a) * v), off, fx)
    return S


for q in (1, -1):                                                       # upper jaw, from the hinge to the nose
    g = pan(side_(cheek_, lip_, 3.9, 11, q), 30, 9, .030 * U, MID)
    g.col[:, :3] = ramp([(0, D0), (.5, D1), (1, D2)], g.uu * .8 + .2 * (1 - g.vv))
    add(g, 'head')
    P, N = g.edge('v1')
    add(cord(P, N, .013 * U, .9, False, None, TRIM, 7), 'head')
g = pan(lambda u, v: H(3.3 + 7.7 * (1 - (1 - u) ** 1.2), jaw_(3.3 + 7.7 * (1 - (1 - u) ** 1.2)) * (1 - v) + (360 - jaw_(3.3 + 7.7 * (1 - (1 - u) ** 1.2))) * v, .0, .955), 18, 20, .034 * U, MID)
g.col[:, :3] = ramp([(0, D0), (1, D1)], g.uu)
add(g, 'head')
for sd_ in ('v0', 'v1'):
    P, N = g.edge(sd_)
    add(cord(P, N, .012 * U, .9, False, None, TRIM, 7), 'head')
# what lies inside: a dark skull, the glow of the throat in the seam of the jaws, two eyes
g = pan(lambda u, v: H(.6 + 10 * u, 360 * v, -.030, .97), 14, 28, .0, MID, .0)
g.grad('#6a121c', '#1c090a', (0, -1, 0), .05, .30).use('cloth').surface('smooth', 0, 0)
add(g, 'head')
for q, n in ((1, '.L'), (-1, '.R')):
    g = pan(side_(lambda s: lip_(s) - 1.5, lambda s: jaw_(s) + 1.5, 5.0, 10.7, q, -.016, .975), 24, 2, .004 * U, MID, .0)
    g.col[:, :3] = ramp([(0, '#8a1c06'), (.35, E0), (1, E1)], g.uu)
    add(g.use('glow:' + E0), 'head')
    e0 = H(np.array(5.75), np.array(q * 69.), 0)
    m.bone('eye' + n, e0, e0 + UP * .12 * U, 'head')
    for k, (cc, o, w_, l_) in enumerate((('#ff6a16', -.006, 1.0, 1.0), (E2, .006, .52, .74))):
        def S(u, v, w_=w_, l_=l_, o=o):
            s = 5.78 + 1.25 * l_ * (u - .5)
            a, b = brow_(s) + 1.5, cheek_(s) + .5
            c, h = (a + b) / 2, (b - a) / 2 * w_ * 1.0 * np.sqrt(np.maximum(1 - (2 * u - 1) ** 2, .003))
            return H(s, q * (c + h * (2 * v - 1)), o)
        g = pan(S, 12, 5, .012 * U, MID, .0).paint(cc)
        add(g.use('glow:' + cc), 'eye' + n)
    # nostril: a smooth hollow with an ember in it
    o = H(np.array(9.35), np.array(q * 47.), .050); nr = unit(o - H(np.array(8.6), np.array(q * 30.), -.10))
    add(ball((.026 * U, .046 * U, .014 * U), 14, 8).aim(o, nr, A(q * .5, -1, .3)).paint('#2a0a0a').use('bone'), 'head')
    add(ball((.013 * U, .028 * U, .013 * U), 10, 6).aim(o + nr * .004 * U, nr, A(q * .5, -1, .3)).paint(E0).use('glow:' + E0), 'head')
hc = lambda x, y, z: m.HC + A(x, y, z) * U
for q in (1, -1):
    for k in range(3):                                                   # breathing slits in the cheek, embers behind them
        c0 = np.array([H(np.array(5.15 + .62 * k + .30 * t), np.array(q * (92. + 16 * t - 1.5 * k)), .036) for t in np.linspace(0, 1, 6)])
        add(cord(c0, c0 - MID, np.array([.35, .85, 1, 1, .85, .35]) * .024 * U, .35, False, None, '#2a0a0a', 10, 'bone'), 'head')
        add(cord(c0 + unit(c0[2] - MID) * .003 * U, c0 - MID, np.array([.2, .8, 1, 1, .8, .2]) * .013 * U, .6, False, None, E0, 8, 'glow:' + E0), 'head')
    for s0, L in ((6.4, .055), (7.4, .070), (8.4, .085), (9.55, .130)):  # teeth that close over the lower jaw
        a = H(np.array(s0), np.array(q * (lip_(s0) - 4)), .006); b = H(np.array(s0 + .1), np.array(q * (lip_(s0) + 6)), .040)
        add(horn([a, (a + b) / 2 + UP * .004 * U, b, b - UP * L * U], np.array([.024, .026, .022, .005]) * U * (1.25 if L > .1 else 1), [(0, S0), (1, '#fff2df')], 9, 3), 'head')


P = [hc(.20, -.04, .28), hc(.27, .12, .50), hc(.34, .42, .69), hc(.35, .78, .80), hc(.29, 1.08, 1.00)]
add(horn(P, np.array([.190, .122, .084, .052, .012]) * U, [(0, D2), (.12, D1), (.26, K0), (.45, K1), (.8, S0), (1, S1)], 14, 7), 'head', True)
P = [H(np.array(s_), np.array(brow_(s_) - 9.), .055) for s_ in (7.7, 7.0, 6.2, 5.4, 4.7)] + [hc(.475, .22, .30), hc(.49, .48, .36), hc(.45, .74, .48)]
add(horn(P, np.array([.012, .044, .062, .070, .074, .062, .038, .009]) * U, [(0, K0), (.55, K1), (1, S1)], 12, 5), 'head', True)       # the brow grows into a horn
P = [H(np.array(9.7), np.array(0.), -.05), H(np.array(9.75), np.array(0.), .05), H(np.array(9.5), np.array(0.), .20)]
add(horn(P, np.array([.070, .056, .010]) * U, [(0, K0), (.5, K1), (1, S1)], 12, 6), 'head')
for s0, s1, w0, w1 in ((3.5, 6.5, 27, 21), (6.0, 9.0, 25, 13)):          # two long plates down the bridge of the snout
    def S(u, v, s0=s0, s1=s1, w0=w0, w1=w1):
        w_ = (w0 + (w1 - w0) * u) * np.sqrt(np.maximum(1 - (np.maximum(u - .62, 0) / .40) ** 2, .02))
        return H(s0 + (s1 - s0) * u, (2 * v - 1) * w_, .040 + .030 * u + .030 * np.exp(-((2 * v - 1) / .35) ** 2) * (1 - u ** 3) + .02 * (s0 < 4))
    g = pan(S, 14, 10, .022 * U, MID)
    g.col[:, :3] = ramp([(0, D1), (.7, D2), (1, '#e8523c')], g.uu)
    add(g, 'head')
    e_ = [g.edge('v0'), g.edge('u1'), g.edge('v1')]
    P, N = (np.vstack([e_[0][i], e_[1][i][1:], e_[2][i][::-1][1:]]) for i in (0, 1))
    add(cord(P, N, .010 * U, .9, False, None, TRIM, 6), 'head')
for k, (r0, r1, z0, z1, bn) in enumerate(((.40, .53, -.16, -.40, 'head'), (.35, .50, -.30, -.56, 'neck'))):      # two lames guard the nape
    def S(u, v):
        a = pi + (v - .5) * (2.75 - .15 * k); r = r0 + (r1 - r0) * u ** 1.6
        return m.HC + np.stack([r * .98 * sin(a), .02 - r * cos(a), z0 + (z1 - z0) * u + .06 * (1 - np.abs(2 * v - 1)) ** 2 * 0 + .12 * np.abs(2 * v - 1) ** 3 * u], -1) * U
    g = pan(S, 7, 22, .026 * U, m.HC - UP * .3 * U).grad(D1, D0, 'z')
    add(g, bn)
    P, N = g.edge('u1'); add(cord(P, N, .013 * U, .9, False, None, TRIM, 7), bn)
stud(hc(0, .515, -.13), A(0, 1, -.25), .080, 'head')
# ear fins: small folded wings behind the jaw
HINGE = hc(.475, .02, -.12)
EAR = []
for ang, L in ((40, .74), (10, .80), (-20, .62)):
    d = unit(A(.42, cos(math.radians(ang)), sin(math.radians(ang)))); c_ = A(.10, 0, .10)
    EAR.append(lambda q, d=d, L=L, c_=c_: HINGE + (np.outer(np.asarray(q) * L, d) + np.outer(np.asarray(q) ** 2 * L * .5, c_)) * U)
g = web(EAR, .22, 7, .020 * U, 9)
g.col[:, :3] = ramp([(0, D0), (.45, D1), (1, '#f0703a')], np.clip(g.q + .10 * g.between, 0, 1))
add(g.surface('smooth'), 'head', True)
for f_, r0 in zip(EAR, (.034, .034, .030)):
    add(horn(f_(np.linspace(0, 1.06, 5)), np.array([1.15, 1, .8, .6, .25]) * r0 * U, [(0, K0), (.6, K1), (1, S1)], 9, 4), 'head', True)
for q in (1, -1):
    add(lathe([(0, -.05 * U), (.150 * U, -.04 * U), (.165 * U, .015 * U), (.12 * U, .060 * U), (0, .075 * U)], 28, 3, 180).aim(HINGE * [q, 1, 1] + A(q * .015, -.02, 0) * U, A(q, -.12, .0), UP).grad(D0, D2, 'z').use('bone'), 'head')
    stud(HINGE * [q, 1, 1] + A(q * .075, -.03, 0) * U, A(q, -.12, 0), .056, 'head')
# the crest: a small sail over the skull
CR = []
for k, (s0, L, back) in enumerate(((4.5, .30, 48), (3.8, .42, 58), (3.0, .46, 70), (2.2, .40, 86), (1.4, .28, 104))):
    o = H(np.array(s0), np.array(0.), .02); a_ = math.radians(back); d = A(0, sin(a_), cos(a_))
    CR.append(lambda q, o=o, d=d, L=L: o + np.outer(np.asarray(q) * L * U, d) + np.outer(np.asarray(q) ** 2 * L * .22 * U, A(0, 1, .1)))
g = web(CR, .20, 6, .022 * U, 8)
g.col[:, :3] = ramp([(0, D0), (.4, D1), (1, '#f0703a')], g.q)
add(g.surface('smooth'), 'head')
for f_ in CR:
    add(horn(f_(np.linspace(0, 1.08, 5)), np.array([.040, .034, .027, .020, .008]) * U, [(0, K0), (.6, K1), (1, S1)], 9, 4), 'head')

# ---------------------------------------------------------------- the coat of scales
BUST = lambda c: 131.0 - c.z - .15 * np.maximum(c.ax - 8.5, 0) ** 1.35
m.shell(lambda c: lo(c.z - 95.0, BUST(c), c.trunk + 1), .020, (D0, D1), None, mat='skin')
m.shell(lambda c: lo((c.up - .02) * 29, (1.0 - c.up) * 29, c.arm + 1.5), .022, D1, None, mat='skin')


def tp(a, z, off):
    """Point, normal and weights round the trunk."""
    zc = z / 100
    y0 = np.interp(zc, [.80, .90, 1.03, 1.13, 1.25, 1.375], [m.J['hips'][1], m.J['hips'][1], m.J['waist'][1], m.J['chest'][1], m.J['chest'][1], m.J['neck'][1]])
    d = A(sin(a), -cos(a), 0)
    r = m._ray(A(0, y0, zc) + d * .5, -d, 'trunk')
    if r is None or np.linalg.norm(r[0] - m.M(A(0, y0, zc))) > .95 * U:
        return None
    p, n, w = r
    return p + unit(n * [1, 1, .2]) * off * U, unit(n * [1, 1, .2]), w


NS = 14
shade = lambda t: (tuple(mix('#7c1420', '#5c1018', t * .6)), tuple(mix(D1, '#6a1218', t * .55)), tuple(mix(D2, '#a8242a', t * .5)))
RIM = lambda t: tuple(mix('#e2523e', E1, smoothstep(t, .55, 1)))
for j in range(5):                                                       # trunk: rows from the belt to the shoulders
    z = 99.5 + 5.3 * j
    for i in range(NS):
        a = 2 * pi * (i + .5 * (j % 2)) / NS
        aa = abs((a + pi) % (2 * pi) - pi)
        if j >= 2 and aa < 1.3:
            continue
        if any(tp(a + e * pi / NS, zz, .04) is None for e in (-1, 0, 1) for zz in (z, z + 2, z + 7)):
            continue
        p0, n0, w0 = tp(a, z + 7.0, .036); p1, _, _ = tp(a, z, .050)
        W = np.linalg.norm(tp(a + pi / NS, z + 2, .05)[0] - tp(a - pi / NS, z + 2, .05)[0])
        if np.linalg.norm(p1 - p0) > .55 * U or W > .55 * U:
            continue
        g = scale_(p0, unit(p1 - p0) + n0 * .06, n0, np.linalg.norm(p1 - p0) * 1.12, W * 1.22, shade(0), RIM(0), rows=6, sides=8)
        m._put(g, np.tile(w0, (len(g.v), 1)))
# long skirts of the coat, open in front
Z0, LEN, FLARE, GAP, NB = 100.5, 3.25, .80, .95, 12
hem = lambda a: .90 + .12 * float(smoothstep(abs(a), .5, 2.6))
m.skirt(Z0, LEN, FLARE, gap=GAP, pleats=1, deep=0, col=(D0, D1), inside='#5e2028', off=.06, nb=NB, seg=38, line=False, hem=hem, trim=None)


def cs(a, k, o=0.0):
    """The outside of the coat skirts: angle a (0 front), k 0 belt .. 1 hem, o out of the cloth, in heads."""
    a, k = np.broadcast_arrays(np.asarray(a, float), np.asarray(k, float))
    s = (a + pi) % (2 * pi) - pi
    hm = .90 + .12 * smoothstep(np.abs(s), .5, 2.6)
    top = m.torso(a, Z0, .06 * U)
    R = np.stack([sin(a), -cos(a), 0 * a], -1)
    return top - (k * hm * LEN * U)[..., None] * UP + R * ((FLARE * (1 - (1 - np.clip(k * hm, 0, 1.3) / 1.3) ** 1.7) * 1.06 + .009 + o) * U)[..., None]


def cw(a, k):
    f = (a / (2 * pi) * NB) % NB
    j, r = int(f) % NB, f % 1
    u, u2 = smoothstep(k, .02, .40), smoothstep(k, .40, .72)
    w = {'hips': 1 - u}
    for i, h in ((j, 1 - r), ((j + 1) % NB, r)):
        w[f'sk{i}'] = u * (1 - u2) * h; w[f'sk{i}b'] = u * u2 * h
    return w


ROWS, NC = 7, 14
for j in range(ROWS)[::-1]:
    k1 = 1.035 * ((j + 1) / ROWS) ** .92; k0 = max(1.035 * (max(j - 1.15, 0) / ROWS) ** .92, 0)
    n = NC + j % 2
    span = 2 * pi - GAP - .16
    for i in range(n):
        a = GAP / 2 + .08 + span * (i + (.5 if n == NC else 0)) / NC
        da = span / NC / 2
        P = cs(np.array([a, a]), np.array([k0, k1]), np.array([-.012, .072])); q = cs(np.array([a - da, a + da]), np.array([k1 - .05] * 2))
        n0 = A(sin(a), -cos(a), 0)
        t = (j + 1) / ROWS
        d = unit(P[1] - P[0])
        g = scale_(P[0], d, unit(n0 - d * (n0 @ d)), np.linalg.norm(P[1] - P[0]), np.linalg.norm(q[1] - q[0]) * 1.24, shade(t), RIM(t), bend=2, thick=.022, rows=7, sides=8, curl=10, crest=.016)
        g.w = ('map', {b: np.full(len(g.v), v) for b, v in cw(a, (k0 + k1) / 2).items() if v > .004}, 0)
        m.add(g)
for s0 in (1, -1):                                                       # smooth facings along the open front
    def S(u, v, s0=s0):
        return cs(s0 * (GAP / 2 - .05 + .20 * v), .02 + .99 * u, .085)
    g = pan(S, 13, 3, .022 * U, m.P['hips'] - UP * U)
    g.col[:, :3] = ramp([(0, D1), (.6, D2), (1, D2)], g.uu)
    ws = [cw(s0 * (GAP / 2 + .05), float(k)) for k in .02 + .99 * g.uu]
    g.w = ('map', {b: np.array([w.get(b, 0) for w in ws]) for b in {b for w in ws for b in w}}, 0)
    m.add(g)
    for e_ in ('v0', 'v1'):
        P, N = g.edge(e_)
        c = cord(P, N, .011 * U, .9, False, None, TRIM, 7)
        k = np.clip(np.concatenate([np.repeat(np.linspace(0, 1, len(P)), 7), [0, 1]]), 0, 1) * .99 + .02
        ws = [cw(s0 * (GAP / 2 + .05), float(x)) for x in k]
        c.w = ('map', {b: np.array([w.get(b, 0) for w in ws]) for b in {b for w in ws for b in w}}, 0)
        m.add(c)
# breastplate: one smooth shell, with a second tone and the folded wing as its sign
m.shell(lambda c: lo(c.z - 106.5 + .50 * np.maximum(9 - c.ax, 0), BUST(c) - .6, 14.2 - c.ax, -c.y + 2.2), .064,
        lambda c: ramp([(0, D0), (.45, D1), (1, D2)], (c.z - 103) / 27), TRIM, mat='bone', relax=16, trim_r=.012)
p_, n_, w_ = m.spot(0, 120.5)
for q in (1, -1):                                                        # the squire's sign: a folded wing on either side of an ember
    for k, (x1, z1, x2, z2) in enumerate(((6.6, 121.6, 11.6, 126.6), (7.0, 117.6, 12.4, 121.8), (6.2, 113.8, 11.6, 116.4))):
        m.draw([(q * 2.3, 120.5 - .5 * k), (q * x1, z1), (q * x2, z2)], off=.074, r=.013 - .001 * k, col=TRIM)
g = [lathe([(0, -.3), (1.30, -.25), (1.42, .10), (1.18, .30), (.98, .12)], 24, 2, 180).scale(.085 * U).paint(TRIM).use('metal'), lathe([(1.0, .10), (.74, .50), (0, .68)], 20, 3, 180).scale(.085 * U).grad('#9a2400', E1, 'y').use('gem')]
for x in g:
    x.v[:, 1] *= 1.35
    m._put(x.aim(p_ + n_ * .078 * U, n_, UP), np.tile(w_, (len(x.v), 1)))
# sleeves of scales, smooth bracers with a flared cuff
for q in (1, -1):
    nm = 'upper' + ('.L' if q > 0 else '.R')
    for j in range(4):
        t = .92 - .17 * j
        for i in range(7):
            a = 2 * pi * (i + .5 * (j % 2)) / 7
            p = m.limb(nm, np.array([t - .26, t]), np.array([a, a]), np.array([.030, .050]) * U)
            c = m.limb(nm, np.array([t - .2]), np.array([a + pi]), np.array([0.]))[0]
            nr = unit(p[0] - c)
            m.add(scale_(p[0], unit(p[1] - p[0]) + nr * .05, nr, np.linalg.norm(p[1] - p[0]) * 1.1, .335 * U, shade(0), RIM(0), rows=5, sides=8), nm)
m.shell(lambda c: lo((c.fo - .06) * 24, (.98 - c.fo) * 24, c.arm), .040, lambda c: ramp([(0, D2), (1, D0)], c.fo), TRIM, mat='bone', trim_r=.012, relax=8,
        lift=lambda c: .075 * smoothstep(c.fo, .50, .08) + .012)
# shoulders: one long round plate over a second
for q in (1, -1):
    nm = 'upper' + ('.L' if q > 0 else '.R')
    c = m.P['shoulder'] * [q, 1, 1]
    for k, (R, dx, dz, tilt, big) in enumerate(((.42, .16, -.25, .95, 1.0), (.52, .04, -.09, .55, 1.14))):
        ax_ = unit(A(q * tilt, 0, 1)); sx = unit(np.cross(A(0, 1, 0), ax_)) * q            # the plate looks up and out, long down the arm
        o = c + A(q * dx, 0, dz) * U

        def S(u, v, R=R, o=o, ax_=ax_, sx=sx, big=big):
            th = (u - .5) * 2.35; al = (v - .5) * 2.5 * (1 - .22 * np.abs(2 * u - 1) ** 3)
            x = sin(th) * 1.0 * big; y = cos(th) * sin(al) * .98; z = cos(th) * cos(al) * .86
            return o + (x[..., None] * sx + y[..., None] * A(0, 1, 0) + z[..., None] * ax_) * R * U
        g = pan(S, 16, 16, .030 * U, o)
        t = (g.v - o) @ ax_ / (R * U)
        g.col[:, :3] = ramp([(0, D0), (.45, D1), (1, D2)], np.clip((t - .15) / .75, 0, 1))
        w = ({'chest': np.full(len(g.v), .45), nm: np.full(len(g.v), .55)} if k else {'chest': np.full(len(g.v), .12), nm: np.full(len(g.v), .88)})
        g.w = ('map', w, 0); m.add(g)
        E_ = [g.edge('u0'), g.edge('v1'), g.edge('u1'), g.edge('v0')]
        P = np.vstack([E_[0][0], E_[1][0][1:], E_[2][0][::-1][1:], E_[3][0][::-1][1:-1]]); N = np.vstack([E_[0][1], E_[1][1][1:], E_[2][1][::-1][1:], E_[3][1][::-1][1:-1]])
        c2 = cord(P, N, .014 * U, .9, True, None, TRIM, 7)
        c2.w = ('map', {b: np.full(len(c2.v), v[0]) for b, v in w.items()}, 0); m.add(c2)
# neck: one collar plate, an ash-grey scarf with two long ends
m.gorget((D0, D1), 2, trim=TRIM, high=139.0, point=2.6)
A0, A1, A2 = '#4a4045', '#8b7f80', '#c9bfb8'
nz = m.P['neck'][2]
for k, (R0, z0, th, tw) in enumerate(((.47, .00, .125, 0), (.385, .26, .105, 2.0))):
    NA, NT = 40, 26
    a = np.linspace(0, 2 * pi, NA, endpoint=False)
    P = np.stack([R0 * 1.14 * sin(a), m.P['neck'][1] / U - .02 - R0 * 1.02 * cos(a), nz / U + z0 - (.15 + .10 * (1 - k)) * np.maximum(cos(a), -.55) - .05 * sin(a + tw)], 1) * U
    th_ = np.linspace(0, 2 * pi, NT, endpoint=False)
    rows, tt = [], []
    for i in range(NA):                                                  # soft folds that run slantwise round the roll
        o = unit(A(sin(a[i]), -cos(a[i]), 0)); f = np.abs(sin(2.5 * th_ + a[i] * 1.0 + tw + .5 * sin(3 * a[i]))) ** .75
        r = th * U * (.80 + .30 * f) * (1 + .10 * sin(2 * a[i] + tw))
        rows.append(P[i] + np.outer(r * cos(th_), o) + np.outer(r * .95 * sin(th_), UP)); tt.append(f)
    g = _stitch(rows + [rows[0]], False, 180); n = NA * NT
    g.f = [tuple(x % n for x in f) for f in g.f]; g.v = g.v[:n]; g.col = g.col[:n]; g.p0 = g.v.copy()
    g.col[:, :3] = ramp([(0, A0), (.55, A1), (1, A2)], np.concatenate(tt))
    g.w = ('map', {'chest': np.full(n, .8 - .3 * k), 'neck': np.full(n, .2 + .3 * k)}, 0)
    m.add(g.use('cloth').surface('smooth'))
for k, (x0, x1, L) in enumerate(((-.10, -.42, 2.5), (.06, .10, 2.05))):
    P = np.array([(x0, .50, .06), (x0 * 1.2, .72, -.12), (x1 * .7, .92, -.7), (x1, 1.06, -1.35), (x1 * 1.25, 1.34, -L)]) * U + A(0, m.P['neck'][1], nz)
    f = spline(P, 7); q = np.linspace(0, 1, len(f))
    C = m.chain(f'scarf{k}x', [f[0], f[9], f[18], f[-1]], 'chest')
    m.soft.append(dict(bones=C, w=.40, gain=1.0, amp=3.0, phase=1.3 * k, most=48))
    g = sweep(f, A(0, 1, .25), U * (.10 + .13 * smoothstep(q, 0, .5)) * np.where(q > .9, 1 - .35 * ((q - .9) / .1) ** 2, 1), .014 * U, .10 * sin(q * 6), 16, .02 * U)
    g.col[:, :3] = ramp([(0, A1), (.25, A2), (.72, A1), (.90, '#b8472a'), (1, E1)], g.t)
    g.tint(A0, .5 * smoothstep(np.abs(g.u), .62, .80) * smoothstep(np.abs(g.u), .97, .88))
    x = g.t * 3; W_ = {C[0]: 1 - smoothstep(x, .6, 1.4), C[1]: smoothstep(x, .6, 1.4) * (1 - smoothstep(x, 1.6, 2.4)), C[2]: smoothstep(x, 1.6, 2.4)}
    on = smoothstep(x, 0, .35)
    g.w = ('map', {'chest': 1 - on, **{b: v * on for b, v in W_.items()}}, 0)
    m.add(g.use('cloth').surface('smooth'))
# belt, legs
m.belt(100.6, .12, .085, K0, TRIM, tilt=0, thick=.036)
f_ = m.torso(np.zeros(1), 100.6, np.array([.150 * U]))[0]
stud(f_, FRONT, .115, 'hips')
n_ = len(m.parts)
m.shoes(K1, K0, shaft=.34, trim=None)
for g in m.parts[n_:]:
    if g.w[0] == 'skin':
        g.decimate(1800)
m.shell(lambda c: lo((c.sh - .0) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.84 - c.sh) * 37, c.leg), .050, lambda c: ramp([(0, D2), (.6, D1), (1, D0)], c.sh), TRIM, mat='bone', relax=8)

# ---------------------------------------------------------------- the glaive: a horn shaft, a wrist, five fingers with skin between them
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
PIV = 1.75
m.bone('glaive', B(0, 0, .1), B(0, 0, 1.6), 'hand.R')
add(horn([B(0, 0, z) for z in np.linspace(-4.15, PIV, 8)], np.full(8, .052 * U), [(0, K0), (.6, K1), (1, K0)], 16, 4), 'glaive')
for z0, r0 in ((-3.95, .072), (-.42, .068), (.42, .068), (1.30, .074)):
    add(lathe([(r0 * U * .7, -.05 * U), (r0 * U * 1.08, -.045 * U), (r0 * U * 1.2, 0), (r0 * U * 1.08, .045 * U), (r0 * U * .7, .05 * U)], 22, 2, 180).aim(B(0, 0, z0), ax, side).paint(TRIM).use('metal'), 'glaive')
h = np.linspace(0, 1, 60)                                                # wound leather between the hands
add(cord(g_ + np.outer(.056 * U * cos(h * 44), side) + np.outer(.056 * U * sin(h * 44), pn) + np.outer((-.36 + .72 * h) * U, ax), np.outer(cos(h * 44), side) + np.outer(sin(h * 44), pn), .016 * U, .7, False, None, D1, mat='skin'), 'glaive')
add(horn([B(0, 0, -4.05), B(0, 0, -4.30), B(.02, 0, -4.62)], [.080 * U, .066 * U, .008 * U], [(0, K0), (.5, K1), (1, S1)], 14, 6), 'glaive')
W_ = B(0, 0, PIV)
OPEN, SHUT = (-14, 26, 66, 106, 146), (-3, 7, 16, 25, 33)
LF = (4.45, 4.15, 3.70, 3.10, 2.40)
BEND = (.10, .15, .17, .19, .20)
FNG = []


def finger(i):
    a = math.radians(OPEN[i]); d, e = ax * cos(a) + side * sin(a), -ax * sin(a) + side * cos(a)
    return lambda q: W_ + (np.outer(np.asarray(q, float) * LF[i], d) + np.outer((np.asarray(q, float) ** 2 - .25 * np.asarray(q, float)) * BEND[i] * LF[i], e)) * U + np.outer(np.ones_like(np.asarray(q, float)) * .012 * (2 - i) * U, pn)


for i in range(5):
    f = finger(i); FNG.append(f)
    m.bone(f'wing{i}', W_, f(np.array([.6]))[0], 'glaive')
g = web(FNG, .20, 9, .016 * U, 15, qs=np.linspace(.03, .97, 15))
g.col[:, :3] = ramp([(0, '#3a1216'), (.35, D1), (.72, '#e04a26'), (1, '#ffb04a')], np.clip(g.rim * .92 + .12 * (1 - g.between) * (g.rim < .8), 0, 1))
i0 = np.minimum(g.r.astype(int), 3); t = g.r - i0
g.w = ('map', {f'wing{k}': (i0 == k) * (1 - t) + (i0 + 1 == k) * t for k in range(5)}, 0)
m.add(g.surface('smooth'))
q = np.linspace(0, 1.06, 30)                                             # the first finger is the blade
P = FNG[0](q)
wd = U * np.interp(q, [0, .06, .16, .5, .8, .95, 1.06], [.10, .12, .185, .170, .120, .060, .006])
g = sweep(P, pn, wd, U * np.interp(q, [0, .2, 1.06], [.050, .034, .006]), 0, 18, 0, True, 1.0)
dirn = np.sign((g.v[4] - g.v[13]) @ side) or 1
o_ = ((g.v - np.vstack([np.repeat(P, 18, 0), P[:1], P[-1:]])) @ side)
kk = np.concatenate([np.repeat(wd, 18), wd[:1], wd[-1:]])
e_ = np.clip(-o_ / (kk + 1e-9), -1, 1)
g.col[:, :3] = ramp([(0, K0), (.42, K1), (.56, D1), (.70, '#f06a2a'), (.86, '#ffd9a0'), (1, '#fff4dc')], (e_ + 1) / 2)
g.tint(K1, smoothstep(g.t, .16, .04))
add(g.use('bone'), 'wing0')
for i in range(1, 5):
    q = np.linspace(0, 1.06, 14)
    r = np.array([np.interp(x, [0, .05, .33, .38, .43, .9, 1.06], [.062, .056, .044, .058, .040, .024, .006]) for x in q]) * U * (1 - .05 * i)
    add(horn(FNG[i](q), r, [(0, K0), (.7, K1), (1, S1)], 10, 1), f'wing{i}')
# the wrist: a round joint with an ember, a claw that looks the other way
add(ball((.150 * U, .150 * U, .130 * U), 24, 14).aim(W_, pn, ax).grad(D1, D2, 'z').use('bone'), 'glaive')
for q in (1, -1):
    stud(W_ + pn * q * .105 * U, pn * q, .070, 'glaive')
add(horn([W_, W_ - side * .20 * U + ax * .10 * U, W_ - side * .42 * U + ax * .02 * U, W_ - side * .56 * U - ax * .20 * U], np.array([.085, .080, .050, .010]) * U, [(0, K0), (.5, K1), (1, S1)], 12, 6), 'glaive')
for q in (1, -1):                                                        # two long scales clasp the shaft
    add(scale_(B(0, q * .05, PIV + .02), -ax + pn * q * .10, pn * q, .66 * U, .30 * U, (D0, D1, D2), TRIM, thick=.030, rows=12, sides=14, curl=0, crest=.02), 'glaive')


def fold(i, f):
    return Quaternion(Vector(pn), math.radians((SHUT[i] - OPEN[i]) * (1 - f)) * TURN)


TURN = 1 if (Quaternion(Vector(pn), .1) @ Vector(ax)).dot(Vector(side)) > 0 else -1
CLOSED = {f'wing{i}': dict(rot=deg(fold(i, 0))) for i in range(5)}


# ---------------------------------------------------------------- posture
def hands_(p, at, along, back, palm=(1, -.2, 0), left=None, lpole=(1, .6, -.1), pole=(-.9, .5, -.6), slide=0.0):
    """The main hand at `at`, the shaft along `along`; back: where the trailing side of the wing looks; slide: the shaft runs through the hand."""
    m.hold(p, -1, A(*at), along, palm, pole)
    q = m._D(p, 'hand.R').to_quaternion()
    e1, e2 = (np.array(q @ Vector(x)) for x in (side, np.cross(ax, side)))
    p['_spin'] = math.atan2(A(*back) @ e2, A(*back) @ e1)
    p['glaive'] = dict(loc=tuple(ax * slide * U))
    if left is not None:
        m.place(p, 'arm.L', A(*left), lpole)
    return p


READY = hands_(m.stand(1, 4, 1.05, 2), (-.52, -.30, 1.10), (-.15, -.12, .98), (-.7, -.7, 0), (1, -.35, 0), left=(.30, -.10, 1.13), lpole=(1, .55, .1))
READY['hand.L'] = (0, 30, -40)
spin0 = READY['_spin']
ST = {k: v for k, v in READY.items() if k != '_spin'}
ST['glaive'] = dict(rot=deg(Quaternion(Vector(ax), spin0)))
m.stance({**ST, **CLOSED})


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def move(name, L, poses, keys=None, wing=None, grip=None, palm=(0, 1, -.3), lpole=(.8, .5, -.6), at=-1.45, more=None, **kw):
    """play(), with the wing opened by the curve `wing`, the shaft turned in the fist, and the left hand on the shaft while `grip` is 1."""
    fr = sorted(poses); sp = [poses[f]['_spin'] for f in fr]
    for i in range(1, len(sp)):
        sp[i] += 2 * pi * round((sp[i - 1] - sp[i]) / (2 * pi))
    g1, a1, p1 = m.grip[1]
    F0 = Matrix([list(a1), list(unit(p1 - a1 * (p1 @ a1))), list(np.cross(a1, unit(p1 - a1 * (p1 @ a1))))]).transposed()

    def live(a, f):
        a._set('glaive', Quaternion(Vector(ax), float(pchip(fr, sp, float(f)))) @ a.st['glaive'].inverted())
        for i in range(5):
            w = curve(f - .7 * (4 - i) * (wing is not None) * 0, wing) if wing else 0
            a._set(f'wing{i}', fold(i, w) @ a.st[f'wing{i}'].inverted())
        w = curve(f, grip) if grip else 0
        if w > 1e-3:
            d = np.array(a.d('hand.R').to_quaternion() @ Vector(ax)); pt = a.at('hand.R', g_ + ax * at * U)
            q = A(*palm); q = unit(q - d * (q @ d))
            W = (Matrix([list(d), list(q), list(np.cross(d, q))]).transposed() @ F0.transposed()).to_quaternion()
            h0, q0 = a.at('hand.L', a.h['hand.L']), a.d('hand.L').to_quaternion()
            T = pt - W @ (Vector(g1) - a.h['hand.L'])
            a.reach('upper.L', 'fore.L', 'hand.L', h0.lerp(T, w), lpole, q0.slerp(W, w))
        if more:
            more(a, f)
    m.play(name, L, {f: {k: v for k, v in p.items() if k != '_spin'} for f, p in poses.items()}, keys or {}, live, **kw)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def flame(L, W, lean=.35, seed=0):
    """A tongue of fire standing on the origin: white-gold at the foot, crimson and clear at the tip."""
    q = np.linspace(0, 1, 11)
    P_ = np.stack([W * 1.15 * sin(q * 5.2 + seed) * q, lean * L * q ** 1.8, L * q], 1)
    r = W * np.maximum(sin(pi * np.minimum(q ** .48, 1)), .02) ** 1.1 * (1 - .30 * q) + .002
    g = tube(P_, r, 8, 1, sharp=180)
    k = np.clip(g.v[:, 2] / L, 0, 1)
    g.col[:, :3] = ramp([(0, '#fff0b8'), (.30, '#ffc23a'), (.62, '#ff6a1c'), (1, '#c8201c')], k)
    g.col[:, 3] = np.clip(1.25 - 1.15 * k ** 1.5, 0, 1) * smoothstep(k, -.02, .26)
    return g.use('fx')


SC = A(-.05, -1.05, 1.12)                                                # the middle of the sweep
END = A(.70, -2.70, .98)                                                # where it strikes
ARC = 5
for k in range(ARC):                                                     # the trail of fire, in pieces that light up and die one after the other
    n = fxb(f'fx_arc{k}', SC)
    a0, a1 = 78 + 33 * k, 78 + 33 * (k + 1) + .4
    a = np.linspace(a0, a1, 15); t = (a - 78) / (33 * ARC)
    lick = .5 + .5 * sin(np.radians(a) * 9)
    wd = .16 + .62 * t ** 1.2
    v, c, f = [], [], []
    for j, (q, cc, al) in enumerate(((-.30, '#c8201c', 0), (-.10, '#e8401a', .75), (.10, '#ff8a24', .95), (.24, '#fff0b8', 1), (.38, '#ffb52e', .85), (1.0, '#d8301c', 0))):
        lick = .5 + .5 * sin(np.radians(a) * 9)
        r = 1.92 - wd * q + (.16 * t * lick if j == 0 else 0)
        v.append(np.stack([-r * sin(np.radians(a)), r * cos(np.radians(a)), .10 * (q - .24) * lick + .16 * (t - .8)], 1) + SC)
        c.append(np.concatenate([np.tile(rgb(cc), (15, 1)), (al * smoothstep(t, -.02, .35) * smoothstep(t, 1.0, .93))[:, None]], 1))
    for j in range(5):
        for i in range(14):
            f.append((j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i))
    m.add(Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180), n)


def sign(R):
    """The burning wing: five rays and scalloped skin between them, in the XY plane, up is +Y."""
    a = np.radians(np.linspace(-78, 78, 49)); u = np.linspace(0, 4, 49)
    rim = R * (1 - .30 * sin(pi * (u % 1)) ** .8) * (1 - .10 * np.abs(u - 2) ** 1.5 / 2.8)
    v, c, f = [], [], []
    ray = np.abs(cos(pi * u)) ** 6
    for q, cc, al in ((.08, '#ffd27a', 0), (.35, '#ff7a1c', .55), (.80, '#f0401a', .80), (.96, '#ffc23a', 1), (1.06, '#ff5a1a', 0)):
        v.append(np.stack([sin(a) * rim * q, cos(a) * rim * q, 0 * a], 1))
        c.append(np.concatenate([mix(cc, '#ffe08a', ray * .8), np.clip(al * (.55 + .7 * ray), 0, 1)[:, None]], 1))
    for j in range(4):
        for i in range(48):
            f.append((j * 49 + i, j * 49 + i + 1, (j + 1) * 49 + i + 1, (j + 1) * 49 + i))
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


fxb('fx_sign', END)
m.add(sign(1.25).aim(END, (0, 1, .12), -UP), 'fx_sign')
fxb('fx_star', END)
m.add(star(1.35, 8, .10, '#ffffff', '#ffd27a').aim(END, (0, 1, .55), UP).move(0, .25, .12), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(.95, .16, 56, '#ffffff', '#ff8a2a', 1, 0).aim(END, (0, 1, .5), UP), 'fx_ring')
GR = A(0, 0, .045)
fxb('fx_ground', GR)
m.add(disc_ring(1.0, .22, 64, '#ffe08a', '#e8401a', 1, 0).aim(GR, UP, FRONT), 'fx_ground')
NF, FL = 9, []
for i in range(NF):
    a_ = 2 * pi * (i + .5) / NF
    d = A(sin(a_), -cos(a_), 0); o = d * .95
    n = fxb(f'fx_flame{i}', o)
    m.add(flame((.85, .58, .70)[i % 3], (.105, .080, .092)[i % 3], -.12, i * 1.7).rot(0, 0, math.degrees(a_) + 180).move(*o), n)
    FL.append((d, o))
SP, rnd = [], np.random.default_rng(8)
for i in range(10):
    n = fxb(f'fx_spark{i}', END)
    d = unit(A(cos(2.4 * i), rnd.uniform(-.5, .5), abs(sin(2.4 * i)) + .35))
    m.add(fxg(ball((.017, .017, .050), 6, 5).aim((0, 0, 0), d + A(0, 0, .4)).move(*END), '#ff9a2e' if i % 2 else '#ffe08a'), n)
    SP.append(d)

# ---------------------------------------------------------------- moves
an = m.P['ankle'][2]
BREATH = hands_(m.stand(1, 5, 1.05, -8), (-.52, -.305, 1.115), (-.13, -.13, .98), (-.72, -.68, 0), (1, -.35, 0), left=(.305, -.105, 1.14), lpole=(1, .55, .1))
BREATH['hand.L'] = (0, 30, -40); BREATH['hips']['loc'] = (.11 * U, 0, -.022 * U); BREATH['chest'] = (-2, 5, 6); BREATH['head'] = (-1, -2, -8)
K = m.blink({}, 30, 70, shut=.25)
TOPW = A(-.80, -.62, 2.30)
for i, (t0, o) in enumerate(((4, (0, 0, 0)), (28, (-.12, .06, -.25)), (52, (.10, -.05, .10)))):      # sparks that leave the wing
    b_ = TOPW - END + A(*o)
    show(K, f'fx_spark{i}', (t0, 0, tuple(b_)), (t0 + 6, .8, tuple(b_ + A(-.04, .02, .16))), (t0 + 15, .6, tuple(b_ + A(.05, .05, .42))), (t0 + 24, 0, tuple(b_ + A(-.03, .08, .72))))
move('idle', 84, {0: READY, 42: BREATH, 84: READY}, K, wing={0: 0, 26: .07, 42: .03, 60: .08, 84: 0}, loop=True, step=3)

ATT, HIT = 60, 26
WIND = hands_(m.fight(1, .42, .95, 48, 4, (0, .55)), (-.46, .16, 1.42), (-.72, .60, .34), (.55, .80, 0), (.3, -.2, -1), left=(.1, -.3, 1.3), slide=.4, pole=(-1, .4, .2))
WIND['chest'] = (-4, -6, -28); WIND['head'] = (2, 6, 58)
SWING = hands_(m.fight(1, .55, 1.15, 30, 10, (0, -1.2)), (-.42, -.62, 1.34), (-.80, -.58, .16), (-.55, .80, 0), (.2, 0, -1), left=(.1, -.6, 1.3), slide=.9, pole=(-1, .3, .0))
STRIKE = hands_(m.fight(1, .85, 1.45, -4, 14, (0, -2.1)), (-.02, -1.12, 1.16), (.30, -.95, -.06), (-.95, -.30, 0), (0, .1, -1), left=(.1, -.8, 1.2), slide=1.2, pole=(-.9, .2, -.4))
STRIKE['chest'] = (8, 4, 20); STRIKE['head'] = (-8, 0, -16)
FOLLOW = hands_(m.fight(1, .82, 1.45, -12, 13, (0, -2.15)), (.12, -1.08, 1.14), (.78, -.62, -.04), (-.62, -.78, 0), (.3, .4, -1), left=(.2, -.8, 1.2), slide=1.2, pole=(-.8, .1, -.5))
FOLLOW['chest'] = (8, 4, 32); FOLLOW['head'] = (-8, 0, -20)
BACK = hands_(m.fight(1, .25, .75, 18, 4, (0, -.6)), (-.38, -.62, 1.22), (-.10, -.42, .90), (-.75, -.60, 0), (1, -.3, 0), left=(.36, -.36, 1.20), slide=.5)
K = m.blink({}, 52)
for k in range(ARC):
    t0 = HIT - 6 + 1.3 * k
    show(K, f'fx_arc{k}', (round(t0), .82), (round(t0) + 2, 1.0), (HIT + 4, 1.05), (HIT + 5 + k // 2, (1.06, .3, 1.06)), (HIT + 7 + k // 2, 0))
show(K, 'fx_sign', (HIT - 1, .25), (HIT + 3, 1.0), (HIT + 9, 1.10), (HIT + 13, 0))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.3), (HIT + 9, 1.5), (HIT + 11, 0))
for i, (d, o) in enumerate(FL):
    e = END + A(sin(2 * pi * (i + .5) / NF) * .30, .10, cos(2 * pi * (i + .5) / NF) * .26) - o
    a_ = math.degrees(2 * pi * (i + .5) / NF)
    r_ = (90 * 0, a_ - 180 + 180, 0)
    j = i % 3
    show(K, f'fx_flame{i}', (HIT, .15, tuple(e), r_), (HIT + 4 + j, 1.6, tuple(e + A(sin(math.radians(a_)), 0, cos(math.radians(a_))) * .10), r_), (HIT + 9 + j, (1.1, 1.5, 1.1), tuple(e + A(sin(math.radians(a_)), 0, cos(math.radians(a_))) * .28), r_), (HIT + 15 + j, (.1, .5, .1), tuple(e + A(sin(math.radians(a_)), 0, cos(math.radians(a_)) + .3) * .75), r_))
for i, d in enumerate(SP):
    s_ = .9 + .35 * (i % 3)
    show(K, f'fx_spark{i}', (HIT, .5, (0, 0, 0)), (HIT + 6, 1.5, tuple(d * .8 * s_)), (HIT + 14, 1.1, tuple(d * 1.25 * s_ + A(0, 0, .05))), (HIT + 24, 0, tuple(d * 1.4 * s_ + A(0, 0, .35))))
move('attack', ATT, {0: READY, 11: WIND, 16: WIND, 21: SWING, HIT: STRIKE, HIT + 5: FOLLOW, HIT + 12: FOLLOW, 48: BACK, ATT: READY}, K,
     wing={0: 0, 11: .12, 17: .05, 24: 1.05, 28: 1, HIT + 12: 1, 50: .1, ATT: 0}, grip={0: 0, 9: 1, 41: 1, 50: 0, ATT: 0}, hit=HIT)

DEF, GA, GB = 62, 14, 44


def cover(z=0.0, y=0.0, lean=0):
    p = m.fight(1, .92, 1.0, 34, 16 + lean, (0, .25 + y))
    p['head'] = (-14, 0, 14)
    return hands_(p, (-.40, -.56 + y * U, .66 + z), (.90, -.06, .43), (-.43, -.10, .90), (.1, .6, -1), left=(.24, -.46 + y * U, 1.14 + z), lpole=(1, .5, -.6), slide=-.1, pole=(-.8, .6, -.4))


CV, CV2 = cover(), cover(-.05, .30, 5)
K = m.blink({}, 27, shut=.4)
SHC = np.array(m._D({k: v for k, v in CV.items() if k[0] != '_'}, 'glaive') @ Vector(W_)) + A(0, -.10, 0)
show(K, 'fx_sign', (GA - 2, .5, tuple(SHC - END), (0, 0, 0)), (GA + 3, 1.0, tuple(SHC - END), (0, 0, 0)), (24, .93, tuple(SHC - END)), (28, 1.18, tuple(SHC - END)), (34, .95, tuple(SHC - END)), (GB, .95, tuple(SHC - END)), (GB + 5, 0, tuple(SHC - END)))
show(K, 'fx_ground', (GA - 4, .3, (0, -.2, 0)), (GA + 4, .95, (0, -.2, 0)), (26, .90, (0, -.2, 0)), (30, 1.15, (0, -.2, 0)), (GB, .95, (0, -.2, 0)), (GB + 6, 0, (0, -.2, 0)))
for i, (d, o) in enumerate(FL):
    j = i % 3
    show(K, f'fx_flame{i}', (GA - 3 + j, .1, (0, -.2, 0)), (GA + 4 + j, (.8, .85, .8), (0, -.2, 0)), (24, (.75, .65, .75), (0, -.2, 0)), (30, (1, 1.35, 1), tuple(d * .12 + A(0, -.2, 0))), (37, (.75, .7, .75), (0, -.2, 0)), (GB, (.75, .8, .75), (0, -.2, 0)), (GB + 6 + j, 0, (0, -.2, 0)))
for i, d in enumerate(SP):
    o = SHC + A(0, -.05, .35) - END
    show(K, f'fx_spark{i}', (25, .4, tuple(o)), (31, 1.3, tuple(o + d * A(.9, -.5, .8))), (40, .8, tuple(o + d * A(1.2, -.7, 1.0))), (48, 0, tuple(o + d * A(1.3, -.8, 1.2))))
move('defend', DEF, {0: READY, 11: CV, 23: CV, 27: CV2, 33: CV, GB: CV, DEF: READY}, K, wing={0: 0, 5: .05, GA: 1.04, 18: 1, GB: 1, 56: .02, DEF: 0}, guard=(GA, GB))

# summon: kneeling behind the open wing in a ring of fire; it is flung up, burns once like a banner, and folds into the blade
SUM = 58


def kneel(lift=0.0, bow=1.0):
    p = m.stand(1, -8, 1, 0, .4)
    p['hips'] = dict(rot=(8, 0, -10), loc=(0, .10, -(1.86 - lift) * U))
    p['spine'] = (10 * bow, 0, 3); p['chest'] = (10 * bow, 0, 4); p['neck'] = (12 * bow, 0, 0); p['head'] = (16 * bow, 0, 3)
    m.place(p, 'leg.L', (.16, -.34, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.14, .48, an + .13), (-.15, -1, -.8), quat((58, 0, -6)))
    return p


KN = hands_(kneel(), (-.40, -.62, .54), (.90, -.06, .43), (-.43, -.12, .90), (.1, .6, -1), left=(.24, -.48, .86), lpole=(1, .5, -.6), slide=-.1, pole=(-.8, .6, -.4))
RISE = hands_(m.fight(-1, .30, .85, 20, 2), (-.42, -.66, 1.22), (.10, -.45, .88), (-.86, -.42, -.10), (1, -.2, -.2), left=(.42, -.30, 1.25))
HAIL = m.stand(1, 6, 1.15, 0, .5)
HAIL['chest'] = (-7, 5, 2); HAIL['neck'] = (0, 0, 0); HAIL['head'] = (-7, -3, -4)
HAIL = hands_(HAIL, (-.44, -.26, 1.66), (-.18, -.10, .98), (-.7, -.7, 0), (.9, -.45, 0), left=(.52, -.12, 1.12), lpole=(1, .5, .2), pole=(-1, .3, -.4))
K = m.blink({}, 6, shut=.1)
show(K, 'fx_ground', (2, .3), (10, 1.0), (16, .92), (23, 1.6), (28, 1.9), (30, 0))
for i, (d, o) in enumerate(FL):
    j = i % 3
    show(K, f'fx_flame{i}', (2 + j, .1), (9 + j, (1, 1.05, 1)), (15, (1, .75, 1), tuple(d * -.05)), (21 + j, (1.3, 1.8, 1.3), tuple(d * .35)), (27 + j, (1.0, 1.1, 1.0), tuple(d * .75)), (32 + j, (.3, .1, .3), tuple(d * 1.0)))
UPW = np.array(m._D({k: v for k, v in HAIL.items() if k[0] != '_'}, 'glaive') @ Vector(W_)) + A(.05, -.12, 0)
show(K, 'fx_sign', (25, .3, tuple(UPW - END), (0, 0, 0)), (31, 1.15, tuple(UPW - END), (0, -20, 0)), (37, 1.2, tuple(UPW - END), (0, -20, 0)), (42, 0, tuple(UPW - END), (0, -20, 0)))
for i, d in enumerate(SP):
    o = UPW - END
    show(K, f'fx_spark{i}', (28, .4, tuple(o)), (34, 1.4, tuple(o + d * .75)), (42, 1.0, tuple(o + d * 1.05)), (52, 0, tuple(o + d * 1.15 + A(0, 0, .3))))
move('summon', SUM, {0: KN, 13: KN, 22: RISE, 30: HAIL, 38: HAIL, SUM: READY}, K, wing={0: 1, 14: .94, 19: .80, 28: 1.05, 32: 1, 39: 1, 51: .02, SUM: 0})

if '--stat' in sys.argv:
    m._dress()
    from collections import Counter
    c_ = Counter()
    for g in m.parts:
        c_[g.mat.split(':')[0], g.w[1][0] if g.w[0] == 'rigid' else 'body:' + max(g.w[1], key=lambda b: np.sum(g.w[1][b])) if g.w[0] == 'map' else 'skin'] += sum(len(f) - 2 for f in g.f)
    print(sum(c_.values()))
    for k, v in c_.most_common(30):
        print(k, v)
    print(sorted((sum(len(f) - 2 for f in g.f) for g in m.parts), reverse=True)[:24])
    sys.exit()
VIEWS = dict(all=(('body', 20, 5), ('body', 160, 8), ('body', 45, 58), ('body', -135, 58)),
             head=(('head', 35, 4), ('head', 90, 4), ('head', 0, 0), ('head', 160, 20)),
             chest=((A(0, 0, 1.3), .8), (A(0, 0, 1.3), .8), (A(-.45, -.3, 1.1), .6), (A(0, 0, .7), 1.1)),
             wing=((A(-.75, -.5, 2.1), 1.5), (A(-.75, -.5, 2.1), 1.5), (A(-.6, -.4, 1.6), .7), (A(0, -.1, .35), .9)))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):       # quick pictures while modelling: look.png head
        clip, *fr = [a for a in sys.argv[2:] if a[:2] != '--'] or ['']
        if clip in VIEWS:
            v = VIEWS[clip]
            if clip in ('chest', 'wing'):
                v = [(q, y, p) for q, (y, p) in zip(v, ((20, 4), (160, 8), (35, 8), (30, 8)) if clip == 'chest' else ((45, 8), (-135, 58), (35, 8), (30, 8)))]
            m.preview(sys.argv[1], v, size=760)
        else:
            m.preview(sys.argv[1], [('body', 35, 12)] * len(fr), clip, [int(x) for x in fr], size=560)
    else:
        m.finish(card=dict(clip='summon', frame=48, yaw=38, pitch=2, zoom=1.08), ao_tint='#4a1a14', ao=0 if '--draft' in sys.argv else .5, soft=1)

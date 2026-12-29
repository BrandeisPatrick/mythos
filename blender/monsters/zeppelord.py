"""Zeppelord, Admiral of the Copper Sky: an air admiral. A closed brass mask with a steel moustache and one lens for an eye under a leather bicorne,
a long coat of copper cloth with petrol lining, braids and polished buttons, a half cape on the left shoulder. A yoke on his back holds two fine chains;
on them a rigid airship hovers behind his shoulder. His telescope is a cannon with a glowing coil in its open chamber.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('zeppelord', 'Zeppelord, Admiral of the Copper Sky', H=3.05, build=dict(mix=1.0, wide=1.03, legs=1.09, jaw=.5, heads=7.7, arm=1.0), deck='Clockwork',
          attribute='WIND', type='Warrior', level=7, atk=2700, defense=2500, accent='#ffb06a', range='ranged',
          lore='He was given command of the sky on the condition that he never land. In two hundred years he has touched the ground once, to accept its surrender.')
m.budget = 120000
U = m.U
C0, C1, C2, C3 = '#6b2a14', '#b85f33', '#ea9766', '#ffd4b2'            # polished copper, dark to light
B0, B1, B2 = '#7a4a12', '#d9a03a', '#ffe6a6'                            # brass
L0, L1, L2 = '#251711', '#432a1e', '#75503a'                            # leather
T0, T1, T2 = '#0a2b33', '#14505b', '#3d9aa0'                            # petrol: lining, facings, enamel
ST0, ST1, ST2 = '#7f858b', '#cfd3d4', '#ffffff'                         # steel of the moustache
IV, IV2 = '#fff4e2', '#cdb693'
INK, TEAL = '#16232a', '#7dfff0'
CT0, CT1 = '#4c1d10', '#a04e2c'                                           # the coat: copper cloth
SIDES = ((1, '.L'), (-1, '.R'))
ux = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

_add = m.add


def _keep(g, *a, **kw):
    out = _add(g, *a, **kw)
    out.keep = getattr(g, 'keep', False)
    return out


m.add = _keep


def kp(g):
    g.keep = True
    return g


m.hands(left=105, right=140)
m.suit(L0, lines=False)
HC = m.HC
hp = lambda x, y, z: HC + A(x, y, z) * U


# ================================================================ tools
def gear(R, n=12, h=.05, tooth=.16, k=4):
    """A round-toothed wheel about +Z, front at +h."""
    a = np.linspace(0, 2 * pi, n * k, endpoint=False) + pi / (n * k)
    r = R * (1 + tooth * np.clip(1.6 * cos(a * n), -1, 1) * .5)
    return rings([np.stack([r * s_ * cos(a), r * s_ * sin(a), np.full(len(a), z)], 1) for s_, z in ((1.0, -h), (1.0, h * .7), (.94, h), (.66, h), (.60, h * .5))], True)


def turn(prof, seg=28, res=1, k=U):
    return lathe([(r * k, z * k) for r, z in prof], seg, res, 180)


def knob(p, n, r=.04, bone=None, w=None, col=B1):
    """A polished button: rolled foot, domed face. r in heads."""
    g = turn([(r, -.4 * r), (r * 1.08, .05 * r), (r * .92, .26 * r), (r * .72, .24 * r), (r * .45, .50 * r), (0, .60 * r)], 14)
    g.aim(p, unit(n), UP if abs(unit(n)[2]) < .9 else FRONT).paint(col).use('metal')
    return m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))


def rope(P, N, R, turns, col=B1, closed=False, shade=B0, sides=5, k=2):
    """A twisted cord of two strands along P."""
    P = np.asarray(P, float); N = np.broadcast_to(np.asarray(N, float), P.shape)
    Q, M_ = (np.vstack([P, P[:1]]), np.vstack([N, N[:1]])) if closed else (P, N)      # enough points for every twist
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    x = np.linspace(0, d[-1], int(turns * 6) + 1); x = x[:-1] if closed else x
    P, N = (np.stack([np.interp(x, d, q[:, i]) for i in range(3)], 1) for q in (Q, M_))
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    T = ux(T); N = ux(N - T * (N * T).sum(1, keepdims=True)); S = np.cross(T, N)
    f = np.arange(len(P)) / (len(P) if closed else len(P) - 1)
    out = []
    for i in range(k):
        a = 2 * pi * (turns * f + i / k)
        d = S * cos(a)[:, None] + N * sin(a)[:, None]
        g = cord(P + d * R * .46, d, R * .62, 1, closed, None, col, sides)
        out.append(g)
    g = many(out); g.keep = True
    return g


def swoop(P, nrm, w, t, cols, bone, rim=B2, mat='metal', cup=-.15, sides=16, rimw=.13):
    """A smooth curved blade of plate through points in metres, light towards its end."""
    P = spline(np.asarray(P, float), 7)
    k = np.linspace(0, 1, len(P))
    pr = np.minimum(1, .45 + 1.9 * k) * np.sqrt(np.clip(1 - np.maximum((k - .55) / .45, 0) ** 2.4, .0025, 1))
    g = sweep(P, nrm, w / 2 * pr, np.maximum(t / 2 * np.minimum(1, .3 + pr), .002), cup, sides, 0)
    tone(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])], cols[0], rim, rimw)
    m.add(g.use(mat), bone)


# ================================================================ the mask: a stern man's face of brass
gs = lambda q, s: np.exp(-(q / s) ** 2)
FW = 1.22                                                                # how far it reaches round the head (radians)


def relief(x, z):
    """How far the face stands out, in heads; x along the cheek, z up from the middle of the head, both in heads."""
    ax = np.abs(x)
    u = np.clip((ax - .03) / .30, 0, 1)
    zb = .070 + .105 * u ** .9
    brow = .050 * gs(z - zb, .036 + .012 * u) * smoothstep(ax, .0, .05) * smoothstep(ax, .43, .30)
    fore = .018 * gs(z - .23, .09) * gs(ax - .14, .10)
    sock = -.060 * gs(ax - .185, .105) * gs(z - .012 - .16 * (ax - .18), .060)
    nl = np.clip((.09 - z) / .24, 0, 1)
    nose = (.030 + .085 * nl ** 1.1) * np.exp(-(ax / (.034 + .024 * nl)) ** 2.6) * smoothstep(z, .15, .06) * smoothstep(z, -.185, -.145)
    wing = .032 * gs(ax - .058, .026) * gs(z + .130, .030)
    cheek = .036 * gs(ax - .275, .085) * gs(z + .085 - .20 * (ax - .27), .050)
    hollow = -.022 * gs(ax - .30, .08) * gs(z + .24, .08)
    fold = -.016 * gs(ax - .10 - .25 * np.clip(-.13 - z, 0, .3), .018) * smoothstep(z, -.36, -.30) * smoothstep(z, -.10, -.14)
    muzz = .034 * np.exp(-(ax / .15) ** 2.6) * gs(z + .27, .10)
    lipl = .020 * np.exp(-(ax / .085) ** 2.5) * gs(z + .335, .022)
    chin = .050 * np.exp(-(ax / .125) ** 2.4) * gs(z + .485, .065)
    return brow + fore + sock + nose + wing + cheek + hollow + fold + muzz + lipl + chin


def base(az, z, o=0.0):
    """The smooth head below the relief: point and outward direction."""
    az, z = np.broadcast_arrays(np.asarray(az, float), np.asarray(z, float))
    lo_ = np.clip(-z / .60, 0, 1.1); hi_ = np.clip(z / .66, 0, .98)
    rx = (.405 * (1 - .36 * lo_ ** 1.9) * np.sqrt(1 - hi_ ** 2.2)) + o
    ry = (.435 * (1 - .13 * lo_ ** 2.2) * np.sqrt(1 - hi_ ** 2.4)) + o
    P = np.stack([sin(az) * rx, -cos(az) * ry, z], -1)
    n = ux(np.stack([sin(az) / rx, -cos(az) / ry, .55 * lo_ * -1 + .35 * hi_], -1))
    return HC + P * U, n


def on_mask(x, z, h=0.0):
    """Point and normal on the finished face; x, z, h in heads."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    f = lambda a, b: (lambda q: q[0] + q[1] * relief(a, b)[..., None] * U)(base(a / .42, b))
    e = 4e-3
    P = f(x, z)
    n = ux(np.cross(f(x + e, z) - f(x - e, z), f(x, z + e) - f(x, z - e)))
    return P + n * (np.asarray(h, float) * np.ones(x.shape))[..., None] * U, n


zlow = lambda s: -.585 + .30 * np.abs(s) ** 2.1
ns, nt = 63, 66
s = np.linspace(-1, 1, ns); s = np.sign(s) * (.55 * np.abs(s) + .45 * np.abs(s) ** 1.7)
t = np.linspace(0, 1, nt)
S_, T_ = np.meshgrid(s, t)
Z_ = zlow(S_) + (.40 - zlow(S_)) * T_
X_ = S_ * FW * .42
P, N = on_mask(X_, Z_)
sm = relief(X_, Z_)
i = np.arange(ns * nt).reshape(nt, ns)
f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
g = Geo(P.reshape(-1, 3), f, mat='metal', sharp=180)
if (g.normals() * N.reshape(-1, 3)).sum() < 0:
    g.f = [q[::-1] for q in g.f]
g.col[:, :3] = ramp([(0, B0), (.40, B1), (1, B2)], np.clip(.40 + .20 * (Z_ + .1) / .4 + 6.5 * sm, 0, 1).ravel())
ax_ = np.abs(X_)
g.tint('#3a1d08', np.clip(.95 * gs(ax_ - .185, .085) * gs(Z_ - .008 - .16 * (ax_ - .18), .042) + .7 * gs(ax_ - .10 - .25 * np.clip(-.13 - Z_, 0, .3), .014) * smoothstep(Z_, -.34, -.28) * smoothstep(Z_, -.10, -.14)
                          + .85 * np.exp(-(ax_ / .10) ** 4) * gs(Z_ + .305 - .3 * ax_ ** 2 * 3, .009) + .6 * gs(X_, .012) * smoothstep(Z_, .05, .09) * smoothstep(Z_, .19, .12), 0, 1).ravel())
m.add(g, 'head').keep = True
# its strong outline: a dark roll, then a bright one
loop = np.concatenate([[(x, zlow(x)) for x in np.linspace(-1, 1, 40)], [(1, z) for z in np.linspace(zlow(1), .36, 12)[1:]]])
loop = np.vstack([[(-1, z) for z in np.linspace(.36, zlow(1), 12)[:-1]], loop])
P, N = on_mask(loop[:, 0] * FW * .42, loop[:, 1])
c_ = ux(P - (HC + A(0, .05, -.05) * U)) * .6 + N
m.add(cord(P - N * .010 * U + ux(P - HC) * .012 * U, c_, .040 * U, 1, False, None, L0, 10, 'bone'), 'head')
m.add(cord(P + N * .010 * U, c_, .020 * U, 1, False, None, B2, 8), 'head')
for q_ in (1, -1):                                                       # engraved lines that follow the bones of the face
    for pts, r in (([(.05, .245), (.17, .285), (.30, .27), (.40, .20)], .007), ([(.40, .02), (.35, -.09), (.36, -.20), (.29, -.35)], .007), ([(.445, .0), (.40, -.10), (.41, -.20), (.34, -.34)], .005)):
        c = spline(np.array([(a, b, 0) for a, b in pts], float), 7)
        P, N = on_mask(q_ * c[:, 0], c[:, 1], .004)
        k = np.linspace(0, 1, len(P))
        m.add(cord(P, N, r * U * np.minimum(1, .3 + 5 * np.minimum(k, 1 - k)), .6, False, None, B0, 6, 'bone'), 'head')
# the eyes: a narrow burning slit on his right, a lens on his left
for q_, n_ in SIDES:
    c, n = on_mask(np.array(q_ * .185), np.array(.010))
    m.bone('eye' + n_, c, c + A(0, 0, .12 * U), 'head')
for b in ('mouth', 'shout'):
    m.bone(b, hp(0, -.45, -.3), hp(0, -.45, -.22), 'head')
t = np.linspace(0, 2 * pi, 26, endpoint=False)
ex = cos(t) * .100; ez = np.where(sin(t) > 0, .55, 1.0) * sin(t) * .036 * (1 - .35 * cos(t))
c, n = on_mask(np.array(-.185), np.array(.012))
n = unit(n * [1, 1, .3]); sx = unit(np.cross(UP, n)); su = np.cross(n, sx)
for k, col, l in ((1.0, '#0b2b2e', .020), (.80, TEAL, .030), (.40, '#ffffff', .038)):
    P = c + np.outer(-ex * k, sx) + np.outer(ez * k + .30 * ex * k, su); P = c + (P - c) * U + n * l * U
    g = Geo(np.vstack([P, P.mean(0) + n * .006 * U]), [(i, (i + 1) % 26, 26) for i in range(26)], sharp=180)
    if (g.normals() @ n).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    m.add(g.paint(col).use('bone' if k == 1 else 'glow:' + (TEAL if k > .5 else '#ffffff')), 'eye.R')
o, n = on_mask(np.array(.185), np.array(.012))
n = unit(n * [.8, 1, .15] + FRONT * .5); o = o + n * .050 * U
LENS = lambda g: g.aim(o, n, UP)
m.add(LENS(turn([(.096, -.09), (.128, -.06), (.140, -.01), (.136, .030), (.118, .046), (.102, .036), (.094, .004), (.090, -.03)], 36, 2)).paint(B1).tint(B2, lambda v, nn: smoothstep((v - o) @ n, .02 * U, .045 * U)).use('metal'), 'head')
m.add(LENS(turn([(.098, -.010), (.07, .008), (.035, .018), (0, .021)], 30, 2)).paint('#07343a').use('gem'), 'head')
m.add(LENS(ring(.072 * U, .008 * U, 32, 6, sharp=180).move(0, 0, .010 * U)).paint(TEAL).use('glow:' + TEAL), 'head')
sl = np.linspace(-1, 1, 11)
m.add(LENS(sweep(np.stack([sl * .058, sl * .020, .024 + 0 * sl], 1) * U, A(0, 0, 1), .020 * U * np.sqrt(np.clip(1 - sl ** 2, .004, 1)), .005 * U, 0, 10)).paint('#e8fffc').use('glow:' + TEAL), 'eye.L')
for i in range(8):
    a = 2 * pi * i / 8
    m.add(LENS(ball((.011 * U, .011 * U, .008 * U), 8, 5).move(.126 * U * cos(a), .126 * U * sin(a), .040 * U)).paint(B2).use('metal'), 'head')
# moustache and beard: brushed steel in strands, swept like two wings
rnd = 3
for q_ in (1, -1):
    for j, (pts, W, sd) in enumerate((([(.015, -.205, .030), (.12, -.238, .055), (.25, -.225, .060), (.38, -.150, .075), (.47, -.045, .115), (.50, .045, .150)], .150, 3),
                                      ([(.03, -.250, .020), (.13, -.300, .040), (.22, -.318, .050), (.29, -.295, .075), (.335, -.240, .105)], .105, 3))):
        c = spline(np.array(pts), 5)
        P, N = on_mask(q_ * np.minimum(c[:, 0], .44), c[:, 1])
        P = P + N * c[:, 2:3] * U + np.outer(np.maximum(c[:, 0] - .44, 0) * q_, A(1, .2, 0)) * U
        g = lock(P, N + A(0, -.3, .25), W * U, .040 * U, (ST0, ST1, ST2), sd, seed=5 + j, sheen=.45, taper=.35, root=.55, cup=-.10)
        g.use('metal').surface('smooth')
        m.add(g, 'head').keep = True
for x0, L_, W in ((0, .40, .15), (.062, .30, .11), (-.062, .30, .11)):
    q = np.linspace(0, 1, 9)
    P0, N0 = on_mask(np.array(x0), np.array(-.43))
    P = P0 + N0 * .012 * U + np.outer(q * L_, A(x0 * .3, -.10, -1)) * U + np.outer(sin(q * pi) * .045, A(0, -1, 0)) * U
    g = lock(P, A(x0 * 3, -1, .1), W * U, .045 * U, (ST0, ST1, ST2), 3, seed=2, sheen=.4, taper=.25, root=.7, cup=-.1)
    m.add(g.use('metal').surface('smooth'), 'head').keep = True

# behind the mask: a coif of dark leather, copper guards over the ears and the nape
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .012 * U) for e in np.linspace(-1.25, 1.35, 20)], True)
m.add(g.paint(L1).use('skin'), 'head')
for j, (z0, W, R_) in enumerate(((-.06, .26, .475), (-.27, .24, .500))):
    a = np.linspace(1.50, 2 * pi - 1.50, 27)
    P = HC + np.stack([sin(a) * R_ * .92, -cos(a) * R_ * 1.02, z0 - .05 * np.abs(sin(a)) * j + 0 * a], 1) * U
    N = np.stack([sin(a), -cos(a), 0 * a - .25], 1)
    k = np.linspace(-1, 1, 27)
    g = sweep(P, N, W / 2 * U * np.sqrt(np.clip(1 - np.abs(k) ** 5, .02, 1)), .022 * U, -.18, 14)
    tone(g, [(0, C1), (.5, C2), (1, C1)], C0, B1, .14)
    m.add(g.use('metal'), 'head' if j < 2 else 'neck')
for q_ in (1, -1):
    o_, n = hp(q_ * .445, .045, .0), unit(A(q_, -.05, .05))
    m.add(turn([(0, .085), (.055, .085), (.070, .060), (.125, .060), (.155, .035), (.165, 0), (.15, -.05)], 30, 1).aim(o_, n, UP).paint(B1).tint(C1, lambda v, nn: smoothstep(np.linalg.norm(np.cross(v - o_, n), axis=1), .150 * U, .135 * U) * smoothstep(np.linalg.norm(np.cross(v - o_, n), axis=1), .07 * U, .085 * U)).use('metal'), 'head')
    m.add(gear(.060 * U, 8, .018 * U).aim(o_ + n * .085 * U, n, UP).paint(B2).use('metal'), 'head')
P = spline(np.array([o + A(.10, .02, -.09) * U, o + A(.165, .07, -.24) * U, o + A(.18, .22, -.30) * U, hp(.47, .02, -.12)]), 8)     # the chain of the lens
m.add(cord(P, FRONT, .012 * U, 1, False, None, B2), 'head')

# ================================================================ the bicorne: dark leather between two tall curved flaps
HZ, WX = .285, 1.04


def flap(sg, high, lean, cols, off=0.0, n=43):
    """Front (sg -1) or back (+1) flap of the hat, one closed sheet. u across, v up."""
    u, v = np.linspace(-1, 1, n), np.linspace(0, 1, 7)
    base_ = HZ - .17 * np.abs(u) ** 2.4 + .07 * np.abs(u) ** 8 + .02
    top = HZ + high * (1 - np.abs(u) ** 2.1) ** .85 - .13 * np.abs(u) ** 2.4 + .13 * np.abs(u) ** 8 + .05
    yy = .545 * np.sqrt(np.clip(1 - (.965 * u) ** 2, 0, 1)) ** 1.15

    def pt(k, o):
        z = base_ + (top - base_) * k
        y = sg * (yy + lean * k * (1 - np.abs(u) ** 2) + off + o * .8)
        return np.stack([u * WX * (1 - .03 * k), y + .02, z], 1) * U + HC
    t = .024
    rows = [pt(k, t) for k in v] + [pt(1.015, 0)] + [pt(k, -t) for k in v[::-1]] + [pt(-.01, 0)]
    G = np.array(rows)
    r, c = G.shape[:2]
    idx = np.arange(r * c).reshape(r, c)
    f = [(idx[i, j], idx[i, j + 1], idx[(i + 1) % r, j + 1], idx[(i + 1) % r, j]) for i in range(r) for j in range(c - 1)]
    g = Geo(G.reshape(-1, 3), f, sharp=180)
    vol = sum(np.dot(g.v[q[0]] - HC, np.cross(g.v[q[1]] - HC, g.v[q[2]] - HC)) for q in f[: (len(v) - 1) * (c - 1)])
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    k = np.repeat(np.concatenate([v, [1], v[::-1], [0]]), c)
    outer = np.repeat(np.arange(r) <= len(v), c)
    g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], .10 + .9 * k)
    g.tint(T1, (~outer) * 1.0)
    m.add(g.use('skin'), 'head')
    N = np.tile(A(0, sg, .25), (c, 1))
    m.add(cord(pt(1.0, 0), N, .034 * U, 1, False, None, B1, 8), 'head')
    m.add(cord(pt(.80, t)[4:-4], N[4:-4], .013 * U, 1, False, None, B1), 'head')
    m.add(cord(pt(.0, t * .5), N, .020 * U, 1, False, None, B1, 8), 'head')
    return pt


front = flap(-1, .55, .10, (L0, L2))
back = flap(1, .69, .02, (L0, L2))
k = np.linspace(-1, 1, 21)
P = np.stack([k * WX * .97, 0 * k + .02, HZ + .15 * (1 - k ** 2) - .12 * np.abs(k) ** 2.4], 1) * U + HC
m.add(sweep(P, UP, .47 * U * np.maximum(1 - np.abs(k) ** 2.4, .0025) ** .5, .25 * U * np.maximum(1 - np.abs(k) ** 2.2, .003) ** .6, 0, 18).paint(L1).use('skin'), 'head')
cc, cn = hp(0, -.655, HZ + .32), unit(A(0, -1, .12))                      # the cockade: a petrol rosette, a gear, a lit stone, swept wings
for q_ in (1, -1):
    for j in range(3):
        P = [cc + A(q_ * .14, .02, .02 - .07 * j) * U, cc + A(q_ * (.36 - .03 * j), .05, .10 - .095 * j) * U, cc + A(q_ * (.60 - .08 * j), .13, .09 - .115 * j) * U, cc + A(q_ * (.80 - .15 * j), .24, -.01 - .115 * j) * U]
        swoop(P, FRONT + UP * .1, .105 * U, .036 * U, (B0, B1, B2), 'head', None)
a = np.linspace(0, 2 * pi, 80, endpoint=False)
r = .205 + .013 * cos(a * 16)
g = rings([np.stack([r * s_ * cos(a), r * s_ * sin(a), 0 * a + z + .006 * cos(a * 16) * (s_ > .4)], 1) * U for s_, z in ((1, -.02), (1.02, .012), (.72, .045), (.35, .050))], True)
m.add(g.aim(cc, cn, UP).paint(T1).tint(T2, np.concatenate([np.tile(cos(a * 16) * .5 + .5, 4), [0, 0]])).use('cloth'), 'head')
m.add(gear(.120 * U, 12, .024 * U).aim(cc + cn * .065 * U, cn, UP).paint(B1).use('metal'), 'head')
m.jewel((cc + cn * .085 * U, cn, None), .056, TEAL, B2, bone='head')
kn = hp(.30, .24, HZ + .48)                                               # the plume springs from the left of the hat and falls back
m._tail('plume', [kn, kn + A(.05, .20, .30) * U, kn + A(.12, .56, .30) * U, kn + A(.17, .92, -.02) * U, kn + A(.20, 1.10, -.46) * U], .155 * U, (C0, '#e9a27a', '#fff0dc'), 5, 7)
m.add(turn([(.05, -.06), (.095, -.03), (.10, .04), (.07, .08)], 20, 2).aim(kn, unit(A(.05, .2, .3)), FRONT).paint(B1).use('metal'), 'head')

# ================================================================ body: the coat, its petrol facing with braids, a standing collar
cloth_ = lambda z0, z1: (lambda c: ramp([(0, CT0), (1, CT1)], (c.z - z0) / (z1 - z0)))
wide = lambda z: 4.6 + .165 * np.maximum(z - 102, 0)                      # half width of the facing
m.shell(lambda c: lo(c.z - 96, 136.5 - c.z - .06 * np.maximum(c.ax - 9, 0) ** 1.3, c.trunk + 2.0), .050, lambda c: ramp([(0, CT0), (1, CT1)], np.clip((c.z - 94) / 34 - .25 * gs(c.ax - 6.5 - .12 * np.maximum(c.z - 104, 0), 1.6) * (c.y > 1), 0, 1)), None, mat='cloth', relax=14)
m.shell(lambda c: lo(c.z - 100.5, 131.0 - c.z + .16 * c.ax, c.trunk + 1.5, wide(c.z) - c.ax - 60 * (c.y > 1)), .074, lambda c: ramp([(0, T0), (1, T1)], (c.z - 98) / 34), B1, mat='cloth', relax=8, trim_r=.014)
for k in (0, 1):                                                         # seams: the middle of the back, the two curved side seams
    m.seam((lambda c: c.x) if k == 0 else (lambda c: c.ax - 6.5 - .12 * np.maximum(c.z - 104, 0) - 30 * (c.y < -2)), lambda c: lo(c.y * 9 - 6, c.trunk, c.z - 97, 129 - c.z), .054, '#4a1c0e', .009, 'cloth')
for i in range(6):                                                       # braids across the facing, from button to button
    z = 104.2 + 4.7 * i
    x0 = float(wide(np.array(z))) - .8
    q = np.linspace(-1, 1, 9)
    pts = [(x * x0, z - 1.15 * (1 - abs(x)) ** 1.3) for x in q]
    m.draw(pts, off=.090, r=.0165, col=B1, taper=False)
    m.draw([(x, zz + 1.05) for x, zz in pts], off=.088, r=.0085, col=B2, taper=False)
    for q_ in (1, -1):
        s_ = m.spot(q_ * (x0 + 1.9), z + .2)
        if s_:
            knob(s_[0] + s_[1] * .078 * U, s_[1], .046, w=s_[2])
    s_ = m.spot(0, z - .9)
    g = ball((.030 * U, .055 * U, .024 * U), 10, 7)
    m.stick(g.move(0, 0, .100 * U).paint(B2).use('metal'), s_)
# the collar: a tall open ring, copper outside, petrol inside, a roll of brass on its edge
a = np.linspace(.58, 2 * pi - .58, 57)
rows = []
for q, o_ in [(k, 1) for k in np.linspace(0, 1, 6)] + [(1.02, 0)] + [(k, -1) for k in np.linspace(1, 0, 6)]:
    bk = .5 - .5 * cos(a)                                                # 0 front, 1 back
    r = .40 + .10 * q ** 1.4 + .016 * o_ + .10 * (1 - q) ** 2
    z = m.M(A(0, 0, 1.335))[2] + (.02 + .10 * bk) * U + q * (.34 + .07 * (1 - bk)) * U
    rows.append(np.stack([r * 1.05 * sin(a) * U, m.P['neck'][1] - .01 * U - r * 1.0 * cos(a) * U - .05 * U * q * (1 - bk), z], 1))
G = np.array(rows); r_, c_ = G.shape[:2]
idx = np.arange(r_ * c_).reshape(r_, c_)
f = [(idx[i, j], idx[i, j + 1], idx[(i + 1) % r_, j + 1], idx[(i + 1) % r_, j]) for i in range(r_) for j in range(c_ - 1)]
f += [tuple(idx[::-1, 0]), tuple(idx[:, -1])]
g = Geo(G.reshape(-1, 3), f, sharp=180)
if (g.normals()[:c_ * 5] * (g.v[:c_ * 5] - m.P['neck']) * [1, 1, 0]).sum() < 0:
    g.f = [x[::-1] for x in g.f]
g.col[:, :3] = np.where((np.arange(r_ * c_) < c_ * 7)[:, None], ramp([(0, CT0), (1, CT1)], np.repeat([0, .3, .5, .7, .9, 1] + [1] * 7, c_)), rgb(T1))
m.add(g.use('cloth'), 'chest')
N = np.stack([sin(a), -cos(a), 0 * a + .3], 1)
m.add(cord(np.vstack([G[:7, 0], G[6, 1:-1], G[6:0:-1, -1], G[0, -1:]]), np.vstack([np.tile(N[0], (7, 1)), N[1:-1], np.tile(N[-1], (7, 1))]), .017 * U, 1, False, None, B1), 'chest')
m.add(cord(G[4] + N * .012 * U, N, .010 * U, 1, False, None, B1), 'chest')
for q_ in (1, -1):                                                       # a braided leaf on each corner
    c = G[2, 4 if q_ > 0 else -5]
    n = unit(c - m.P['neck'] * [1, 1, 0] - A(0, 0, c[2]))
    g = petal(c - UP * .05 * U, UP, n, .22 * U, .13 * U, 0, bud(9, .7, .5, .5), .02 * U, -.15, 10, 0, .012 * U)
    m.add(tone(g.move(*(n * .02 * U)), [(0, B1), (1, B2)]).use('metal'), 'chest')
m.gorget((T0, T1), 1, None, high=141.6, wide=1.02, mat='cloth', point=4.0)            # a petrol neckcloth fills the opening
# aiguillette: two twisted cords from the right shoulder to the facing
for j, d in enumerate((0, 3.0)):
    q = spline(np.array([(-14.0, 0, 129.5 - .6 * j), (-12.0, 0, 121.5 - d), (-8.5, 0, 118.6 - d * 1.1), (-5.6, 0, 122.5 - d * .4)]), 9)
    h = [x for x in (m.spot(x, z) for x, _, z in q) if x]
    P, N, W = (np.array([x[i] for x in h]) for i in range(3))
    P, N, W = m._smooth_line(P + N * (.105 + .012 * sin(np.linspace(0, pi, len(P))))[:, None] * U, N, W, False, 4, .040 * U)
    g = rope(P, N, .026 * U, 9, B1)
    m.fit(g)
# belt: broad leather, a gear for a buckle
m.belt(101.2, .20, .072, L1, B1, tilt=0, thick=.040)
b_ = m.torso(np.zeros(1), 101.2, np.array([.140 * U]))[0]
m.add(turn([(.0, .035), (.165, .035), (.19, .02), (.20, -.01), (.18, -.04)], 36, 1).aim(b_, FRONT, UP).paint(C1).use('metal'), 'hips')
m.add(gear(.150 * U, 14, .022 * U, .14).aim(b_ + FRONT * .045 * U, FRONT, UP).paint(B1).use('metal'), 'hips')
m.jewel((b_ + FRONT * .062 * U, FRONT, None), .068, TEAL, B2, bone='hips')

# ================================================================ the tails of the coat
GAP, FLARE, LEN, DEEP, PL, TOPZ, OFF = 1.05, .92, 3.55, .055, 9, 101, .072
hem = lambda a: .84 + .16 * smoothstep(np.abs(a), .6, 1.9)
m.skirt(TOPZ, LEN, FLARE, gap=GAP, pleats=PL, col=(CT0, CT1), inside=T1, trim=B1, off=OFF, deep=DEEP, nb=12, seg=100, hem=lambda a: float(hem(a)), line=False)


def coat(a, q, h=0.0):
    """Point and normal on the outside of the tails; a angle (0 front, + his left), q 0..1 down, h heads above the cloth."""
    a, q, h = (np.asarray(v, float) for v in np.broadcast_arrays(a, q, h))

    def pt(a, q):
        sh = a.shape; a, q = a.ravel(), q.ravel()
        b = np.mod(a, 2 * pi); s1 = np.where(b > pi, b - 2 * pi, b)
        tp = m.torso(b, TOPZ, OFF * U)
        hm = hem(s1)
        w = cos((b - GAP / 2) / (2 * pi - GAP) * 2 * pi * PL); w = np.sign(w) * np.abs(w) ** .8
        R = np.stack([sin(b), -cos(b), 0 * b], 1)
        P = tp - np.outer(q * hm * LEN * U, UP) + R * ((FLARE * (1 - (1 - np.clip(q * hm, 0, 1.3) / 1.3) ** 1.7) * 1.06 + DEEP * w * smoothstep(q, 0, .5) * (.5 + .5 * q) + .009) * U)[:, None]
        return P.reshape(*sh, 3)
    e = .02
    P = pt(a, q)
    n = ux(np.cross(pt(a + e, q) - pt(a - e, q), pt(a, q - e) - pt(a, q + e)))
    return P + n * h[..., None] * U, n


def coat_w(a, q):
    a, q = np.mod(np.ravel(a), 2 * pi), np.ravel(q)
    f = (a / (2 * pi) * 12) % 12
    j, r = f.astype(int) % 12, f % 1
    u, u2 = smoothstep(q, .02, .40), smoothstep(q, .40, .72)
    w = {'hips': 1 - u}
    for i in range(12):
        h_ = (j == i) * (1 - r) + ((j + 1) % 12 == i) * r
        if h_.max() > 0:
            w[f'sk{i}'] = u * (1 - u2) * h_; w[f'sk{i}b'] = u * u2 * h_
    return w


def patch(fa, fq, n=(9, 9), h=.030, col=(T0, T1), rim=None, mat='cloth', bulge=.0, rimr=.012):
    """A second layer of cloth on the tails: fa(r, s), fq(r, s) give angle and height for r, s in 0..1."""
    r, s = (np.concatenate([[0], np.linspace(.0, 1, k), [1]]) for k in n)
    R, S = np.meshgrid(r, s)
    H = np.full(R.shape, h) + bulge * 4 * R * (1 - R)
    H[0], H[-1], H[:, 0], H[:, -1] = 0, 0, 0, 0
    a, q = fa(R, S), fq(R, S)
    P, N = coat(a, q, H)
    k1, k2 = R.shape
    i = np.arange(k1 * k2).reshape(k1, k2)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    g = Geo(P.reshape(-1, 3), f, sharp=180)
    if (g.normals() * N.reshape(-1, 3)).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = ramp([(0, col[0]), (1, col[1])], S.ravel())
    g.w = ('map', coat_w(a, q), 0)
    m.add(g.use(mat))
    if rim:
        t = np.linspace(0, 1, 12)
        for rr, ss in ((t, 0 * t), (1 + 0 * t, t), (t[::-1], 1 + 0 * t), (0 * t, t[::-1])):
            line(fa(rr, ss), fq(rr, ss), h, rimr, rim)


def line(a, q, h=.0, r=.012, col=B1, mat='metal', tw=None):
    P, N = coat(a, q, h)
    if np.linalg.norm(np.diff(P, axis=0), axis=1).sum() < .05 * U:
        return
    g = rope(P, N, r * U, tw, col) if tw else cord(P, N, r * U, 1, False, None, col, 5 if r > .008 else 4, mat)
    if tw:
        kk = np.array([np.argmin(((P - v) ** 2).sum(1)) for v in g.v]); g.w = ('map', coat_w(np.asarray(a)[kk], np.asarray(q)[kk]), 0)
    else:
        g.w = ('map', coat_w(np.concatenate([np.repeat(a, 5 if r > .008 else 4), [a[0], a[-1]]]), np.concatenate([np.repeat(q, 5 if r > .008 else 4), [q[0], q[-1]]])), 0)
    m.add(g)


def stud(a, q, h=.0, r=.045):
    P, N = coat(np.array([a]), np.array([q]), h)
    knob(P[0], N[0], r)
    m.parts[-1].w = ('map', {b: np.full(len(m.parts[-1].v), v[0]) for b, v in coat_w(np.array([a]), np.array([q])).items()}, 0)


_knob = knob


def knob(p, n, r=.04, bone=None, w=None, col=B1):
    return _knob(p, n, r, bone or (None if w is not None else 'hips'), w, col)


E0 = GAP / 2 + .012
for q_ in (1, -1):
    # the front corner folded back and buttoned: it shows the lining
    patch(lambda r, s: q_ * (E0 + .74 * s ** 1.15 * r), lambda r, s: .27 + .665 * s - .04 * r * s ** 2, (8, 12), .030, (T0, T1), None)
    t = np.linspace(0, 1, 16)
    line(q_ * (E0 + .74 * t ** 1.15), .27 + .665 * t - .04 * t ** 2, .034, .015)
    line(q_ * (E0 + .74 * t ** 1.15 * .84), .33 + .555 * t - .04 * t ** 2, .036, .007, B2)
    stud(q_ * (E0 + .66), .90, .035, .055)
    # a broad pocket flap with three points and three buttons
    patch(lambda r, s: q_ * (1.12 + .66 * r), lambda r, s: .095 + s * (.100 + .028 * np.abs(sin(r * 3 * pi)) ** .7), (13, 5), .034, (CT1, C1), B1, rimr=.011)
    for i in range(3):
        stud(q_ * (1.12 + .66 * (i + .5) / 3), .178, .038, .038)
    t = np.linspace(.0, .985, 22)                                        # seams with their piping
    line(q_ * (2.06 + 0 * t), t, .004, .010, '#4a1c0e', 'cloth')
    line(q_ * (pi - .11 + 0 * t), .02 + t * .97, .006, .012)
    stud(q_ * (pi - .21), .035, .01, .060)
    for i in range(4):                                                   # braided loops beside the vent
        z = .20 + .15 * i
        t = np.linspace(0, 1, 9)
        line(q_ * (pi - .14 - (.40 - .03 * i) * t), z - .012 * sin(pi * t), .012, .015)
        stud(q_ * (pi - .16 - (.40 - .03 * i)), z, .012, .040)
t = np.linspace(E0, 2 * pi - E0, 110)
t = np.linspace(E0, 2 * pi - E0, 90)
line(t, 0 * t + .955, .006, .016)                                        # a broad and a fine lace above the hem
line(t, 0 * t + .925, .004, .007, B2)

# the front below the belt: a leather apron with the sign of the fleet
m.panel(0, 99.0, 1.75, .60, (L1, L2), inside=L0, trim=B1, off=.10, tip=.55, mat='skin')
PN = m._sk[-1][0] + '0'
o = np.array(m.bones[PN][0]) * .20 + np.array(m.bones[PN][1]) * .80 + FRONT * .040 * U


def anchor(o, x, y, n, k, bone=None, col=B2, w=None, rr=.030, W=None):
    """An anchor in relief, k heads tall, on the plane x, y with normal n; W(P) gives weights."""
    ln = lambda p: o + (np.outer([q[0] for q in p], x) + np.outer([q[1] for q in p], y)) * k * U
    a = np.linspace(pi * 1.04, pi * 1.96, 11)
    for p, r in (([(0, .36), (0, .1), (0, -.2), (0, -.44)], rr), ([(-.21, .20), (0, .20), (.21, .20)], rr), ([(.36 * cos(b), -.10 + .36 * sin(b)) for b in a], rr * 1.15)):
        P = spline(np.array(ln(p)), 3)
        m.add(cord(P, n, r * k * 2 * U, .7, False, None, col, 8), bone)
    m.add(ring(.085 * k * U, .030 * k * U, 20, 6, sharp=180).aim(ln([(0, .46)])[0], n, y).paint(col).use('metal'), bone)
    for q_ in (1, -1):
        e_ = ln([(q_ * .36, -.10)])[0]
        m.add(petal(e_ - y * .06 * k * U, unit(y + x * q_ * .25), n, .20 * k * U, .17 * k * U, 0, bud(8, .8, .8, .3), .05 * k * U, -.1, 10).paint(col).use('metal'), bone)


m.add(turn([(0, .020), (.165, .020), (.185, .012), (.19, -.01)], 32, 1).aim(o, FRONT, UP).paint(T1).use('metal'), PN)
m.add(cord(o + np.array([(.185 * cos(b), -.018, .185 * sin(b)) for b in np.linspace(0, 2 * pi, 32, endpoint=False)]) * U, FRONT, .018 * U, 1, True, None, B1), PN)
anchor(o + FRONT * .030 * U, A(1, 0, 0), UP, FRONT, .28, PN)

# ================================================================ sleeves, cuffs, legs, boots
def leg_a(c):
    """Angle round the shin, 0 in front."""
    k = np.clip(c.sh, 0, 1); kn, an = m.J['knee'] * 100, m.J['ankle'] * 100
    return np.arctan2(c.x * c.q - (kn[0] + (an[0] - kn[0]) * k), -(c.y - (kn[1] + (an[1] - kn[1]) * k)))


m.shell(lambda c: lo((c.up + .02) * 29, (1.06 - c.up) * 29, c.arm + 1.5), .040, lambda c: ramp([(0, CT1), (1, CT0)], c.up), None, mat='cloth', relax=10)
m.shell(lambda c: lo((c.fo + .06) * 24, (.70 - c.fo) * 24, c.arm + 1), .044, lambda c: ramp([(0, CT1), (1, CT0)], c.fo), None, mat='cloth', relax=10)
m.shell(lambda c: lo((c.fo - .42) * 24, (.96 - c.fo) * 24, c.arm), .070, lambda c: ramp([(0, T1), (1, T0)], (c.fo - .4) / .55), B1, mat='cloth', lift=lambda c: .075 * smoothstep(c.fo, .92, .44), double=False, relax=6, trim_r=.018)
m.shell(lambda c: lo((c.fo - .95) * 24, (1.16 - c.fo) * 24, c.arm), .030, L2, B1, mat='skin', trim_r=.010)
for q_, n_ in SIDES:
    e_, w_ = m.P['elbow'] * [q_, 1, 1], m.P['wrist'] * [q_, 1, 1]
    for j, t in enumerate((.58, .72, .86)):
        an = np.linspace(-.95, .95, 9) + pi * .5
        P = m.limb('fore' + n_, np.full(9, t) - .05 * cos((an - pi / 2) * 1.6), an, np.full(9, (.075 + .075 * smoothstep(t, .92, .44)) * U))
        N = ux(P - (e_ + (w_ - e_) * t))
        m.add(cord(P, N, .013 * U, 1, False, None, B1), 'fore' + n_)
        _knob(P[4] + N[4] * .008 * U, N[4], .038, 'fore' + n_)
m.shell(lambda c: lo((c.th + .02) * 40, (1.0 - c.th) * 40, c.leg + 3), .022, lambda c: ramp([(0, '#6b3a26'), (1, '#8a5237')], c.th), None, mat='cloth')
m.shoes(L1, '#120c0a', heel=.14, shaft=None, trim=B1)
m.shell(lambda c: lo((c.lg - .34) * 80, c.leg + 1, (1.03 - c.sh) * 37), .044, lambda c: ramp([(0, L2), (1, L1)], (c.lg - .36) / .5), B1, mat='skin', relax=8, lift=lambda c: .045 * smoothstep(c.lg, .47, .35), trim_r=.016)
m.shell(lambda c: lo((c.sh - .17) * 37, (.86 - c.sh) * 37, c.leg, 7.5 * (.80 - np.abs(leg_a(c)) * .55)), .058, lambda c: ramp([(0, C2), (1, C0)], c.sh), B1, mat='metal', relax=8, trim_r=.014)
for q_, n_ in SIDES:
    o = m.limb('shin' + n_, np.array([.03]), np.array([0.]), np.array([.050 * U]))[0]
    d = unit(FRONT + UP * .10)
    m.add(turn([(0, .10), (.10, .085), (.165, .040), (.190, -.02), (.175, -.05)], 34, 2).aim(o, d, UP).grad(C1, C3, 'z').use('metal'), 'shin' + n_)
    m.add(ring(.186 * U, .016 * U, 34, 6, sharp=180).aim(o - d * .015 * U, d, UP).paint(B1).use('metal'), 'shin' + n_)
    m.add(gear(.075 * U, 10, .016 * U).aim(o + d * .10 * U, d, UP).paint(B1).use('metal'), 'shin' + n_)

# ================================================================ epaulettes: a copper dome, a rope of brass round it, a dense fringe
for q_, n_ in SIDES:
    s_ = m.P['shoulder'] * [q_, 1, 1]
    m.bone('pad' + n_, s_, s_ + A(q_ * .3, 0, 0) * U, 'chest')
    e = unit(A(q_ * .50, 0, .86))
    o = s_ + A(q_ * .02, 0, -.06 + (.05 if q_ > 0 else 0)) * U
    R, F_ = .60, .62
    ph = np.linspace(0, 1.32, 12)
    g = turn([(R * sin(x), R * F_ * cos(x)) for x in ph] + [(R * .95, R * F_ * .16), (R * .80, R * F_ * .30), (R * .4, R * F_ * .7)], 46, 1)
    an = np.hypot(g.v[:, 0], g.v[:, 1]) / (R * U)
    g.col[:, :3] = ramp([(0, C3), (.45, C2), (.8, C1), (1, C0)], an)
    Pd = lambda g_: g_.scale(1.06, .90, 1).aim(o, e, FRONT)
    m.add(Pd(g).use('metal'), 'pad' + n_)
    a = np.linspace(0, 2 * pi, 88, endpoint=False)
    m.add(Pd(rope(np.stack([R * sin(1.32) * cos(a), R * sin(1.32) * sin(a), 0 * a + R * F_ * cos(1.32)], 1) * U, np.stack([cos(a), sin(a), 0 * a], 1), .060 * U, 15, B1, True)), 'pad' + n_)
    for ph_, r in ((.98, .012), (.90, .006)):
        a = np.linspace(0, 2 * pi, 40, endpoint=False)
        m.add(Pd(cord(np.stack([R * sin(ph_) * cos(a), R * sin(ph_) * sin(a), 0 * a + R * F_ * cos(ph_)], 1) * U, np.stack([cos(a), sin(a), 0 * a + .7], 1), r * U, 1, True, None, B1)), 'pad' + n_)
    top = o + e * R * F_ * U
    m.add(gear(.19 * U, 12, .028 * U).aim(top, e, FRONT).paint(B1).use('metal'), 'pad' + n_)
    m.jewel((top + e * .026 * U, e, None), .082, TEAL, B2, bone='pad' + n_)
    nf = 27
    ex = unit(np.cross(A(0, 1, 0), e)); ex = ex if ex[0] * q_ > 0 else -ex
    for x in np.linspace(-.66 * pi, .66 * pi, nf):
        p0 = o + e * R * F_ * cos(1.32) * U + (ex * cos(x) * 1.0 + A(0, 1, 0) * sin(x) * 1.0) * R * .965 * U * (1.0)
        out_ = unit((ex * cos(x) + A(0, 1, 0) * sin(x)) * [1, 1, 0])
        L_ = (.27 + .06 * cos(x)) * U
        m.add(tube(np.array([p0, p0 + out_ * .035 * U - UP * L_ * .45, p0 + out_ * .020 * U - UP * L_]), np.array([.028, .031, .033]) * U, 6, 1, sharp=180).grad(B0, B2, 'z').use('metal'), 'pad' + n_)

# ================================================================ on his back: harness, winch and yoke, from which the chains rise
m.shell(lambda c: lo(1.9 - np.abs(c.ax - .58 * np.abs(c.z - 119)), c.y * 2 - 4, c.trunk + 1, c.z - 101, 131 - c.z), .078, lambda c: ramp([(0, L1), (1, L2)], (c.z - 100) / 30), B1, mat='skin', trim_r=.009)
yb = m.torso(pi, 120)[1]
BK = A(-.10 * U, yb + .13 * U, m.torso(pi, 119)[2])
BD = A(0, 1, 0)
m.add(kp(turn([(0, .06), (.20, .06), (.235, .10), (.265, .11), (.29, .08), (.30, .0), (.27, -.08)], 40, 1).aim(BK, BD, UP).paint(C1).tint(B1, lambda v, n: smoothstep(np.hypot(v[:, 0] - BK[0], v[:, 2] - BK[2]), .225 * U, .235 * U)).use('metal')), 'chest')
m.add(gear(.345 * U, 18, .030 * U, .12).aim(BK, BD, UP).paint(B0).use('metal'), 'chest')
m.add(turn([(.205, .066), (0, .072)], 32, 1).aim(BK, BD, UP).paint('#0d2b31').use('gem'), 'chest')
DF = lambda x, y, h: BK + A(-x, h, y) * U
for i in range(9):                                                       # a dial with lit marks
    a = math.radians(-120 + 30 * i)
    m.add(ball((.011 * U, .008 * U, .026 * U), 8, 5).rot(0, math.degrees(-a), 0).move(*DF(.155 * sin(a), .155 * cos(a), .076)).paint('#ff9a5a' if i > 6 else TEAL).use('glow:' + ('#ff9a5a' if i > 6 else TEAL)), 'chest')
o, n = DF(0, 0, .085), BD
m.bone('needle', o, o + UP * .1 * U, 'chest')
m.add(petal(o - UP * .03 * U, UP, BD, .165 * U, .040 * U, 0, bud(8, .9, .8, .3), .014 * U, 0, 8).paint(B2).use('metal'), 'needle')
m.add(ball(.026 * U, 12, 8).move(*o).paint(B1).use('metal'), 'needle')
YZ = m.M(A(0, 0, 1.335))[2] + .02 * U                                      # the yoke: a curved arm from shoulder to shoulder
P = np.array([(-.60, yb / U + .30, YZ / U + .06), (-.34, yb / U + .30, YZ / U - .10), (0, yb / U + .24, YZ / U - .20), (.34, yb / U + .30, YZ / U - .10), (.60, yb / U + .30, YZ / U + .06)]) * U
m.add(rod(P, np.array([.040, .052, .066, .052, .040]) * U, 12, 6).paint(B1).use('metal'), 'chest')
m.add(rod(np.array([BK + A(0, .02, .26) * U, P[2]]), .060 * U, 12, 2).paint(C1).use('metal'), 'chest')
AN = {}
for q_, n_ in SIDES:
    AN[n_] = P[4 if q_ > 0 else 0] + UP * .06 * U
    m.add(ring(.055 * U, .020 * U, 20, 7, sharp=180).aim(AN[n_], A(1, 0, 0) * .5 + BD, UP).paint(B2).use('metal'), 'chest')
    m.add(turn([(0, -.05), (.06, -.04), (.075, 0), (.06, .04), (0, .05)], 18, 2).move(*P[4 if q_ > 0 else 0]).paint(C1).use('metal'), 'chest')

# ================================================================ the half cape: dark leather, petrol lining, from the left shoulder over half the back
CL, CB, CF = 4.10, 4, 4


def cape_pt(uu, qq, o=0.0):
    """Point of the cape: u -1 (at the spine) .. 1 (over the left arm), q 0..1 down, o metres outwards."""
    uu, qq = np.broadcast_arrays(np.asarray(uu, float), np.asarray(qq, float))
    k = qq ** .8
    x = ((.92 + .32 * uu) * (1 - k) + (.62 + 1.22 * uu) * k) * U
    z = YZ + .10 * U - .34 * U * smoothstep(uu, .1, 1.0) * (1 - qq) - .10 * U * smoothstep(-uu, .2, 1) * (1 - qq) - qq * CL * (1 - .07 * uu ** 2) * U
    side = smoothstep(uu, .35, 1.0)
    y = yb + (.10 + .26 * qq ** .5 + .92 * qq ** 1.35) * U - .40 * U * side * (1 - .55 * qq)
    ph = (uu * .5 + .5) * CF * 2 * pi
    am = .070 * U * (.12 + .88 * qq ** .6) * (1 - .85 * np.exp(-((uu - .06) / .62) ** 4 - ((qq - .50) / .22) ** 4))      # calm where the sign lies
    return np.stack([x + .03 * U * sin(ph) * qq, y + am * cos(ph) + o, z], -1)


cu, cq = np.linspace(-1, 1, 57), np.linspace(0, 1, 26)
th = .020 * U
rows = [np.vstack([cape_pt(cu, a, th), cape_pt(1.010, a)[None], cape_pt(cu, a, -th)[::-1], cape_pt(-1.010, a)[None]]) for a in cq]
g = _stitch(rows, True, 180)
k, n = len(rows[0]), len(cu)
uu = np.concatenate([np.tile(np.concatenate([cu, [1], cu[::-1], [-1]]), len(cq)), [0, 0]])
qq = np.concatenate([np.repeat(cq, k), [0, 1]])
out = np.concatenate([np.tile(np.concatenate([np.ones(n + 1, bool), np.zeros(k - n - 1, bool)]), len(cq)), [True, True]])
fold = cos((uu * .5 + .5) * CF * 2 * pi)
g.col[:, :3] = ramp([(0, L0), (.55, L1), (1, L2)], np.clip(.42 + .34 * fold + .25 * (1 - qq), 0, 1))
g.col[~out, :3] = ramp([(0, T0), (1, T1)], np.clip(.5 + .4 * fold[~out], 0, 1))
CH = {}
for nm, x in (('capeL', .75), ('capeM', 0), ('capeR', -.75)):
    CH[nm] = m.chain(nm, [cape_pt(x, v) for v in np.linspace(.04, 1, CB + 1)], 'chest')
    m.soft.append(dict(bones=CH[nm], w=.36, gain=.9, amp=2.2, phase=x, most=44))


def cape_w(uu, qq):
    f = np.clip((qq - .04) / .96, 0, 1) * CB
    Lw = {'capeL': np.clip(uu / .75, 0, 1), 'capeR': np.clip(-uu / .75, 0, 1)}
    Lw['capeM'] = 1 - Lw['capeL'] - Lw['capeR']
    w = {'chest': 1 - smoothstep(f, 0, .5)}
    for nm, C in CH.items():
        for i, b in enumerate(C):
            a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
            e = smoothstep(f, i + .5, i + 1.5) if i < CB - 1 else 0
            w[b] = a * (1 - e) * Lw[nm]
    t_ = sum(w.values())
    return {b: v / t_ for b, v in w.items()}


g.w = ('map', cape_w(uu, qq), 0)
m.add(g.use('cloth'))


def cape_cord(uu, qq, r, col=B1, lift=0.0, sides=6, flat=1.0):
    uu, qq = np.broadcast_arrays(np.asarray(uu, float), np.asarray(qq, float))
    P = cape_pt(uu, qq, lift)
    g = cord(P, BD, r * U, flat, False, None, col, sides)
    g.w = ('map', cape_w(np.concatenate([np.repeat(uu, sides), uu[:1], uu[-1:]]), np.concatenate([np.repeat(qq, sides), qq[:1], qq[-1:]])), 0)
    m.add(g)


cape_cord(cu, 1.0, .020); cape_cord(1.0, cq, .017); cape_cord(-1.0, cq, .017); cape_cord(cu, 0.0, .022)
cape_cord(cu * .97, .935, .015, B1, th); cape_cord(cu * .97, .905, .007, B2, th)
cape_cord(-.93, cq[1:-3], .007, B2, th)
EU, EQ, ES = .06, .50, .62                                               # the sign of the fleet: an anchor in a ring, laid on in brass
ec = lambda x, z: (EU + np.asarray(x, float) * ES / .96, EQ - np.asarray(z, float) * ES / CL)
a = np.linspace(0, 2 * pi, 49)
cape_cord(*ec(1.0 * cos(a), 1.0 * sin(a)), .034, B1, th * 1.6, 8, .8)
cape_cord(*ec(.86 * cos(a), .86 * sin(a)), .010, B2, th * 1.4)
z = np.linspace(.42, -.60, 11)
cape_cord(*ec(0 * z, z), .040, B2, th * 1.9, 8, .8)
cape_cord(*ec(np.linspace(-.27, .27, 7), np.full(7, .24)), .036, B2, th * 1.9, 8, .8)
b = np.linspace(pi * 1.02, pi * 1.98, 15)
cape_cord(*ec(.46 * cos(b), -.14 + .46 * sin(b)), .042 * np.interp(np.linspace(0, 1, 15), (0, .5, 1), (.55, 1, .55)), B2, th * 1.9, 8, .8)
b = np.linspace(0, 2 * pi, 17)
cape_cord(*ec(.11 * cos(b), .54 + .11 * sin(b)), .028, B2, th * 1.9, 8, .8)
for q_ in (1, -1):
    cape_cord(*ec(q_ * np.array([.30, .38, .46, .54, .58]), np.array([-.10, -.06, .05, -.06, -.14])), .030, B2, th * 1.9, 8, .8)
# a chain across the chest holds it: two round clasps
s1, s2 = m.spot(11.2, 128.0), m.spot(5.2, 130.6)
for s_ in (s1,):
    m.add(turn([(0, .06), (.075, .06), (.10, .035), (.125, .03), (.135, 0), (.12, -.05)], 26, 1).aim(s_[0] + s_[1] * .12 * U, unit(s_[1] + FRONT * .5), UP).paint(B1).use('metal'), 'chest')
    m.jewel((s_[0] + s_[1] * .175 * U, unit(s_[1] + FRONT * .5), None), .060, TEAL, B2, bone='chest')

# ================================================================ the airship, built level and then turned: its nose looks past his right shoulder
SH = A(1.65 * U, yb + 1.12 * U, m.H + 1.42 * U)                              # the middle of the ship
SY = math.radians(22)
SQ = np.array([[cos(SY), -sin(SY), 0], [sin(SY), cos(SY), 0], [0, 0, 1]])   # local x runs from the nose (-) to the tail (+)
m.bone('ship', SH, SH + UP * .5 * U, 'chest')
SL, SR = 2.42 * U, .57 * U                                                # half length and radius
SAX = SQ @ A(1, 0, 0)


def S_(g, bone='ship'):
    g.v = g.v @ SQ.T + SH
    return m.add(g, bone)


def hull(x, a, o=0.0):
    """Point of the envelope: x -1..1 along it, a round it (0 = up, pi/2 = +y)."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float))
    r = SR * np.clip(1 - np.abs(x + .10 * (1 - x * x)) ** 2.5, 0, 1) ** .60 * (1 - .10 * np.clip(x, 0, 1)) + o
    return np.stack([x * SL, r * sin(a), r * cos(a)], -1)


xx, aa = np.sin(np.linspace(-pi / 2, pi / 2, 29))[1:-1], np.linspace(0, 2 * pi, 48, endpoint=False)
g = rings([hull(-1, np.zeros(1))] + [hull(x, aa) for x in xx] + [hull(1, np.zeros(1))])
k = np.concatenate([[0], np.tile(aa, len(xx)), [0]])
swell = np.abs(cos(k * 6))                                                # twelve soft gores between the ribs
g.col[:, :3] = ramp([(0, C0), (.5, C1), (.8, C2), (1, C3)], np.clip(.42 + .34 * cos(k) + .16 * swell, 0, 1))
S_(g.use('metal')).keep = True
for i in range(12):                                                       # long ribs, hoops round it
    x = np.sin(np.linspace(-1.36, 1.36, 15))
    a = 2 * pi * (i + .5) / 12
    S_(cord(hull(x, a, .002), np.tile(A(0, sin(a), cos(a)), (15, 1)), .014 * U, 1, False, None, B1, 5))
a = np.linspace(0, 2 * pi, 36, endpoint=False)
for x, r in ((-.62, .026), (-.22, .020), (.22, .020), (.62, .026)):
    P = hull(np.full(36, x), a, .004)
    S_(cord(P, P - A(x * SL, 0, 0), r * U, 1, True, None, B1, 8))
for zz_ in (1, -1):                                                       # a petrol stripe on both flanks
    x = np.sin(np.linspace(-1.30, 1.30, 26))
    P = hull(x, zz_ * pi * .5, .006 * U)
    S_(sweep(P, A(0, zz_, 0), .062 * U * np.sqrt(np.clip(1 - x ** 6, .02, 1)), .016 * U, -.35, 10).paint(T1).use('metal'))
for q_ in (-1, 1):                                                        # nose and tail caps
    x = np.linspace(.84, 1, 5)
    b = np.linspace(0, 2 * pi, 32, endpoint=False)
    g = rings([hull(np.full(32, q_ * v), b, .020 * U) for v in x[:-1]] + [hull(q_, np.zeros(1)) + A(q_ * .05 * U, 0, 0)])
    if (g.normals() * g.v).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    S_(g.paint(B1).use('metal'))
    P = hull(np.full(32, q_ * .84), b, .022 * U)
    S_(cord(P, P * [0, 1, 1], .024 * U, 1, True, None, B2, 8))
S_(rod(np.array([(-SL - .02 * U, 0, 0), (-SL - .16 * U, 0, 0), (-SL - .30 * U, 0, 0)]), np.array([.06, .045, .022]) * U, 14, 4).paint(B2).use('metal'))
for a in (0, pi / 2, pi, -pi / 2):                                        # four broad fins at the tail, each one round leaf with two ribs
    r_ = A(0, sin(a), cos(a)); sd = np.cross(r_, A(1, 0, 0))
    big = 1.0 if a != pi else .72
    o = hull(np.array(.60), np.array(a)) - r_ * .05 * U
    d = unit(A(.74, 0, 0) + r_ * .67)
    g = petal(o, d, sd, 1.04 * U * big, .66 * U * big, 0, bud(13, .12, .62, .62), .046 * U, 0, 16, 0)
    S_(tone(g, [(0, C0), (.45, C1), (1, C2)], None, B1, .13).use('metal'))
    w_ = np.cross(d, sd)
    for e_ in (-.10, .10):
        P = np.array([o + d * k * U * big + w_ * e_ * (1 + k) * U * big for k in np.linspace(.18, .90, 7)])
        for s__ in (1, -1):
            S_(cord(P + sd * s__ * .026 * U, sd * s__, .010 * U, 1, False, None, B1, 5))
# the gondola: a little ship of dark leather and brass with lit windows
GO = A(-.12 * U, 0, -SR - .20 * U)
x = np.linspace(-1, 1, 19)
g = sweep(np.stack([x * .86, 0 * x, .10 * np.abs(x) ** 3 * (x < 0)], 1) * U + GO, UP, .185 * U * np.clip(1 - np.abs(x) ** 3.2, .004, 1) ** .55, .165 * U * np.clip(1 - np.abs(x) ** 4, .004, 1) ** .5, 0, 20, 0, True, .62)
zz_ = (g.v[:, 2] - GO[2]) / U
g.col[:, :3] = ramp([(0, L0), (.45, L1), (.5, C1), (1, C2)], np.clip((zz_ + .16) / .32, 0, 1))
S_(g.use('metal'))
for z, r in ((-.045, .016), (.125, .016)):
    b = np.linspace(0, 2 * pi, 44, endpoint=False)
    ca, sa = np.sign(cos(b)) * np.abs(cos(b)) ** .8, np.sign(sin(b)) * np.abs(sin(b)) ** .5
    P = np.stack([ca * .855, sa * .178 * (1 - np.abs(ca) ** 3.2) ** .55 * (1 if z > 0 else 1.05), 0 * b + z + .10 * np.abs(ca) ** 3 * (ca < 0)], 1) * U + GO
    S_(cord(P, P - GO, r * U, 1, True, None, B1, 7))
for sy in (1, -1):
    for i in range(5):
        o = GO + A(-.50 + .235 * i, sy * .176, .040) * U
        S_(ball((.066 * U, .022 * U, .058 * U), 14, 7).move(*o).paint('#ffe3a0').use('glow:#ffc860'))
        S_(ring(.066 * U, .015 * U, 20, 6, sharp=180).scale(1.05, .92, 1).aim(o + A(0, sy * .010 * U, 0), A(0, sy, 0), UP).paint(B1).use('metal'))
for x_ in (-.62, .10, .56):                                               # struts to the envelope
    for sy in (1, -1):
        S_(rod(np.array([GO + A(x_, sy * .12, .12) * U, hull(np.array((GO[0] / U + x_) * U / SL), np.array(pi - sy * .42))]), .018 * U, 8, 2).paint(B1).use('metal'))
S_(ball(.075 * U, 16, 10).move(*(GO + A(-.90, 0, .06) * U)).paint('#fff0c0').use('glow:#ffc860'))      # the bow lamp
S_(ring(.080 * U, .018 * U, 22, 7, sharp=180).aim(GO + A(-.88, 0, .06) * U, A(1, 0, 0), UP).paint(B1).use('metal'))
PROP = {}
for q_, nm in ((1, 'prop.L'), (-1, 'prop.R')):                            # two engines on outriggers, their propellers behind
    o = A(.52 * U, q_ * .92 * U, -.46 * U)
    S_(rod(np.array([hull(np.array(.20), np.array(q_ * 2.25)), o]), .036 * U, 10, 2).paint(B1).use('metal'))
    S_(turn([(0, -.34), (.06, -.32), (.115, -.22), (.13, -.02), (.12, .16), (.09, .24), (0, .25)], 24, 2).aim(o, A(1, 0, 0), UP).grad(C0, C2, 'z').use('metal'))
    for x_ in (-.20, .12):
        S_(ring(.128 * U, .016 * U, 26, 6, sharp=180).aim(o + A(x_ * U, 0, 0), A(1, 0, 0), UP).paint(B1).use('metal'))
    h_ = o + A(.29 * U, 0, 0)
    m.bone(nm, SH + SQ @ h_, SH + SQ @ (h_ + A(.14 * U, 0, 0)), 'ship')
    S_(turn([(.075, -.06), (.080, .02), (.05, .09), (0, .12)], 18, 2).aim(h_, A(1, 0, 0), UP).paint(B2).use('metal'), nm)
    for i in range(4):
        b = 2 * pi * i / 4
        d = A(0, sin(b), cos(b))
        S_(petal(h_ + d * .03 * U, d, unit(A(1, 0, 0) + np.cross(d, A(1, 0, 0)) * .55), .40 * U, .140 * U, 0, bud(11, .1, .4, .65), .022 * U, 0, 10).grad(B1, B2, tuple(d)).use('metal'), nm)
# lugs under the hull, and the chains: every chain hangs on one bone that points from yoke to lug
LUG = {}
for q_, n_ in SIDES:
    p = hull(np.array(q_ * .30), np.array(pi - .55), .035 * U)
    p = hull(np.array(q_ * .30), np.array(-(pi - .75)), .035 * U)              # on the side that looks at him
    S_(ring(.055 * U, .020 * U, 18, 7, sharp=180).aim(p, A(1, 0, 0), UP).paint(B2).use('metal'))
    LUG[n_] = SH + SQ @ p
    d, L_ = unit(LUG[n_] - AN[n_]), np.linalg.norm(LUG[n_] - AN[n_])
    b_ = m.bone('chain' + n_, AN[n_], AN[n_] + d * .2, 'chest')
    n = int(round(L_ / (.150 * U)))
    s0 = unit(np.cross(d, UP + A(.3, .2, 0))); s1_ = np.cross(d, s0)
    for i in range(n):
        g = ring(.054 * U, .0180 * U, 12, 5, sharp=180).scale(.75, 1.70, 1)
        g.v = g.v @ np.array([s0 if i % 2 else s1_, d, np.cross(s0 if i % 2 else s1_, d)]) + AN[n_] + d * L_ * (i + .5) / n
        m.add(g.paint(B2 if i % 2 else B1).use('metal'), b_)

# ================================================================ the telescope cannon, built along the grip
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
T = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
turned = lambda pr, res=2, seg=30: lathe([(r * U, z * U) for r, z in pr], seg, res, 180).aim(g_, ax, pn)
RND = lambda b: side * cos(b) + pn * sin(b)
OUT1, OUT2 = .62, .74                                                     # how far the two inner tubes slide
m.bone('tel1', T(0, 0, .85), T(0, 0, 1.6), 'hand.R'); m.bone('tel2', T(0, 0, 1.75), T(0, 0, 2.6), 'tel1')
m.bone('muzzle', T(0, 0, 3.80), T(0, 0, 4.1), 'tel2')
m.bone('coil', T(0, 0, 1.10), T(0, 0, 1.40), 'hand.R')
hr = lambda g, b='hand.R', c=None, mat='metal': m.add((g.paint(c) if c else g).use(mat), b)
hr(rod(np.array([T(0, 0, -.34), T(0, 0, .30)]), .050 * U), c=L1, mat='skin')
h = np.linspace(0, 1, 60)
hr(cord(g_ + np.outer(.056 * U * cos(h * 38), side) + np.outer(.056 * U * sin(h * 38), pn) + np.outer((-.30 + .56 * h) * U, ax), np.outer(cos(h * 38), side) + np.outer(sin(h * 38), pn), .009 * U, 1, False, None, B1))
hr(turned([(0, -.72), (.09, -.71), (.150, -.65), (.175, -.55), (.150, -.46), (.10, -.42), (.075, -.34)]), c=B1)       # the pommel, an eyepiece
hr(turned([(.115, -.715), (.06, -.728), (0, -.732)], 1), c='#bffff6', mat='glow:' + TEAL)
hr(ring(.172 * U, .020 * U, 30, 7, sharp=180).aim(T(0, 0, -.55), ax, pn), c=C1)
hr(turned([(.07, .26), (.20, .28), (.285, .34), (.315, .43), (.318, .62), (.305, .68), (.24, .72), (.16, .72)]).grad(C0, C2, side))      # rear drum
hr(turned([(.318, .42), (.332, .45), (.332, .58), (.318, .61)], 1), c=L1, mat='skin')
hr(turned([(.16, 1.56), (.24, 1.56), (.305, 1.60), (.318, 1.66), (.318, 1.86), (.30, 1.94), (.235, 1.98), (.17, 1.97)]).grad(C0, C2, side))      # front drum
hr(turned([(.318, 1.68), (.332, 1.71), (.332, 1.82), (.318, 1.85)], 1), c=L1, mat='skin')
for z, r in ((.40, .318), (.66, .312), (1.63, .314), (1.89, .314)):
    hr(turned([(r - .03, z - .035), (r + .010, z - .024), (r + .020, z), (r + .010, z + .024), (r - .03, z + .035)], 1), c=B1)
for i in range(4):                                                        # four brass stays round the open chamber
    b = pi / 4 + i * pi / 2
    P = np.array([g_ + ax * z * U + RND(b) * r * U for z, r in ((.64, .275), (.86, .300), (1.14, .306), (1.42, .300), (1.64, .275))])
    hr(rod(P, np.array([.030, .034, .036, .034, .030]) * U, 10, 4), c=B1)
hr(turned([(.150, .70), (.160, .74), (.160, 1.54), (.150, 1.58)], 1, 24), c='#0c2a30', mat='gem')
h = np.linspace(0, 1, 118)                                                # the coil that glows
tn = 6.5 * 2 * pi
CR = .212
P = g_ + np.outer(.0 * h, ax) + np.outer((.76 + .76 * h) * U, ax) + np.outer(CR * U * cos(h * tn), side) + np.outer(CR * U * sin(h * tn), pn)
hr(cord(P, P - (g_ + np.outer((P - g_) @ ax, ax)), .034 * U, 1, False, None, '#a8fff4', 9).use('glow:' + TEAL), 'coil', None, 'glow:' + TEAL)
for z in (.745, 1.535):
    hr(ring(.215 * U, .026 * U, 30, 7, sharp=180).aim(T(0, 0, z), ax, pn), c=B0)
hr(turned([(.13, 1.62), (.145, 1.70), (.180, 1.96), (.180, 2.68), (.195, 2.72), (.205, 2.78), (.19, 2.84), (.14, 2.85)]).grad(C1, C3, side), 'tel1')
for z in (2.12, 2.44, 2.78):
    hr(turned([(.16, z - .04), (.192, z - .03), (.206, z), (.192, z + .03), (.16, z + .04)], 1), 'tel1', B1)
hr(turned([(.09, 2.70), (.135, 2.76), (.135, 3.34), (.160, 3.46), (.225, 3.60), (.290, 3.71), (.312, 3.79), (.29, 3.83), (.235, 3.78), (.19, 3.64), (.0, 3.54)], 3).grad(B0, B2, side), 'tel2')
for z, r in ((3.38, .150), (3.02, .138)):
    hr(turned([(r - .02, z - .035), (r + .016, z - .02), (r + .022, z), (r + .016, z + .02), (r - .02, z + .035)], 1), 'tel2', C1)
hr(turned([(.300, 3.70), (.332, 3.75), (.336, 3.81), (.305, 3.85), (.262, 3.80), (.225, 3.60)], 2), 'tel2', C2)
hr(turned([(.236, 3.74), (.12, 3.775), (0, 3.79)], 2), 'tel2', '#8ffff0', 'glow:' + TEAL)
for i in range(6):                                                        # six leaves laid on the bell
    b = 2 * pi * i / 6
    P = np.array([g_ + ax * z * U + RND(b) * r * U for z, r in ((3.44, .160), (3.56, .212), (3.66, .264), (3.74, .305))])
    P = spline(P, 4); k = np.linspace(0, 1, len(P))
    hr(tone(sweep(P, RND(b), .070 * U * np.interp(k, (0, .5, 1), (.45, 1, .75)), .016 * U, -.2, 10), [(0, C1), (1, C3)], None, B2, .2), 'tel2')
hr(gear(.150 * U, 12, .032 * U).aim(T(.335, 0, 1.76), side, ax), c=B1); hr(gear(.095 * U, 9, .032 * U).aim(T(.330, .10, 1.98), side, ax), c=B2)
m.jewel((T(.370, 0, 1.76), side, None), .045, TEAL, B2, bone='hand.R')
P = [T(-.13, .0, -.52), T(-.30, .0, -.34), T(-.34, .0, -.02), T(-.31, .0, .30), T(-.29, 0, .40)]          # a guard over the hand
hr(rod(np.array(P), np.array([.030, .042, .048, .042, .032]) * U, 12, 6), c=B1)


# ================================================================ posture
S1, S2 = tuple(-ax * OUT1 * U), tuple(-ax * OUT2 * U)


def pads(D):
    """The shoulder guards follow the arms half-way, without their twist."""
    C = D('chest').to_quaternion()
    out = {}
    for n in ('.L', '.R'):
        d0 = Vector(m.bones['upper' + n][1]) - Vector(m.bones['upper' + n][0])
        d1 = C.inverted() @ (D('upper' + n).to_quaternion() @ d0)
        out['pad' + n] = C @ Quaternion().slerp(d0.rotation_difference(d1), .42)
    return out


def arms(p, at, along, palm=(.9, -.3, 0), pole=(-.8, .5, -.6), left=None, lpole=(1, .5, -.3), out=0.0, W=None):
    m.hold(p, -1, at, along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole, W)
    for b, w in pads(lambda b: m._D(p, b)).items():
        m._turn(p, b, w)
    p['tel1'] = dict(loc=tuple(np.array(S1) * (1 - out))); p['tel2'] = dict(loc=tuple(np.array(S2) * (1 - out)))
    return p


HIP = m.torso(np.array([1.42]), 99, np.array([.20 * U]))[0]               # where his left fist rests on the belt
READY = arms(m.stand(-1, 4, 1.15, 14, arms=.75), A(-.74, -.46, 1.34), (-.34, -.62, -.62), left=HIP + A(.02, -.02, .10) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)), out=.30)
READY['chest'] = (-5, -5, -5); READY['head'] = (5, 3, 12)
m.stance(READY)
AWAY = np.array(m._D(READY, 'chest') @ Vector(SH)) - SH                  # where the pose carries the point the ship hangs over


# ================================================================ effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


FAR = A(0, 9, .5)                                                         # effects are modelled out of the way
END = A(0, -6.30, 1.45)                                                   # where the shots land
SKY, STEAM = '#dff6ff', ('#cbd6dc', '#ffffff')
FX0 = {}


def fxnew(n, parts):
    fxb(n, FAR)
    for g in parts:
        m.add(g.move(*FAR), n)


def copper_star(R):
    """A compass rose of copper: four long blades, four short ones, a lit heart; it looks along -Y."""
    o = [(R * k * sin(pi * i / 8), R * k * cos(pi * i / 8)) for i in range(16) for k in ((1.25, .34, .70, .34)[i % 4],)]
    f, b = plate(o, .10 * R, .26 * R, 2, 1, 180), plate(o, .10 * R, .26 * R, 2, 1, 180).rot(0, 0, 180)
    out = [g.paint(C2).tint(B2, lambda v, n: smoothstep(np.hypot(v[:, 0], v[:, 2]), .75 * R, .45 * R)).use('metal') for g in (f, b)]
    return out + [ball(.30 * R, 12, 7).paint('#fff3b0').use('glow:#ffd070')]


def tail_(L, R, cols, al=(.95, .85, 0)):
    """A comet's tail along +Y from the origin."""
    q = np.linspace(0, 1, 9)
    g = tube(np.stack([0 * q, q * L, 0 * q], 1), R * (1 - q ** 1.3) + .002, 14, 1, cap='none', sharp=180)
    k = np.repeat(q, 14)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], k); g.col[:, 3] = np.interp(k, (0, .5, 1), al)
    return g.use('fx')


def cloud(R, seed, n=5):
    """A round billow of steam."""
    rnd = np.random.default_rng(seed)
    out = [ball(R * .80, 14, 9)]
    for i, d in enumerate(fib(n, seed)):
        out.append(ball(R * rnd.uniform(.46, .60), 12, 7).move(*(d * R * .52 * [1, .8, .9])))
    g = many(out)
    g.col[:, :3] = ramp([(0, STEAM[0]), (1, STEAM[1])], smoothstep(g.v[:, 2], -.7 * R, .4 * R)); g.col[:, 3] = .62
    return g.use('fx')


def rays(n, L, W, cols, up=.0):
    """n round-tipped blades of light round the Z axis."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), sin(a), up)
        k = 1 if i % 2 == 0 else .68
        g = petal(d * .10 * L, d, UP, L * k, W, -14, bud(7, .75, .30, .42), .05 * W, 0, 6)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), (1, .95, .55))
        out.append(g.use('fx'))
    return out


for i, R in enumerate((.26, .26, .40)):
    fxnew(f'fx_shot{i}', copper_star(R))
    fxnew(f'fx_trail{i}', [tail_(1.0, R * .62, ('#fff6c8', '#ffb04a', '#ff7a2a')), tail_(.7, R * .30, ('#ffffff', '#fff2b8', '#ffd070'), (1, 1, 0))])
fxnew('fx_flash', rays(8, 1.0, .26, ('#ffffff', '#ffe9a0', '#ffab4a')) + [disc_ring(.72, .10, 40, '#ffffff', '#ffd070', 1, .2), ball(.20, 14, 9).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_boom', rays(16, 1.80, .36, ('#fff6c8', '#ffb347', '#f0672a'), .28))
fxnew('fx_boom2', rays(10, 1.05, .36, ('#ffffff', '#fff2b8', '#ffd070'), .75) + [ball(.34, 18, 12).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_ring', [disc_ring(1.0, .13, 64, '#ffffff', '#ffc46a', 1, .25), disc_ring(1.16, .045, 64, '#ffc46a', '#ffc46a', .95, .6)])
for i in range(6):
    fxnew(f'fx_spark{i}', copper_star(.13))
for i in range(4):
    fxnew(f'fx_puff{i}', [cloud(.34, 20 + i)])
# the shield: a great lens of light in a toothed rim, with the rose of the compass in it. It looks along +Z
SHR = 1.45
ang_ = np.linspace(0, 2 * pi, 96, endpoint=False)
tooth = SHR * (1.03 + .035 * np.clip(2.2 * cos(ang_ * 24), -1, 1))
v = np.vstack([np.stack([r_ * cos(ang_), r_ * sin(ang_), 0 * ang_ + h_], 1) for r_, h_ in ((tooth, -.02), (SHR * .95 + 0 * ang_, .02), (SHR * .90 + 0 * ang_, .03))])
fx_ = [(k * 96 + i, k * 96 + (i + 1) % 96, (k + 1) * 96 + (i + 1) % 96, (k + 1) * 96 + i) for k in range(2) for i in range(96)]
rim_ = Geo(v, fx_, np.concatenate([np.vstack([np.tile(rgb(c), (96, 1)) for c in ('#ffc46a', '#ffe9b0', '#ffffff')]), np.repeat([.95, .95, .5], 96)[:, None]], 1), mat='fx', sharp=180)
fxnew('fx_shield', [rim_, disc_ring(SHR * .86, SHR * .62, 64, TEAL, '#2fb7b4', .62, .10, .05), disc_ring(SHR * .62, .035, 56, '#ffffff', TEAL, .9, .6, .07), disc_ring(SHR * .30, .030, 40, '#ffffff', TEAL, .9, .6, .08)])
rose_ = []
for i in range(8):
    a = 2 * pi * i / 8; d = A(cos(a), sin(a), 0); L = SHR * (.80 if i % 2 == 0 else .54)
    g = petal(d * .10 * SHR + UP * .10, d, UP, L, .20 * SHR, 0, bud(8, .95, .55, .22), .02, 0, 8)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.5, '#ffe6a8'), (1, '#ffb45a')], g.t); g.col[:, 3] = np.interp(g.t, (0, .7, 1), (.95, .85, .6))
    rose_.append(g.use('fx'))
fxnew('fx_rose', rose_)
fxnew('fx_hit', rays(10, .95, .26, ('#ffffff', '#bffff8', TEAL)) + [ball(.20, 14, 9).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_wave', [disc_ring(1.0, .10, 56, '#ffffff', TEAL, 1, .2), disc_ring(1.22, .04, 56, TEAL, TEAL, .9, .5)])


# ================================================================ moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def touch(L, turns, ship=None, press=None, reel=None, heat=None):
    """What moves by itself in every clip: propellers, needle, shoulder guards, the coil, the ship and the chains that hold it.
    ship(f) -> (0..1 how free it flies, where to, size, roll, yaw); reel(f): 1 chains out, 0 wound up; heat(f): size of the glowing coil."""
    def live(a, f):
        for b, w in pads(a.d).items():
            a.turn(b, w)
        for q, b in ((1, 'prop.L'), (-1, 'prop.R')):
            a._set(b, Quaternion(Vector(SAX), q * 2 * pi * turns * f / L))
        a._set('needle', Quaternion(Vector((0, -1, 0)), math.radians(press(f) if press else 40 + 6 * sin(2 * pi * f / L * 3))))
        a._set('coil', Quaternion(Vector(ax), 2 * pi * f / L), None, heat(f) if heat else 1 + .03 * sin(2 * pi * f / L * 3))
        c = a.d('chest').to_quaternion()                                    # the cape hangs, however he leans
        fw = c @ Vector((0, 1, 0)); yaw_ = Quaternion(Vector((0, 0, 1)), math.atan2(-fw.x, fw.y))
        for b in ('capeL1', 'capeM1', 'capeR1'):
            a.turn(b, c.slerp(yaw_, .85))
        w = 2 * pi * f / L
        up_, loc, sc, tilt, yaw = ship(f) if ship else (0, None, 1, 0, 0)
        rest = a.at('chest', SH) * .35 + Vector(SH + AWAY) * .65              # the ship answers his moves softly
        rest += Vector((.030 * sin(w), .020 * cos(w), .045 * sin(w * 2)))
        level = Quaternion(Vector((0, 0, 1)), math.radians(yaw)) @ Quaternion(Vector(SAX), math.radians(2.0 * sin(w))) @ Quaternion(Vector(np.cross(SAX, UP)), math.radians(1.6 * cos(w) + tilt))
        a.put('ship', rest.lerp(Vector(loc), up_) if loc is not None else rest, level, sc)
        out = reel(f) if reel else 1
        for n_ in ('.L', '.R'):                                            # taut chains, from the yoke to the lugs
            d0 = Vector(LUG[n_] - AN[n_])
            d1 = a.at('ship', LUG[n_]) - a.at('chest', AN[n_])
            k = max(d1.length / d0.length * out, .02)
            if out < 1:
                d1 = d1.lerp(a.d('chest').to_quaternion() @ d0, 1 - out)
            a.put('chain' + n_, a.at('chest', AN[n_]), d0.rotation_difference(d1), (1, k, 1))
    return live


BREATH = arms(m.stand(-1, 7, 1.15, 4, arms=.75), A(-.75, -.45, 1.375), (-.37, -.62, -.60), left=HIP + A(.03, -.02, .115) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)), out=.30)
BREATH['chest'] = (-7, -5, -3); BREATH['head'] = (6, 2, 4)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 70, shut=.2), touch(90, 6), loop=True, step=3)

ATT, HIT = 76, 40
FIRE = (26, 30, 35)


def aim_(deep, y, back, lift, out, lead=1):
    p = m.fight(lead, deep, 1.0, 32, -2, (0, y))
    g = A(-.26, -.58 + y * U + back, 2.13 - .75 * deep * U + .12 + lift)
    al = unit(A(.02, -1, .02 + lift * .55))
    arms(p, g, al, (1, 0, -.25), (-.8, .5, -.9), left=g + al * .92 * U - UP * .24 * U + A(.06, 0, 0), lpole=(.7, .1, -1), out=out)
    p['head'] = (p['head'][0] + 3, 0, p['head'][2])
    return p


RAISE = arms(m.fight(1, .10, .9, 20, -10, (0, .10)), A(-.42, -.40, 2.42), (-.10, -.55, .85), (1, -.2, 0), (-.9, .4, -.5), left=A(.52, -.42, 1.95), lpole=(.9, .5, -.5), out=0)
A0, A1 = aim_(.32, -.25, 0, 0, 0), aim_(.34, -.30, 0, 0, 1.0)
K1, K2 = aim_(.30, -.18, .16, .05, .86), aim_(.36, .02, .30, .12, .70)
END_ = arms(m.stand(-1, 6, 1.15, 10, arms=.75), A(-.62, -.40, 2.05), (-.25, -.40, .88), (1, -.2, 0), (-.9, .4, -.5), left=HIP + A(.02, -.02, .10) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)), out=.55)
K = m.blink({}, 60)
MZ = np.array(m._D(A1, 'muzzle') @ Vector(m.bones['muzzle'][0]))
for j, f0 in enumerate(FIRE):
    e = END + A((-.45, .45, 0)[j], (.1, -.1, 0)[j], (.15, .25, 0)[j])
    n = 5
    at_ = lambda p: tuple(np.asarray(p, float) - FAR)
    show(K, f'fx_shot{j}', *[(f0 + k, .7 + .09 * k, at_(MZ + (e - MZ) * k / n), (0, 88 * k, 0)) for k in range(n + 1)])
    d = np.linalg.norm(e - MZ)
    dq = Vector((0, 1, 0)).rotation_difference(Vector(unit(MZ - e)))
    for f, k in ((f0 - 1, -1), (f0, 0), (f0 + 1, .2), (f0 + 2, .4), (f0 + 3, .6), (f0 + 4, .8), (f0 + 5, 1), (f0 + 7, 1), (f0 + 8, 1)):
        L_ = 0 if k <= 0 else min(d * k * .85, 2.3) * (1 if f <= f0 + 5 else .45 if f == f0 + 7 else 0)
        w_ = 1 if f <= f0 + 5 else .4
        K.setdefault(f, {})[f'fx_trail{j}'] = dict(scale=(w_, L_, w_) if L_ > 0 else HIDDEN, loc=at_(MZ + (e - MZ) * max(k, 0)), rot=deg(dq))
# the flash and the steam of every shot; the last one is the greatest
fl = {}
for j, f0 in enumerate(FIRE):
    k = (.62, .62, 1.0)[j]
    for f, v in ((f0 - 1, HIDDEN), (f0, .8 * k), (f0 + 1, 1.15 * k), (f0 + 3, .25 * k), (f0 + 4, HIDDEN)):
        fl.setdefault(f, {})['fx_flash'] = dict(scale=v, loc=tuple(MZ + (A(0, .10, 0) if f <= f0 else A(0, .34, .07)) - FAR), rot=(62, 0, 25 * j))
for f, v in fl.items():
    K.setdefault(f, {}).update(v)
for j, f0 in enumerate((*FIRE, FIRE[2] + 1)):
    q = (-1, 1, -1, 1)[j]
    p0, p1 = MZ + A(0, .12, 0), MZ + A(q * (.55 + .1 * j), .25 + .1 * j, .36)
    show(K, f'fx_puff{j}', (f0, .15, tuple(p0 - FAR), (0, 0, 0)), (f0 + 5, .95 if j < 2 else 1.3, tuple(p0 * .5 + p1 * .5 - FAR), (0, 30 * q, 0)), (f0 + 13, .75, tuple(p1 - FAR), (0, 60 * q, 0)), (f0 + 19, 0, tuple(p1 + A(q * .1, 0, .25) - FAR), (0, 80 * q, 0)))
ed = tuple(END - FAR)
show(K, 'fx_boom', (HIT - 1, .2, ed, (0, 0, 0)), (HIT + 1, 1.0, ed, (0, 0, 10)), (HIT + 4, 1.22, ed, (0, 0, 22)), (HIT + 9, .85, ed, (0, 0, 34)), (HIT + 13, 0, ed, (0, 0, 44)))
show(K, 'fx_boom2', (HIT - 1, .5, ed, (0, 0, 0)), (HIT + 1, 1.35, ed, (0, 0, -14)), (HIT + 6, .9, ed, (0, 0, -30)), (HIT + 10, 0, ed, (0, 0, -40)))
gr = tuple(A(END[0], END[1], .04) - FAR)
show(K, 'fx_ring', (HIT, .3, gr), (HIT + 4, 1.4, gr), (HIT + 8, 1.75, gr), (HIT + 11, 0, gr))
for i in range(6):
    a = 2 * pi * i / 6 + .4
    d = A(cos(a), sin(a), .55)
    show(K, f'fx_spark{i}', (HIT, .4, ed, (0, 0, 0)), (HIT + 5, 1.2, tuple(END + d * .95 - FAR), (0, 200, 60 * i)), (HIT + 12, 1.0, tuple(END + d * 1.45 + A(0, 0, -.10) - FAR), (0, 420, 60 * i)), (HIT + 19, 0, tuple(END + d * 1.7 + A(0, 0, -.85) - FAR), (0, 620, 60 * i)))
press = lambda f: curve(f, {0: 40, 12: 60, 25: 118, 27: 90, 30: 112, 32: 80, 35: 120, 39: 20, 50: 10, ATT: 40})
kick = lambda f: (0, None, 1, curve(f, {0: 0, 12: 5, 26: 4, 35: 3, 38: -7, 45: 4, 54: 0, ATT: 0}), curve(f, {0: 0, 20: -8, 36: -8, 52: 0, ATT: 0}))
heat = lambda f: curve(f, {0: 1, 8: 1, 22: 1.16, 25: 1.20, 27: 1.02, 30: 1.18, 32: 1.02, 35: 1.24, 39: .96, 52: 1, ATT: 1})
m.play('attack', ATT, {9: RAISE, 16: A0, 21: A1, 25: A1, 27: K1, 29: A1, 31: K1, 34: A1, 37: K2, 44: K2, 54: END_, 60: END_}, K, touch(ATT, 9, kick, press, None, heat), step=1, hit=HIT)

DEF, GA, GB = 72, 16, 50
GP = A(.0, -1.30, 2.02)
CMD = arms(m.fight(-1, .22, 1.0, 24, 2, (0, .15)), A(-.62, -.30, 1.25), (-.35, -.55, -.65), (.9, -.3, 0), left=A(.36, -.95, 2.42), lpole=(1, .2, -.4), out=.25)
BRACE = arms(m.fight(-1, .42, 1.1, 26, 8, (0, .32)), A(-.64, -.16, 1.12), (-.35, -.55, -.65), (.9, -.3, 0), left=A(.34, -.78, 2.14), lpole=(1, .2, -.4), out=.25)
HOLD_ = arms(m.fight(-1, .26, 1.0, 24, 3, (0, .20)), A(-.62, -.26, 1.22), (-.35, -.55, -.65), (.9, -.3, 0), left=A(.36, -.90, 2.36), lpole=(1, .2, -.4), out=.25)
K = m.blink({}, 29, 60, shut=.35)
SP_ = tuple(A(0, -1.95, 1.62) - FAR)
SB_ = tuple(A(0, -1.78, 1.62) - FAR)
show(K, 'fx_shield', (GA - 5, .15, SP_, (90, 0, 0)), (GA, 1.06, SP_, (90, 24, 0)), (GA + 3, 1.0, SP_, (90, 32, 0)), (28, 1.0, SP_, (90, 60, 0)), (30, 1.10, SB_, (90, 66, 0)), (36, 1.0, SP_, (90, 78, 0)), (GB, 1.0, SP_, (90, 108, 0)), (GB + 3, 1.08, SP_, (90, 116, 0)), (GB + 8, 0, SP_, (90, 130, 0)))
show(K, 'fx_rose', (GA - 3, .1, SP_, (90, 0, 0)), (GA + 2, 1.05, SP_, (90, -40, 0)), (28, 1.0, SP_, (90, -75, 0)), (30, 1.10, SB_, (90, -80, 0)), (36, 1.0, SP_, (90, -90, 0)), (GB, 1.0, SP_, (90, -120, 0)), (GB + 7, 0, SP_, (90, -160, 0)))
hp_ = tuple(A(0, -2.10, 1.70) - FAR)
show(K, 'fx_hit', (27, .4, hp_, (70, 0, 0)), (29, 1.15, hp_, (70, 0, 14)), (33, 0, hp_, (70, 0, 24)))
show(K, 'fx_wave', (28, .35, hp_, (80, 0, 0)), (32, 1.15, hp_, (80, 0, 0)), (35, 1.5, hp_, (80, 0, 0)), (37, 0, hp_, (80, 0, 0)))


def sail(f):
    """Over his hat and down in front, broadside to the rival; a blow pushes it back a little."""
    w = curve(f, {0: 0, 4: 0, GA: 1, GB + 1: 1, GB + 14: 0, DEF: 0})
    kn_ = curve(f, {0: 0, 27: 0, 30: 1, 38: -.15, 44: 0, DEF: 0})
    top_ = A(0, -.30, 4.75)
    a_ = SH * (1 - w) ** 2 + 2 * w * (1 - w) * top_ + GP * w ** 2
    return (float(smoothstep(w, 0, .12)), tuple(a_ + A(0, .30 * kn_, .06 * kn_)), 1 + .16 * w, 5 * kn_, -math.degrees(SY) * w)


m.play('defend', DEF, {9: CMD, GA: HOLD_, 26: HOLD_, 30: BRACE, 38: HOLD_, GB: HOLD_, GB + 8: CMD}, K, touch(DEF, 9, sail, lambda f: curve(f, {0: 40, GA: 100, 28: 95, 30: 122, 40: 100, GB: 70, DEF: 40}), lambda f: curve(f, {0: 1, 4: 1, 8: 0, GB + 9: 0, GB + 15: 1, DEF: 1})), step=2, guard=(GA, GB))


# ================================================================ summon: head bowed, the ship docked low behind him; the boiler fires, the ship lifts to its place, the telescope salutes the sky
SUMN, LIFT, SAL = 62, 14, 40
fist_ = dict(left=HIP + A(.02, -.02, .10) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)))
BOW = arms(m.stand(-1, 26, 1.15, 30, arms=.75), A(-.46, -.62, 1.16), (-.10, -.45, -.85), out=.0, **fist_)
BOW['head'] = (24, 0, 0)
WAKE = arms(m.stand(-1, 14, 1.15, 14, arms=.75), A(-.50, -.60, 1.26), (-.14, -.50, -.80), out=.0, **fist_)
WAKE['head'] = (-2, 0, 4)
SWING = arms(m.stand(-1, 2, 1.15, 10, arms=.75), A(-.70, -.62, 1.72), (-.45, -.85, .20), (1, -.2, 0), (-.9, .4, -.5), out=.10, **fist_)
SALUTE = arms(m.stand(-1, -6, 1.15, 10, arms=.75), A(-.58, -.44, 2.36), (-.16, -.40, .90), (1, -.2, 0), (-.9, .4, -.5), out=1.0, **fist_)
SALUTE['head'] = (-10, 0, 6)
SAL2 = arms(m.stand(-1, -4, 1.15, 10, arms=.75), A(-.58, -.42, 2.29), (-.15, -.38, .91), (1, -.2, 0), (-.9, .4, -.5), out=.86, **fist_)
SAL2['head'] = (-8, 0, 6)
K = m.blink({}, 16, shut=.4)
tipm = np.array(m._D(SALUTE, 'muzzle') @ Vector(m.bones['muzzle'][0]))
show(K, 'fx_flash', (SAL - 1, .3, tuple(tipm - FAR), (18, 0, 0)), (SAL + 1, 1.25, tuple(tipm - FAR), (18, 0, 16)), (SAL + 4, .7, tuple(tipm - FAR), (18, 0, 30)), (SAL + 7, 0, tuple(tipm - FAR), (18, 0, 40)))
for i in range(6):                                                        # copper stars spring from the muzzle and fall
    a = 2 * pi * i / 6
    d = A(cos(a), sin(a), .5)
    show(K, f'fx_spark{i}', (SAL, .3, tuple(tipm - FAR), (0, 0, 0)), (SAL + 5, 1.3, tuple(tipm + d * .75 - FAR), (0, 180, 60 * i)), (SAL + 11, 1.1, tuple(tipm + d * 1.15 + A(0, 0, -.25) - FAR), (0, 360, 60 * i)), (SAL + 17, 0, tuple(tipm + d * 1.35 + A(0, 0, -1.0) - FAR), (0, 540, 60 * i)))
for i in range(4):                                                        # the chimneys
    q = 1 if i % 2 else -1
    t0 = LIFT - 2 + 5 * (i // 2)
    p0 = A(q * .14, .35, 2.74)
    show(K, f'fx_puff{i}', (t0, .15, tuple(p0 - FAR), (0, 0, 0)), (t0 + 7, .80, tuple(p0 + A(q * .28, .12, .30) - FAR), (0, 40 * q, 0)), (t0 + 15, .70, tuple(p0 + A(q * .62, .25, .62) - FAR), (0, 70 * q, 0)), (t0 + 21, 0, tuple(p0 + A(q * .85, .35, .95) - FAR), (0, 90 * q, 0)))
gr = tuple(A(0, .1, .04) - FAR)
show(K, 'fx_ring', (LIFT, .4, gr), (LIFT + 5, 1.5, gr), (LIFT + 9, 1.9, gr), (LIFT + 12, 0, gr))
DOCK = SH + A(0, .55, -1.75)


def rise(f):
    w = curve(f, {0: 0, LIFT: 0, 32: 1.05, 38: .99, 44: 1, SUMN: 1})
    return (1 - float(smoothstep(f, 34, 50)), tuple(DOCK + (SH - DOCK) * w + A(0, .30 * sin(pi * min(max(w, 0), 1)), 0)), 1, curve(f, {0: 0, LIFT: 0, 22: -7, 34: 2, 42: 0, SUMN: 0}), 0)


m.play('summon', SUMN, {0: BOW, LIFT - 3: BOW, 22: WAKE, 31: SWING, SAL - 1: SALUTE, SAL + 3: SAL2, SAL + 8: SAL2, SUMN: READY}, K, touch(SUMN, 10, rise, lambda f: curve(f, {0: -40, LIFT: -40, 26: 100, 32: 80, SAL: 120, 52: 40, SUMN: 40}), None, lambda f: curve(f, {0: .7, LIFT: .7, 30: 1, SAL - 2: 1.18, SAL + 3: .96, SUMN: 1})), step=2)


def cull(near=.13, rays=20):
    """Leave out faces that lie close under other parts, whatever the pose: the dome under the hat, the suit under the plates. Cloth that swings,
    the ship and the weapon never count as cover."""
    from mathutils.bvhtree import BVHTree
    loose = ('sk', 'pn', 'cape', 'ship', 'prop', 'chain', 'coil', 'tel', 'hand', 'pad', 'plume', 'needle', 'fx')
    names = lambda g: list(g.w[1])
    still = lambda g: not g.fx and not any(b.startswith(loose) for b in names(g))
    V, F_, n = [], [], 0
    for g in m.parts:
        if still(g):
            V.append(g.v); F_ += [tuple(i + n for i in f) for f in g.f]; n += len(g.v)
    tree = BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], F_)
    D = fib(rays * 2)
    for g in m.parts:
        if not still(g) or g.mat.startswith('glow'):
            continue
        open_ = np.zeros(len(g.v), bool)
        N = g.normals()
        for i, (v, nn) in enumerate(zip(g.v, N)):
            o = Vector(v + nn * .004)
            for d in D[D @ nn > .12]:
                if tree.ray_cast(o, Vector(d), near)[0] is None:
                    open_[i] = True
                    break
        keep = [f for f in g.f if open_[list(f)].any()]
        if len(keep) == len(g.f) or not keep:
            continue
        use = np.unique(np.concatenate([list(f) for f in keep]))
        re_ = -np.ones(len(g.v), int); re_[use] = np.arange(len(use))
        g.p0 = g._p0()[use]
        g.f = [tuple(int(re_[i]) for i in f) for f in keep]
        g.v, g.col = g.v[use], g.col[use]
        if g.w[0] == 'map':
            g.w = ('map', {b: np.asarray(w)[use] for b, w in g.w[1].items()}, 0)


def thin(g, ratio):
    """Fewer triangles for a dense part, the form kept (Blender's edge collapse); colour and weights come from the nearest old point."""
    import bpy
    from mathutils.kdtree import KDTree
    me = bpy.data.meshes.new('thin')
    me.from_pydata([tuple(map(float, v)) for v in g.v], [], [list(map(int, f)) for f in g.f])
    ob = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio
    out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V, F_ = np.array([v.co[:] for v in out.vertices]), [tuple(p.vertices) for p in out.polygons]
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    kd = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        kd.insert(v, i)
    kd.balance()
    N, M = g.normals(), Geo(V, F_).normals()
    near = []
    for v, n in zip(V, M):                                                # the nearest point of the same side: thin cloth has two colours
        c = kd.find_n(v, 10)
        near.append(min(c, key=lambda x: x[2] + .06 * (1 - float(N[x[1]] @ n)))[1])
    near = np.array(near)
    g.p0 = g._p0()[near] + (V - g.v[near])
    g.v, g.f, g.col = V, F_, g.col[near]
    if g.w[0] == 'map':
        g.w = ('map', {b: np.asarray(w)[near] for b, w in g.w[1].items()}, 0)


def dress():
    """Everything the kit adds late, then the cuts that keep the count in budget."""
    m._dress()
    for f_ in m._forms:
        f_._dress()
    for g in m.parts:                                                     # a thick lining: the light web model merges points, and must not push it through the cloth
        if g.mat == 'cloth' and len(g.v) > 2000 and any(b.startswith(('sk', 'cape')) for b in g.w[1]):
            lin = g.col[:, 2] > g.col[:, 0]
            d = g.normals() * (.030 * lin)[:, None]
            g.p0 = g._p0() + d; g.v = g.v + d
    cull()
    count = lambda g: sum(len(f) - 2 for f in g.f)
    cloth = lambda g: g.mat == 'cloth' and any(x.startswith(('cape', 'sk')) for x in g.w[1]) and count(g) > 2000
    free = [g for g in m.parts if not (g.fx or getattr(g, 'keep', False) or any(x.startswith(('fx', 'chain')) for x in g.w[1]) or cloth(g) or count(g) < 170)]
    rest, most = sum(count(g) for g in m.parts) - sum(count(g) for g in free), sum(count(g) for g in free)
    share = lambda g: 1.1 if count(g) > 2600 and g.mat == 'skin' and 'hand.L' in g.w[1] else .45 if count(g) > 2600 else .75 if count(g) > 1300 else 1.0 if count(g) > 420 else 1.6      # calm cloth gives most, small round things least
    a, b = 0, 1
    for _ in range(30):                                                  # find the measure that meets the budget
        r = (a + b) / 2
        a, b = (a, r) if rest + sum(count(g) * min(1, r * share(g)) for g in free) > m.budget - 1200 else (r, b)
    print('thin', round(r, 2), 'fixed', rest, 'free', most, sorted(((count(g), g.mat, list(g.w[1])[0]) for g in free), key=lambda x: -x[0])[:30])
    for g in free:
        if r * share(g) < 1:
            thin(g, r * share(g))


CARD = dict(clip='idle', frame=0, yaw=24, pitch=-9, zoom=1.21, shift=(-.02, 0))

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    dress()
    if 'sizes' in args:
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0]) for g in m.parts), key=lambda x: -x[0])
        D = {}
        for n_, mt, b in L:
            D[b.split('.')[0][:5]] = D.get(b.split('.')[0][:5], 0) + n_
        print(sorted(D.items(), key=lambda x: -x[1]))
        print(sum(x[0] for x in L), 'fx', sum(x[0] for x in L if x[2].startswith('fx')), L[:40])
    elif args and args[0].endswith('.png'):
        clip, *fr = args[1:] or ['']
        V = dict(body=(('body', 20, 3), ('body', -135, 58), ('body', 45, 58), ('body', 160, 8)), close=(('head', 20, 2), ('head', 75, 4), ('chest', 20, 4), ('chest', 170, 15)))
        if clip in V:
            v, clip = V[clip], ''
        else:
            v = V['body']
        m.preview(args[0], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 760)
    else:
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao_tint='#4a2a18', ao=0 if '--draft' in sys.argv else .45, soft=1)

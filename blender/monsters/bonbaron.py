"""Bonbaron, Lord of the Gilded Box: a stately baron who is a praline himself. He stands in the fluted gold paper of his own box: it is his collar, his
cape and the crown under his hat. Dark glazed chocolate plate, pink icing that has run down over it, an ivory mask with a curled moustache, a cane with a
ruby drop. The box of light he draws round others is the one he steps out of.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch


class Baron(Human):
    """The card has a pose of its own, made after the export: card_pose() defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            kept, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**kept, **s.clips}
        super().pose(clip, frame)


m = Baron('bonbaron', 'Bonbaron, Lord of the Gilded Box', H=2.54, build=dict(BUILD['big'], mix=1.10, wide=1.15, heads=7.7, arm=1.05, legs=1.05), deck='Candy', role='medium',
          attribute='EARTH', type='Warrior', level=6, atk=2300, defense=1900, accent='#ff8fc0', range='melee', reach=3.3,
          lore='Every guest at his table receives a box with a ribbon, and nobody has ever dared to refuse it. '
               'The boxes come back empty, polished and very politely addressed to the next of kin.')
m.budget = 120000
U = m.U
C0, C1, C2, C3 = '#2b110b', '#4e2112', '#7d3b1e', '#b9713f'               # glazed chocolate
P0, P1, P2, P3 = '#b03a72', '#f0629c', '#ff93bf', '#ffd0e4'               # icing and paper, the pink of the deck
G0, G1, G2, G3 = '#9a6416', '#e0a634', '#ffd465', '#fff2bd'               # gold foil
IC0, IC1 = '#ff9cc4', '#fff4f8'                                           # white icing with a breath of pink
RUBY, EYE = '#e01040', '#ffd873'
SUIT = '#7a2f4c'
hyp = np.hypot
choc = lambda t: ramp([(0, C0), (.40, C1), (.78, C2), (1, C3)], np.clip(t, 0, 1))
pink = lambda t: ramp([(0, P0), (.40, P1), (.80, P2), (1, P3)], np.clip(t, 0, 1))
gold = lambda t: ramp([(0, G0), (.40, G1), (.80, G2), (1, G3)], np.clip(t, 0, 1))


# ---------------------------------------------------------------- the workshop

def sheet(fn, nu, nv, th, outside, inside, wrap=False, u0=-1.0, u1=1.0, mats=('metal', 'cloth')):
    """Folded paper with a front and a back of its own: two skins from fn(u, q) that both look outwards, closed by a rim. outside(u, q) and inside(u, q)
    give the colours; the outside is where d/du x d/dq points. -> (front, back), each with .u and .q."""
    u = np.linspace(u0, u1, nu + 1)[:-1] if wrap else np.linspace(u0, u1, nu)
    q = np.linspace(0, 1, nv)
    G, Q = np.meshgrid(u, q)
    e = 1e-3
    N = np.cross(fn(G + e, Q) - fn(G - e, Q), fn(G, np.minimum(Q + e, 1)) - fn(G, np.maximum(Q - e, 0)))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    P = fn(G, Q)
    t = np.minimum(1, .15 + np.minimum(Q, 1 - Q) * 14)
    if not wrap:
        t = np.minimum(t, np.minimum(1, .15 + np.minimum(G - u0, u1 - G) / (u1 - u0) * 28))
    k = len(u)
    i = np.arange(nv * k).reshape(nv, k)
    c = np.arange(k if wrap else k - 1)
    F = np.stack([i[:-1][:, c], i[:-1][:, (c + 1) % k], i[1:][:, (c + 1) % k], i[1:][:, c]], -1).reshape(-1, 4)
    out = []
    for s_, col, mt in ((1, outside, mats[0]), (-1, inside, mats[1])):
        g = Geo((P + N * (s_ * th / 2 * t)[..., None]).reshape(-1, 3), F if s_ > 0 else F[:, ::-1], mat=mt, sharp=180)
        n = np.cross(g.v[g.f[0][1]] - g.v[g.f[0][0]], g.v[g.f[0][2]] - g.v[g.f[0][0]])
        if n @ N[0, 0] * s_ < 0:
            g.f = [f[::-1] for f in g.f]
        g.u, g.q = G.ravel(), Q.ravel()
        g.col[:, :3] = col(g.u, g.q)
        out.append(g)
    return out


def put(g, w):
    """w: {bone: weights} or the name of one bone."""
    if isinstance(w, str):
        return m.add(g, w)
    g.w = ('map', w, 0)
    return m.add(g)


def strip(P, N, w, col, mt='bone', lift=.0, rise=.35):
    """An open, slightly domed ribbon along P that lies on a surface with normals N: fine lines without an underside."""
    P = np.asarray(P, float)
    N = np.broadcast_to(np.asarray(N, float), P.shape)
    T, S, N = frame_along(P, N)
    w = np.broadcast_to(np.asarray(w, float), len(P))
    x = np.array([-1, -.5, .5, 1.0])
    v = np.stack([P + S * (w * a)[:, None] + N * (lift + w * rise * (1 - a * a))[:, None] for a in x], 1)
    n = len(P)
    g = Geo(v.reshape(-1, 3), [(r * 4 + c, r * 4 + c + 1, r * 4 + c + 5, r * 4 + c + 4) for r in range(n - 1) for c in range(3)], mat=mt, sharp=180)
    if (g.normals().reshape(n, 4, 3)[:, 1] * N).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    g.i = np.repeat(np.arange(n), 4)
    return g.paint(col)


def praline(R, H_, bone, o, d, face=FRONT, cup=True, lines=5, turn=0.0, seg=40):
    """A dome of glazed chocolate with icing drawn over it in one zigzag, sitting in a fluted cup of gold paper."""
    k = np.linspace(0, 1, 11)
    pf = [(R * sin(a) ** .92, H_ * cos(a)) for a in np.linspace(0, pi / 2, 12)] + [(R * .92, -.10 * R), (R * .70, -.16 * R)]
    g = lathe(pf[::-1], seg, 1, 180)
    g.col[:, :3] = choc(.30 + .55 * smoothstep(g.v[:, 2], 0, H_))
    m.add(g.aim(o, d, face).use('gem').surface('smooth'), bone)
    zz = lambda x, y: H_ * np.sqrt(np.maximum(1 - (np.hypot(x, y) / R) ** (2 / .92), 0))
    pts = []
    for i in range(lines * 2):
        x = R * (-.74 + 1.48 * i / (lines * 2 - 1))
        y = math.sqrt(max(.80 ** 2 - (x / R) ** 2, .01)) * R * (1 if i % 2 else -1)
        pts.append((x, y, 0))
    c, s = math.cos(turn), math.sin(turn)
    q = spline(np.array(pts) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]), 7)
    q[:, 2] = zz(q[:, 0], q[:, 1])
    N = q / np.array([R, R, H_]) ** 2
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    w = R * .040 * np.minimum(1, .5 + 6 * np.minimum(np.linspace(0, 1, len(q)), np.linspace(1, 0, len(q))))
    m.add(strip(q, N, w * 1.25, P2, 'bone', -.002, .9).aim(o, d, face), bone)
    if cup:
        n = 20 if R > .3 * U else 12

        def cone(u, t):
            u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float))
            f = cos(u * n)
            r = R * (.93 + .30 * t ** .8 + .050 * f * (.3 + .7 * t))
            return np.stack([r * cos(u), r * sin(u), -.24 * R + R * (.52 * t + .035 * f * smoothstep(t, .7, 1))], -1)
        a, b = sheet(cone, n * 4, 4, .012 * U, lambda u, t: gold(.35 + .35 * cos(u * n) + .25 * t), lambda u, t: gold(.50 + .3 * t), True, 0, 2 * pi, ('metal', 'metal'))
        for g in (a, b):
            m.add(g.aim(o, d, face), bone)


m.hands(left=58, right=215)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .195 * U, _a, _p)     # where the closed fingers really meet
m.suit(SUIT)
m.gorget((C0, C2), 1, G2, high=141.2, mat='gem')
nb, nt = m.P['neck'], m.HC + A(0, .02, -.30) * U                            # a wound neckcloth closes the gap under the mask
g = tube([nb - UP * .10 * U, nb + (nt - nb) * .35, nb + (nt - nb) * .7, nt], [(.34 * U, .33 * U), (.315 * U, .31 * U), (.31 * U, .32 * U), (.27 * U, .28 * U)], 28, 5, up=FRONT, sharp=180)
g.col[:, :3] = pink(.30 + .22 * cos((g.v[:, 2] - nb[2]) / U * 26 + 1.5 * np.arctan2(g.v[:, 0], -g.v[:, 1])))
m.add(g.use('cloth'), 'neck')

# ---------------------------------------------------------------- mask, moustache, hat
F = m.mask((C0, C2), eye=EYE, trim=G2, slant=.52, lower=138.6, upper=163, side=1.25, holes=1.05, keel=.12, muzzle=.055, jaw=.26, wide=1.0, brow=.045, void='#120406', mat='gem')


def laid(pts, lift=.036, n=6, far=6.9):
    """A smooth line on the mask through (x, z); beyond its edge the line goes on through the air. -> points, normals."""
    q = spline(np.array([(x, z, 0) for x, z in pts], float), n)
    P, N = [], []
    for x, z, _ in q:
        x1 = float(np.clip(x, -far, far))
        z = max(z, 142.2)
        s_ = F.spot(x1, z)
        for _ in range(60):                                               # the face is narrower here, or the ray met a seam
            if s_ is not None:
                break
            x1 = x1 * .95 + .011
            s_ = F.spot(x1, z)
        p, nn, _ = s_
        e = (abs(x) - abs(x1)) * U / 22.16
        P.append(p + nn * lift * U + unit(A(np.sign(x), -.12, 0)) * e); N.append(nn)
    P, N = np.array(P), np.array(N)
    for _ in range(3):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
    return P, N / np.linalg.norm(N, axis=1, keepdims=True)


def piped(P, N, r, flat_=.85, twist=5, seg=10):
    """A stroke of piped icing: round, with the soft ridges of the nozzle turning along it."""
    T, S, N = frame_along(P, N)
    k = np.linspace(0, 2 * pi, seg * 2, endpoint=False)
    rows = []
    for i in range(len(P)):
        w = 1 + .10 * cos(k * 5 + i / len(P) * twist * pi)
        rows.append(P[i] + np.outer(cos(k) * w * r[i], S[i]) + np.outer(sin(k) * w * r[i] * flat_, N[i]))
    g = _stitch(rows, True, 180)
    kk = np.append(np.tile(1 + .5 * cos(k * 5), len(P)), [1, 1]) + 0
    g.col[:, :3] = ramp([(0, IC0), (1, IC1)], np.clip(.35 + .65 * smoothstep(g.normals()[:, 2], -.7, .6), 0, 1))
    return g.use('bone').surface('smooth')


for q in (1, -1):                                                         # the moustache: one full stroke of icing that ends in a curl
    P, N = laid([(q * x, z) for x, z in ((.15, 147.0), (1.9, 147.1), (4.2, 145.7), (6.6, 145.2), (8.9, 146.6), (10.2, 149.2), (9.6, 151.2), (8.2, 151.2), (7.9, 149.8))], .060, 5)
    k = np.linspace(0, 1, len(P))
    P = P + np.outer(.05 * U * sin(k * pi), FRONT)
    m.add(piped(P, N, U * np.interp(k, (0, .10, .25, .50, .75, .92, 1), (.030, .066, .086, .064, .042, .030, .018)), twist=7), 'head')
    P, N = laid([(q * x, z) for x, z in ((1.1, 151.6), (3.0, 153.2), (5.6, 155.3), (7.6, 157.4))], .050, 5)          # the brow, drawn down hard
    k = np.linspace(0, 1, len(P))
    m.add(piped(P, N, U * np.interp(k, (0, .2, .6, 1), (.028, .050, .036, .012)), twist=4, seg=8), 'head')
    for pts, w_, c_, mt in (([(1.7, 149.6), (3.6, 148.4), (6.0, 149.0), (7.6, 151.8), (8.0, 156.0)], .015, G2, 'metal'),
                            ([(3.6, 141.4), (5.2, 143.6), (6.2, 146.4)], .012, G2, 'metal'), ([(1.6, 143.4), (2.6, 141.4), (2.7, 139.8)], .012, P2, 'bone'),
                            ([(.9, 156.0), (2.0, 158.4), (4.2, 159.8), (6.2, 159.6)], .014, P2, 'bone')):
        P, N = laid([(q * x, z) for x, z in pts], .037, 5, 8.2)
        k = np.linspace(0, 1, len(P))
        m.add(strip(P, N, w_ * U * np.minimum(1, .2 + 5 * np.minimum(k, 1 - k)), c_, mt, 0, .7), 'head')
p, n = F.spot(0, 142.6)[:2]                                                # a small pointed beard, one drop of icing
k = np.linspace(0, 1, 12)
P = p + n * .05 * U + np.outer(.03 * sin(k * pi) * U, FRONT) + np.outer(-(.40 * k - .06) * U, UP)
m.add(piped(P, FRONT, U * np.interp(k, (0, .18, .5, .85, 1), (.028, .062, .046, .018, .006)), 1, 4, 8), 'head')
P, N = laid([(0, z) for z in (149.0, 151.5, 154.5, 157.5)], .037, 5)
m.add(strip(P, N, .017 * U * np.interp(np.linspace(0, 1, len(P)), (0, .3, 1), (.4, 1, .7)), G2, 'metal', 0, .8), 'head')

HB = m.HC + A(0, .05, .34) * U                                             # the hat sits a little to one side
HD = unit(A(.10, .10, 1))
hat = lambda g, mt=None: m.add(g.aim(HB, HD, FRONT), 'head')
g = ball((.44 * U, .47 * U, .50 * U), 32, 18).move(*(m.HC + A(0, .06, .02) * U))          # the back of the head: glazed, no hair
g.col[:, :3] = choc(.25 + .5 * smoothstep(g.normals()[:, 2], -.6, 1))
m.add(g.use('gem').surface('smooth'), 'head')
R_, H__ = .545 * U, .55 * U
pf = [(R_ * sin(a) ** .90, .12 * U + H__ * cos(a)) for a in np.linspace(0, pi / 2, 14)] + [(R_ * .95, .02 * U), (R_ * .75, -.06 * U)]
g = lathe(pf[::-1], 44, 1, 180)
g.col[:, :3] = choc(.28 + .58 * smoothstep(g.v[:, 2], 0, H__))
hat(g.use('gem').surface('smooth'))
t = np.linspace(0, 1, 76)                                                  # one rope of icing winds up to the ruby
an = t ** .9 * 2 * pi * 2.6
th = pi / 2 * (1 - t * .86) * .97
r = R_ * sin(th) ** .90
P = np.stack([r * cos(an), r * sin(an), .12 * U + H__ * cos(th) + .010 * U], 1)
N = P / np.array([R_, R_, H__]) ** 2; N /= np.linalg.norm(N, axis=1, keepdims=True)
for ph in (0, pi):
    k = np.linspace(0, 126, 76)
    T_, S_, N_ = frame_along(P, N)
    Q = P + S_ * (.018 * U * cos(k + ph))[:, None] + N_ * (.018 * U * sin(k + ph))[:, None]
    hat(cord(Q, N_, .026 * U * np.interp(t, (0, .05, .9, 1), (.5, 1, .9, .6)), 1, False, None, P2 if ph else P3, 5, 'bone'))
NP = 18


def crown(u, q):
    """The fluted gold cup of the hat; its folds stand up like the points of a crown."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    f = np.sign(cos(u * NP)) * np.abs(cos(u * NP)) ** .8
    r = U * (.47 + .32 * q ** .85 + .040 * f * (.25 + .75 * q))
    return np.stack([r * cos(u), r * sin(u) * 1.02, U * (-.10 + .42 * q + .050 * f * smoothstep(q, .55, 1) + .05 * smoothstep(q, .5, 1) * cos(u - pi / 2) * -1)], -1)


for g in sheet(crown, NP * 5, 6, .014 * U, lambda u, q: gold(.30 + .32 * cos(u * NP) + .30 * q), lambda u, q: gold(.55 + .3 * q), True, 0, 2 * pi, ('metal', 'metal')):
    hat(g)
a_ = np.linspace(0, 2 * pi, 44, endpoint=False)
hat(cord(np.stack([.475 * U * cos(a_), .485 * U * sin(a_), np.full(44, -.085 * U)], 1), np.stack([cos(a_), sin(a_), 0 * a_], 1), .042 * U, 1, True, None, P1, 8, 'bone'))    # hat band
for i in range(16):
    a = 2 * pi * i / 16
    hat(ball(.024 * U, 8, 4).move(.515 * U * cos(a), .525 * U * sin(a), -.085 * U).paint(G2).use('metal'))
tp = HB + HD * (.12 * U + H__)
m.add(lathe([(0, -.03 * U), (.15 * U, -.02 * U), (.17 * U, .02 * U), (.14 * U, .06 * U), (.11 * U, .06 * U)], 28, 2, 180).aim(tp, HD, FRONT).paint(G2).use('metal'), 'head')
g = lathe([(0, .02 * U), (.10 * U, .04 * U), (.135 * U, .11 * U), (.10 * U, .20 * U), (.040 * U, .29 * U), (0, .34 * U)], 24, 3, 180)
g.grad('#6a0420', '#ff5a7c', 'z')
m.add(g.aim(tp, HD, FRONT).use('gem').surface('smooth'), 'head')
a, n = F.spot(0, 159.5)[:2]
m.jewel((m.HC + A(0, -.56, .24) * U, unit(A(0, -1, .25)), None), .080, RUBY, G2, 0, 1.25, 'head')

# ---------------------------------------------------------------- cuirass: glazed chocolate, pink icing that has run down from the neck
ang = lambda c: np.arctan2(c.x, -c.y)
blob = lambda c, x, z, sx, sz: np.exp(-((c.ax - x) / sx) ** 2 - ((c.z - z) / sz) ** 2)
chest = lambda c: np.where(c.y < 1, .055 * blob(c, 7.4, 121.0, 6.8, 5.4), .035 * blob(c, 7.5, 121, 5.5, 8.0))
m.shell(lambda c: lo(135.5 - c.z - .10 * np.maximum(c.ax - 9, 0) ** 1.3, c.z - 111.0 + .10 * np.maximum(9 - c.ax, 0) ** 1.25, c.trunk + 1.2), .060, lambda c: choc(.18 + .60 * (c.z - 108) / 24 + 3.2 * chest(c)), G2, mat='gem', lift=chest, relax=40, trim_r=.015)
RUN = lambda c: 127.6 + 1.9 * cos(ang(c) * 7 + .4) + 1.3 * cos(ang(c) * 3 + 1.2) + 1.2 * cos(ang(c) * 12)
m.shell(lambda c: lo(136.4 - c.z, c.z - RUN(c), c.trunk + 1.5), .082, lambda c: pink(.45 + .5 * smoothstep(c.z, 118, 134)), None, mat='gem', lift=chest, relax=14, sink=.05)
m.shell(lambda c: lo(114.0 - c.z, c.z - 97.0, c.trunk + 1.2), .030, lambda c: pink(.30 + .55 * np.exp(-(c.ax / 10) ** 2)), None, mat='bone', relax=10)
for iz, z in enumerate((110.6, 105.4)):                                     # the waistcoat is a bar of chocolate: two rows of cushions
    for x in (-9.6, -3.2, 3.2, 9.6):
        sp = m.spot(x, z)
        if sp is None:
            continue
        w_, h_ = 3.0 * U / 22.16 * 1.12, 2.35 * U / 22.16 * 1.05
        t_ = np.linspace(0, 2 * pi, 28, endpoint=False)
        ro = np.stack([w_ * np.sign(cos(t_)) * np.abs(cos(t_)) ** .42, h_ * np.sign(sin(t_)) * np.abs(sin(t_)) ** .42], 1)
        rows = [np.column_stack([ro * k, np.full(28, z_ * U)]) for k, z_ in ((1.0, -.03), (1.0, .030), (.93, .060), (.74, .072), (.68, .060), (.40, .064))] + [np.array([[0, 0, .066 * U]])]
        g = _stitch(rows, False, 180)
        g.col[:, :3] = choc(.30 + 7 * g.v[:, 2] / U)
        g.aim(sp[0] + sp[1] * .022 * U, sp[1], UP)
        m._put(g.use('gem').surface('smooth'), np.tile(sp[2], (len(g.v), 1)))
m.belt(100.6, .15, .10, C1, G2, thick=.036, mat='gem')
bk = m.torso(np.zeros(1), 100.4, np.array([.155 * U]))[0]
for q in (1, -1):                                                          # the buckle: a bow of gold ribbon with the ruby as its knot
    for L, W, dz, bnd in ((.46, .24, .055, 30), (.34, .21, -.13, 16)):
        t = np.linspace(0, 1, 15)
        P = bk + np.stack([q * U * L * (t if dz < 0 else sin(t * pi) ** .8 * (.62 + .38 * (t < .5))), -U * (.05 * sin(t * pi)) - .02 * U, U * ((dz * 1.0 * (t - .5) * 2.4 if dz > 0 else -.92 * t))], 1)
        if dz > 0:
            P = bk + np.stack([q * U * L * np.sqrt(np.maximum(sin(t * pi), 0)) * .98 + q * .02 * U, -U * (.03 + .07 * sin(t * pi)), U * (.17 * -cos(t * pi) * sin(t * pi) ** .5 + .05 * sin(t * pi))], 1)
        nn = FRONT + UP * .1 if dz < 0 else np.stack([0 * t, -np.abs(cos(t * pi)) - .3, -cos(t * pi)], 1) * 1.0
        g = sweep(P, FRONT if dz < 0 else unit(A(0, -1, 0)), U * (W / 2) * (np.interp(t, (0, .2, 1), (.35, 1, 1.15)) if dz < 0 else .40 * np.ones(15)), .014 * U, .12, 10)
        g.col[:, :3] = gold(.45 + .45 * np.abs(g.u) * (1 if dz < 0 else .6) + .2 * sin(g.t * pi))
        m.add(g.use('metal'), 'hips')
m.jewel((bk + FRONT * .10 * U, FRONT, None), .100, RUBY, G2, 0, bone='hips')

# icing drawn on the plate: scrolls under the glaze, front and back
for bk_ in (False, True):
    m.scroll(6.6, 116.0, 2.6, 215, 1.2, 1, mirror=True, off=.118 if not bk_ else .092, r=.017, col=P3, back=bk_, mat='bone')
m.jewel((lambda s: (s[0] + s[1] * .115 * U, s[1], s[2]))(m.spot(0, 119.5)), .085, RUBY, G2, rays=10)

# a jabot of piped cream under the beard
for i, (z, w, h_, d) in enumerate(((133.0, .40, .50, .215), (136.0, .34, .36, .185), (138.6, .26, .26, .150))):
    c = m.spot(0, min(z, 133))[0] * [0, 1, 0] + A(0, -d * U, m.M(A(0, 0, z / 100))[2])

    def frill(u, q, c=c, w=w, h_=h_):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
        f = cos(u * 4.5 * pi)
        x = u * (.45 + .62 * q) * w
        return c + np.stack([x, -.05 * f * (.25 + .75 * q) - .04 * sin(q * pi) + .20 * x * x / w, -h_ * q * (1 - .30 * u * u) + .015 * f * q + .10 * u * u * w], -1) * U
    for g in sheet(frill, 37, 6, .014 * U, lambda u, q: pink(.6 + 0 * u), lambda u, q: ramp([(0, P2), (.45, P3), (1, '#ffffff')], np.clip(.15 + .5 * q + .35 * cos(u * 4.5 * pi), 0, 1)), mats=('bone', 'bone')):
        m.add(g, 'chest')
    us_ = np.linspace(-1, 1, 37)
    m.add(cord(frill(us_, 1.0), FRONT, .012 * U, 1, False, None, P1, 4, 'bone'), 'chest')

# ---------------------------------------------------------------- arms and legs
m.shell(lambda c: lo((c.up + .02) * 29, (.60 - c.up) * 29, c.arm + 1.5), .040, lambda c: pink(.72 - .5 * c.up), None, mat='cloth', lift=lambda c: .06 * sin(pi * np.clip(c.up / .60, 0, 1)))
m.shell(lambda c: lo((c.up - .34 - .05 * cos(np.arctan2(c.y, c.x * c.q - 20))) * 29, (.88 - c.up) * 29, c.arm + 1.5), .062, lambda c: choc(1.0 - .75 * c.up), G2, mat='gem', lift=lambda c: .030 * smoothstep(c.up, .60, .36), relax=8, trim_r=.014)
m.shell(lambda c: lo((c.fo + .06) * 24, (.97 - c.fo) * 24, c.arm), .046, lambda c: choc(.80 - .5 * c.fo), G2, mat='gem', double=False, lift=lambda c: .040 * smoothstep(c.fo, .40, .05), trim_r=.014)
m.shell(lambda c: lo((c.fo + .10) * 24, (.27 + .10 * cos(np.arctan2(c.y, c.z - 105) * 5) - c.fo) * 24, c.arm), .066, lambda c: pink(.80 - .9 * c.fo), None, mat='gem', lift=lambda c: .036 * smoothstep(c.fo, .40, .05), sink=.05)
m.shell(lambda c: lo((c.fo - .80) * 24, c.hand + 5.4), .030, lambda c: pink(.55 + .3 * smoothstep(c.fo, 1.0, 1.5)), None, mat='skin', relax=1)       # gloves
m.shell(lambda c: lo(96 - c.z, (.90 - c.th) * 40, hi(c.leg + 6, 4 - np.abs(c.z - 88))), .034, lambda c: pink(.42 + .20 * cos(ang(c) * 5)), None, mat='cloth', relax=6)    # breeches
m.shoes(C1, C0, shaft=None, toe=C2, trim=G2)
sa = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)
m.shell(lambda c: lo((c.sh + .02) * 37 + 4.5 * cos(sa(c)), (.97 - c.sh) * 37, c.leg), .058, lambda c: choc(.85 - .55 * c.sh), G2, mat='gem', trim_r=.014, relax=8)
m.shell(lambda c: lo((c.sh + .04) * 37 + 4.7 * cos(sa(c)), (.30 + .09 * cos(sa(c) * 6 + .5) + .05 * cos(sa(c) * 3) - c.sh) * 37, c.leg), .086, lambda c: pink(.85 - .8 * c.sh), None, mat='gem', relax=6, sink=.05)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.03]), np.array([0.]), np.array([.055 * U]))[0]
    praline(.200 * U, .125 * U, 'shin' + n_, o, unit(A(q * .06, -1, .16)), UP, True, 3, .5 * q, 28)

# ---------------------------------------------------------------- shoulders: two pralines from the same box
for q in (1, -1):
    c = m.P['shoulder'] * [q, 1, 1]
    praline(.52 * U, .34 * U, 'upper' + ('.L' if q > 0 else '.R'), c + A(q * .13, -.02, .05) * U, unit(A(q * .72, -.10, .72)), FRONT, True, 5, .6 * q)

# ---------------------------------------------------------------- the paper: coat tails, collar, cape
m.skirt(99.5, 2.30, .60, gap=1.15, pleats=9, deep=.050, off=.075, col=(P1, P3), inside='#c94a84', trim=G2, seg=66, hem=lambda a: 1.0 + .12 * float(smoothstep(abs(a), .8, 2.6)))
host = max((g for g in m.parts if g.w[0] == 'map' and 'sk0' in g.w[1]), key=lambda g: len(g.f))      # the coat: icing is drawn on it where the cloth is
HG = host.v.reshape(27, -1, 3)[:13]
HW = {b: np.asarray(v).reshape(27, -1)[:13] for b, v in host.w[1].items() if np.asarray(v).max() > 0}


def on_coat(u, q, G=None):
    """The outside of the coat at u (0..1 round it, from its left front edge to its right) and q (0..1 down)."""
    G = HG if G is None else G[..., None]
    x, y = np.clip(np.asarray(u, float), 0, 1) * (HG.shape[1] - 1), np.clip(np.asarray(q, float), 0, 1) * 12
    i, j = np.minimum(x.astype(int), HG.shape[1] - 2), np.minimum(y.astype(int), 11)
    a, b = (x - i)[:, None], (y - j)[:, None]
    return (G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b


def icing(u, q, r, col, mt='bone'):
    P = on_coat(u, q)
    e = .004
    N = np.cross(on_coat(u + e, q) - on_coat(u - e, q), on_coat(u, q + e * 3) - on_coat(u, q - e * 3))
    N *= np.sign((N * (P * [1, 1, 0])).sum(1, keepdims=True))
    g = strip(P + N / np.linalg.norm(N, axis=1, keepdims=True) * .004 * U, N, r * U, col, mt, 0, .8)
    return put(g, {b: on_coat(u, q, w)[:, 0][g.i] for b, w in HW.items()})


t = np.linspace(.004, .996, 220)
icing(t, .845 - .075 * np.abs(sin(t * pi * 26)) ** .7, .019, IC1)            # festoons of icing, a gold line above and below them
icing(t, .700 - .035 * np.abs(sin(t * pi * 26)) ** .8, .012, G2, 'metal')
icing(t, np.full(220, .905), .012, P0)
for i in range(27):
    c = on_coat(np.array([i / 26 * .992 + .004]), np.array([.858]))[0]
    g = ball((.034 * U,) * 3, 7, 4).move(*c).paint(C1 if i % 2 else G2).use('gem' if i % 2 else 'metal')
    put(g, {b: np.full(len(g.v), on_coat(np.array([i / 26 * .992 + .004]), np.array([.858]), w)[0, 0]) for b, w in HW.items()})
for u0 in (0.0, 1.0):                                                       # down the front edges a vine with leaves
    sg = 1 if u0 == 0 else -1
    q_ = np.linspace(.05, .66, 60)
    icing(u0 + sg * (.030 + .010 * sin(q_ * 28)), q_, .012, IC1)
    for i in range(8):
        qc = .10 + .07 * i
        k = np.linspace(0, 1, 7)
        icing(u0 + sg * (.030 + (.020 if i % 2 else -.016) * k ** .8), qc + .035 * k, .022 * sin(np.linspace(.3, pi - .15, 7)), G2 if i % 2 else P0, 'metal' if i % 2 else 'bone')
NCK = m.P['neck'][1]
zc = lambda z: m.M(A(0, 0, z / 100))[2]
NF = 15                                                                    # folds to each side


def fold(u, n, sharp=.75):
    f = cos(u * n * pi)
    return np.sign(f) * np.abs(f) ** sharp


def collar(u, q):
    """The fluted cup he stands in: open in front, high behind the head."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    a = pi + u * (pi - .62)                                                 # 0 = front
    b = np.clip((1 - cos(a)) / 2, 0, 1) ** .8                               # 1 behind
    f = fold(u, NF)
    r = .40 + (.52 + .22 * b) * q ** .80 + .050 * f * smoothstep(q, 0, .5) * (.35 + .65 * q)
    z = zc(135.5) / U - .10 * (1 - b) + (.16 + .80 * b) * q ** 1.25 + .055 * f * smoothstep(q, .6, 1)
    return np.stack([r * sin(a) * 1.22, NCK / U + .06 - r * cos(a) * .92, z], -1) * U


w_col = 'chest'
for g in sheet(collar, NF * 9 + 1, 8, .016 * U, lambda u, q: pink(.42 + .22 * fold(u, NF) + .30 * q), lambda u, q: gold(.34 + .30 * fold(u, NF) + .25 * q), mats=('cloth', 'metal')):
    m.add(g, w_col)
us = np.linspace(-1, 1, NF * 9 + 1)
m.add(cord(collar(us, 1.0), UP, .016 * U, 1, False, None, G3, 4), w_col)

BN_ = 4
YB = (m.torso(pi, 124.)[1] - NCK) / U                                       # his back
NC = 11


def cape(u, q, layer=0):
    """layer 0 is the gold foil, layer 1 the pink paper under it, longer and wider."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    L = (3.75 if layer == 0 else 4.72) * (1 - .05 * u ** 2)
    f = fold(u, NC, .8)
    au = np.abs(u)
    d = q * L                                                               # way down, the same for both layers
    w = .98 + .86 * (d / 3.75) ** .85                                       # both layers fold in step
    y = YB + .20 + .24 * d ** .7 + .155 * d ** 1.2 - (.52 + .10 * d) * au ** 2.4 + (-.110 if layer else .15 * smoothstep(d, .15, 1.2) * (1 - .45 * smoothstep(d, 2.6, 3.75)))      # air between the two
    am = (.045 + .034 * d ** .75)
    z = zc(134.0) / U - .16 * au ** 1.8 * (1 - q) - d + (.055 * f * smoothstep(q, .85, 1))
    return np.stack([u * w + .0 * f, NCK / U + y + am * f, z], -1) * U


ch = {}
for nm, x in (('capeL', .8), ('capeM', 0.), ('capeR', -.8)):
    ch[nm] = m.chain(nm, [cape(x, v, 1) for v in np.linspace(.04, 1, BN_ + 1)], 'chest')
    m.soft.append(dict(bones=ch[nm], w=.36, gain=.8, amp=1.5, phase=x, most=40))


def cape_w(u, q, layer):
    f = np.clip((np.asarray(q, float) * (1 if layer else 3.75 / 4.72) - .04) / .96, 0, 1) * BN_
    u = np.asarray(u, float)
    Lw = {'capeL': np.clip(u / .8, 0, 1), 'capeR': np.clip(-u / .8, 0, 1)}
    Lw['capeM'] = 1 - Lw['capeL'] - Lw['capeR']
    w = {'chest': 1 - smoothstep(f, 0, .5)}
    for nm, C in ch.items():
        for i, b in enumerate(C):
            a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
            e = smoothstep(f, i + .5, i + 1.5) if i < BN_ - 1 else 0
            w[b] = a * (1 - e) * Lw[nm]
    t_ = sum(w.values())
    return {b: v / t_ for b, v in w.items()}


NU = NC * 9 + 1
us = np.linspace(-1, 1, NU)
for layer, (o_, i_, mt) in enumerate(((lambda u, q: gold(.30 + .34 * fold(u, NC, .8) + .20 * (1 - q)), lambda u, q: gold(.30 + .2 * q), ('metal', 'metal')),
                                      (lambda u, q: pink(.50 + .26 * fold(u, NC, .8) + .20 * q), lambda u, q: pink(.30 + .16 * fold(u, NC, .8)), ('cloth', 'cloth')))):
    fn = lambda u, q, layer=layer: cape(u, q, layer)
    gs = sheet(fn, NU, 14, .016 * U, i_, o_, mats=mt[::-1])
    if layer == 0:
        gs = gs[1:]                                                         # nobody sees the back of the foil, the paper lies before it ...
    else:
        gs[1].f = [f for f in gs[1].f if gs[1].q[list(f)].mean() > .66]     # ... nor the front of the paper above the hem of the foil
        ids = np.unique(np.array(gs[1].f))
        mp = np.zeros(len(gs[1].v), int); mp[ids] = np.arange(len(ids))
        h = Geo(gs[1].v[ids], mp[np.array(gs[1].f)], gs[1].col[ids], gs[1].mat, 180)
        h.u, h.q = gs[1].u[ids], gs[1].q[ids]
        gs[1] = h
    for g in gs:
        put(g, cape_w(g.u, g.q, layer))
    c = cord(fn(us, 1.0), A(0, 1, .1), .015 * U, 1, False, None, G3 if layer == 0 else G2, 4)
    put(c, cape_w(np.append(np.repeat(us, 4), [-1, 1]), np.ones(len(c.v)), layer))
    for s_ in (-1, 1):
        qs = np.linspace(0, 1, 24)
        c = cord(fn(np.full(24, s_ * 1.0), qs), A(s_, .3, 0), .013 * U, 1, False, None, G2, 5)
        put(c, cape_w(np.full(len(c.v), s_ * 1.0), np.append(np.repeat(qs, 5), [0, 1]), layer))
    for v, wd in (((.90, .012), (.80, .007)) if layer == 0 else ((.93, .013),)):     # lines pressed into the paper
        P = fn(us, v)
        T = np.gradient(P, axis=0); N = np.cross(T, UP); N = N * np.sign(N[:, 1:2]); N /= np.linalg.norm(N, axis=1, keepdims=True)
        c = strip(P + N * .012 * U, N, wd * U, P1 if layer == 0 else G2, 'bone' if layer == 0 else 'metal')
        put(c, cape_w(us[c.i], np.full(len(c.v), v), layer))
# ---------------------------------------------------------------- the cane: chocolate, gold, and a drop of ruby as large as a fist
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
HAND = 1.36                                                                # the hand is this high when the cane stands on the ground
BUTT, TOP = HAND / U, 1.15
m.bone('cane', B(0, 0, .1), B(0, 0, 1.2), 'hand.R')
S_ = lambda g: m.add(g, 'cane')
SD = lambda prof, sg=20, res=2: lathe([(r * U, z * U) for r, z in prof], sg, res, 180).aim(g_, ax, side)
g = rod(np.array([B(0, 0, -BUTT + .25), B(0, 0, TOP - .30)]), .052 * U, 14, 2)
S_(g.paint(C1).use('gem').surface('smooth'))
h = np.linspace(0, 1, 90)                                                   # icing winds round the shaft
z = -BUTT + .55 + (BUTT + .1) * h
a = h * 2 * pi * 7
d = np.outer(cos(a), side) + np.outer(sin(a), pn)
S_(strip(g_ + d * .053 * U + np.outer(z * U, ax), d, .020 * U, P2, 'bone', 0, .6))
for z in (-BUTT + .40, -BUTT + .55, -.45, .45, TOP - .42):
    S_(SD([(.050, z - .06), (.078, z - .045), (.088, z), (.078, z + .045), (.050, z + .06)], 18, 1).paint(G2).use('metal'))
S_(SD([(0, -BUTT), (.050, -BUTT + .02), (.075, -BUTT + .10), (.070, -BUTT + .28), (.055, -BUTT + .42)]).grad(G1, G3, tuple(ax)).use('metal'))
S_(SD([(.052, TOP - .40), (.10, TOP - .30), (.17, TOP - .16), (.19, TOP - .02), (.15, TOP + .04), (0, TOP + .0)], 24).grad(G1, G3, tuple(ax)).use('metal'))
g = SD([(0, TOP - .06), (.13, TOP + .02), (.205, TOP + .16), (.190, TOP + .32), (.110, TOP + .50), (.035, TOP + .66), (0, TOP + .72)], 30, 3)
t = ((g.v - g_) @ ax / U - TOP) / .72
g.col[:, :3] = ramp([(0, '#5a0420'), (.35, '#c80c3c'), (.75, '#ff4a70'), (1, '#ffb0c0')], np.clip(t, 0, 1))
S_(g.use('gem').surface('smooth'))
for i in range(5):                                                          # gold leaves hold it
    a = 2 * pi * i / 5
    d = side * cos(a) + pn * sin(a)
    zz = np.linspace(0, 1, 9)
    P = np.array([g_ + ax * U * (TOP - .06 + .46 * k) + d * U * np.interp(k, (0, .35, .7, 1), (.15, .215, .200, .165)) for k in zz])
    S_(tone(sweep(P, d, U * .055 * np.interp(zz, (0, .3, .75, 1), (.8, 1.1, .6, .12)), .012 * U, .1, 8), [(0, G1), (1, G3)]).use('metal'))


# ---------------------------------------------------------------- posture
def arms(p, r, along, palm, l, lalong, lpalm, pole=(-.9, .5, -.7), lpole=(.9, .5, -.7)):
    """The cane hand at r with the ruby along `along`; the grip of the left hand at l, its thumb side along lalong."""
    m.hold(p, -1, r, along, palm, pole)
    m.hold(p, 1, l, lalong, lpalm, lpole)
    return p


CANE = (A(-.60, -.40, HAND), (-.02, -.02, 1), (1, -.3, 0))
READY = arms(m.stand(1, 8, 1.0, -12), *CANE, A(.44, -.60, 1.66), (-.50, .25, 1), (-.75, .75, .1), lpole=(1, .3, -.8))
READY['head'] = (-5, 1, -10)
m.stance(READY)
BREATH = arms(m.stand(1, 9, 1.0, -4), *CANE, A(.455, -.61, 1.685), (-.50, .20, 1), (-.75, .75, .1), lpole=(1, .3, -.8))
BREATH['hips']['loc'] = (.11 * U, 0, -.018 * U); BREATH['chest'] = (-1.6, 5, 6); BREATH['head'] = (-7, -1, 0)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 26, 70), loop=True, step=3)
# ================================================================ effects. All of them are light that fades with him, never solid
def fxb(n, p, d=UP, L=.4, parent='root'):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, parent)


def lit(N, lo_=.0):
    """Light painted on: from above and in front."""
    return np.clip(.5 + .5 * (N @ unit(A(-.35, -.55, .75))), lo_, 1)


def quadsheet(P, col, al):
    """Rows x columns of points as a see-through skin."""
    r, c = P.shape[:2]
    i = np.arange(r * c).reshape(r, c)
    F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    return Geo(P.reshape(-1, 3), F, np.column_stack([np.asarray(col).reshape(-1, 3), np.asarray(al).ravel()]), mat='fx', sharp=180)


def bar(p, q, r, c, al=1.0, sides=4):
    """A straight gold edge."""
    g = tube([p, q], [r, r], sides=sides, res=1, sharp=180)
    n = g.normals()
    g.col[:, :3] = ramp([(0, G0), (.45, G1), (.75, G2), (1, G3)] if c is None else [(0, c), (1, '#ffffff')], lit(n))
    g.col[:, 3] = al
    return g.use('fx')


# ---- the gilded box: four walls that turn about their lower edge, and a lid with a bow. It stands at BX, one metre to the edge.
BX = A(0, 0, .02)
BW, BHH = 1.0, 1.0
WALL = []
for i in range(4):
    a = pi / 2 * i                                                          # 0 = front
    n = A(sin(a), -cos(a), 0)
    t = A(cos(a), sin(a), 0)
    e = BX + n * BW / 2
    b = fxb(f'fx_wall{i}', e, UP, .5)
    WALL.append(b)
    X, Z = np.meshgrid(np.linspace(-.5, .5, 9), np.linspace(0, 1, 9))
    al = .30 + .30 * np.maximum(np.abs(X) * 2, np.abs(Z - .5) * 2) ** 4 + .10 * cos((X + Z) * pi * 8) ** 2
    cc = mix('#ff5fa6', '#ffd6e8', .30 + .45 * Z + .25 * cos((X + Z) * pi * 8) ** 2)
    P = e + X[..., None] * t * BW + Z[..., None] * UP * BHH
    m.add(quadsheet(P, cc, al), b)
    for s_ in (1, -1):                                                      # the ribbon runs up the middle, on both sides of the pane
        V_ = np.linspace(0, 1, 7)
        P = np.stack([e + n * s_ * .012 + UP * v * BHH + np.outer((-.085, -.05, .05, .085), t) for v in V_])
        m.add(quadsheet(P, np.stack([ramp([(0, G1), (1, G3)], np.array([.1, .9, .9, .1]))] * 7), np.full((7, 4), .96)), b)
    for p, q in ((-.5, .5),):
        m.add(bar(e + t * p, e + t * q, .020, None), b)
        m.add(bar(e + t * p + UP * BHH, e + t * q + UP * BHH, .024, None), b)
    for x in (-.5, .5):
        m.add(bar(e + t * x * .985, e + t * x * .985 + UP * BHH, .020, None), b)
    for x in (-1, 1):                                                       # a scroll of gold in each corner field
        k = np.linspace(0, 1, 22)
        r = .13 * (1 - .82 * k)
        an = 3.9 * pi * k * x + (0 if x > 0 else pi)
        for zc_ in (.72, .28):
            P = e + np.outer(x * .28 + r * cos(an), t) + np.outer(zc_ + r * sin(an) * (1 if zc_ > .5 else -1), UP) + n * .010
            m.add(strip(P, n, .011 * np.minimum(1, .3 + 3 * k), G3, 'fx'), b)
LC = BX + UP * (BHH + .02)
fxb('fx_lid', LC, UP, .4)
X, Y = np.meshgrid(np.linspace(-.54, .54, 9), np.linspace(-.54, .54, 9))
rr = np.maximum(np.abs(X), np.abs(Y)) / .54
P = LC + np.stack([X, Y, .05 * (1 - rr ** 2) + .02], -1)
m.add(quadsheet(P, mix('#ff6fae', '#ffe0ee', .35 + .55 * (1 - rr)), .50 + .35 * rr ** 5), 'fx_lid')
for i in range(4):
    a = pi / 2 * i
    n, t = A(sin(a), -cos(a), 0), A(cos(a), sin(a), 0)
    e = LC + n * .54
    m.add(bar(e - t * .54, e + t * .54, .026, None), 'fx_lid')
    P = np.stack([[e - t * .54, e + t * .54], [e - t * .54 - UP * .13, e + t * .54 - UP * .13]])
    m.add(quadsheet(P, np.stack([mix('#ff8fc0', '#ff8fc0', np.zeros(2))] * 2), np.full((2, 2), .75)), 'fx_lid')
    k = np.linspace(0, 1, 7)
    P = np.stack([LC + n * .54 * v + UP * (.085 - .05 * v * v) + np.outer((-.085, -.05, .05, .085), t) for v in k])
    m.add(quadsheet(P, np.stack([ramp([(0, G1), (1, G3)], np.array([.1, .9, .9, .1]))] * 7), np.full((7, 4), 1.0)), 'fx_lid')
    if True:                                                               # a loop of the bow over each ribbon
        k = np.linspace(0, 1, 15)
        d = unit(n + t * .55)
        P = LC + UP * .09 + np.outer(.42 * np.sin(k * pi) ** .75 * (1 - .10 * k), d) + np.outer(.30 * np.sin(k * pi) * (k - .15) * 1.25, UP)
        g = sweep(P, np.cross(d, unit(np.cross(d, UP))) + .001, .105 * (.35 + .65 * sin(k * pi) ** .6), .012, 0, 8)
        g.col[:, :3] = ramp([(0, P0), (.4, P1), (.75, P3), (1, '#ffffff')], lit(g.normals()))
        m.add(g.use('fx'), 'fx_lid')
g = ball((.10, .10, .085), 14, 9).move(*(LC + UP * .13))
g.col[:, :3] = ramp([(0, '#8a0630'), (.6, '#ff3a68'), (1, '#ffe0e8')], lit(g.normals()))
m.add(g.use('fx'), 'fx_lid')

# ---- the line of light the cane leaves
fxb('fx_tip', BX, UP, .3)
for i in range(10):
    a = 2 * pi * i / 10
    d = A(cos(a), .0, sin(a))
    L = .34 if i % 2 else .20
    m.add(fxg(sweep(BX + np.outer(np.linspace(.03, L, 6), d), FRONT, .030 * np.interp(np.linspace(0, 1, 6), (0, .3, 1), (.5, 1, .05)), .012, 0, 6), '#fff2bd' if i % 2 else '#ffb0d2', .95), 'fx_tip')
m.add(fxg(ball(.075, 12, 8).move(*BX), '#ffffff', 1), 'fx_tip')
# ---- the snap of the fingers
fxb('fx_snap', BX, FRONT, .3)
for i in range(12):
    a = 2 * pi * i / 12
    d = A(cos(a), 0, sin(a))
    L = (.44, .26, .34)[i % 3]
    m.add(fxg(sweep(BX + np.outer(np.linspace(.08, L, 6), d), FRONT, .026 * np.interp(np.linspace(0, 1, 6), (0, .5, 1), (.3, 1, .05)), .012, 0, 6), ('#ffffff', '#ffd465', '#ff93bf')[i % 3], 1), 'fx_snap')
m.add(disc_ring(.24, .06, 36, '#ffffff', P2, 1, .1).rot(90).move(*BX), 'fx_snap')
# ---- the burst
fxb('fx_star', BX, UP, .4)
rnd = np.random.default_rng(5)
for i in range(22):
    z = 1 - 2 * (i + .5) / 22
    a = i * 2.39996
    d = A(math.sqrt(1 - z * z) * cos(a), math.sqrt(1 - z * z) * sin(a), z)
    L = 1.25 if i % 3 == 0 else .85
    g = sweep(BX + np.outer(np.linspace(.12, L, 6), d), np.cross(d, A(.3, .2, .9)), .085 * np.interp(np.linspace(0, 1, 6), (0, .35, 1), (.4, 1, .04)), .030, 0, 6)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.35, G2 if i % 2 else P2), (1, G1 if i % 2 else P1)], g.t)
    m.add(g.use('fx'), 'fx_star')
g = ball(.34, 20, 12).move(*BX)
m.add(fxg(g, '#fff6da', 1), 'fx_star')
m.add(fxg(ball(.46, 20, 12).move(*BX), '#ff9cc8', .5), 'fx_star')
for i in range(2):
    fxb(f'fx_ring{i}', BX, UP, .4)
    m.add(disc_ring(1.0, .15 - .05 * i, 64, '#ffffff' if i else G3, P1 if i else G1, 1, .1).move(*(BX + UP * .01 * i)), f'fx_ring{i}')
SCRAP = []
for i in range(14):                                                        # what flies: scraps of gold paper, and pralines
    b = fxb(f'fx_bit{i}', BX, UP, .2)
    SCRAP.append(b)
    if i % 3 == 0:
        g = lathe([(0, .085), (.055, .070), (.088, .020), (.080, -.030), (0, -.034)], 14, 2, 180)
        g.col[:, :3] = ramp([(0, C0), (.5, C2), (.85, C3), (1, '#ffe6d0')], lit(g.normals()))
        m.add(g.use('fx').move(*BX), b)
        h = lathe([(.086, -.044), (.124, .010), (.120, .013), (.080, -.036)], 14, 1, 180)
        h.col[:, :3] = ramp([(0, G0), (1, G3)], lit(h.normals()))
        m.add(h.use('fx').move(*BX), b)
    else:
        X, Y = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 3))
        P = np.stack([X * .11, Y * .065, .022 * cos(X * pi * 1.5)], -1) + BX
        c = (G1, G3) if i % 3 == 1 else (P1, P3)
        m.add(quadsheet(P, mix(c[0], c[1], .5 + .5 * cos(X * pi * 1.5)), np.ones(X.shape)), b)
# ---- the wrapper: gold foil that closes round him, gathered over his head, its end spread like a flower
WC = A(0, .02, 0)
NW = 26
WPROF = spline([(0, .90, .02), (.10, 1.04, .30), (.35, 1.12, 1.10), (.62, .96, 2.05), (.80, .55, 2.62), (.91, .20, 2.90), (1.0, .17, 3.00)], 8)


def foil(a, q):
    r, z = np.interp(q, WPROF[:, 0], WPROF[:, 1]), np.interp(q, WPROF[:, 0], WPROF[:, 2])
    f = cos(a * NW + 1.6 * q)
    r = r * (1 + (.045 + .10 * smoothstep(q, .55, .95)) * f)
    return np.stack([r * sin(a), -r * cos(a), z], -1) + WC


SHELLS = []
for h in range(2):                                                          # two halves: they come from both sides and meet in front
    a = np.linspace(0, pi, NW * 3 + 1) * (1 if h == 0 else -1)
    b = fxb(f'fx_foil{h}', WC + A(0, .9, 0), UP, 1.0)
    SHELLS.append(b)
    q = 1 - (1 - np.linspace(0, 1, 16)) ** 1.15
    G, Q = np.meshgrid(a, q)
    P = foil(G, Q)
    f = .5 + .5 * cos(G * NW + 1.6 * Q)
    front = np.exp(-((np.abs(G)) / .95) ** 4)                               # thinner before him, so that he is seen through it
    lt = np.clip(.12 + .55 * f + .25 * (.5 + .5 * cos(G - .6)) + .12 * Q, 0, 1)
    cc = ramp([(0, G0), (.35, G1), (.70, G2), (1, G3)], lt.ravel()).reshape(*G.shape, 3)
    pk = ((Q > .10) & (Q < .16)) | ((Q > .66) & (Q < .72))
    cc = np.where(pk[..., None], ramp([(0, P0), (.5, P1), (1, P3)], lt.ravel()).reshape(*G.shape, 3), cc)
    al = np.where(front > .5, .34 + .42 * f ** 2, .80 + .12 * f)
    m.add(quadsheet(P, cc, np.clip(al, 0, 1)), b)
fxb('fx_knot', WC + UP * 2.98, UP, .4)
a = np.linspace(0, 2 * pi, 20 * 4 + 1)
G, Q = np.meshgrid(a, np.linspace(0, 1, 6))
f = cos(G * 20)
R_f = .17 + .62 * Q ** .8 + .06 * f * Q
P = np.stack([R_f * sin(G), -R_f * cos(G), 2.98 + .46 * Q ** .9 + .05 * f * Q], -1) + WC
m.add(quadsheet(P, ramp([(0, G0), (.4, G1), (.75, G2), (1, G3)], np.clip(.2 + .45 * f + .4 * Q, 0, 1).ravel()).reshape(*G.shape, 3), np.full(G.shape, .95)), 'fx_knot')
g = ring(.20, .055, 32, 8, sharp=180).move(*(WC + UP * 2.96))
g.col[:, :3] = ramp([(0, P0), (.5, P1), (1, P3)], lit(g.normals()))
m.add(g.use('fx'), 'fx_knot')
for s_ in (1, -1):                                                          # the bow that ties it
    k = np.linspace(0, 1, 15)
    P = WC + UP * 2.96 + FRONT * .22 + np.outer(s_ * .42 * sin(k * pi) ** .7, A(1, 0, 0)) + np.outer(-.24 * cos(k * pi) * sin(k * pi) ** .6, UP) + np.outer(.06 * sin(k * pi), FRONT)
    g = sweep(P, FRONT, .075 * (.4 + .6 * sin(k * pi)), .012, 0, 8)
    g.col[:, :3] = ramp([(0, P0), (.4, P1), (.8, P3), (1, '#ffffff')], lit(g.normals()))
    m.add(g.use('fx'), 'fx_knot')
# ================================================================ moves
def box(K, at_, size, walls, lid, spin=0.0):
    """Keys for the box standing at at_ (its floor) with edges of `size` (width, height). walls: for each wall [(frame, up 0..1, open in degrees)...];
    lid: [(frame, scale, height above the rim, turn about z)...]."""
    sw, sh = size
    c = A(*at_)
    for i, rows in enumerate(walls):
        a = pi / 2 * i
        n = A(sin(a), -cos(a), 0)
        rest_ = BX + n * BW / 2
        goal = c + n * sw / 2
        for f, up, op, *push in rows:
            d = n * (push[0] if push else 0) + UP * (push[1] if len(push) > 1 else 0)
            rot = deg(Quaternion(Vector(np.cross(UP, n)), rad(op)))
            K.setdefault(f, {})[WALL[i]] = dict(scale=.001 if up <= 0 else (sw, max(up, .02) * sh, sw), loc=tuple(goal - rest_ + d), rot=rot)
    for f, s_, h_, tz in lid:
        K.setdefault(f, {})['fx_lid'] = dict(scale=max(s_, .001) * sw, loc=tuple(c + UP * (sh + h_) + UP * .02 - LC), rot=(0, 0, tz))
    return K


rad = math.radians


def lift_cape(K, rows):
    """The cape gives way to the leg that steps back: rows = [(frame, degrees)...]."""
    for f, d in rows:
        for nm in ('capeL', 'capeM', 'capeR'):
            K.setdefault(f, {})[nm + '1'] = (d, 0, 0)
            K.setdefault(f, {})[nm + '2'] = (d * .45, 0, 0)
    return K


ATT, SNAP, HIT = 76, 38, 41
TG = A(0, -3.05, .03)                                                       # where the rival stands
LIFTC = arms(m.fight(1, .10, .70, 26, -3, (0, -.1)), A(-.55, -.42, 1.75), (.05, -.45, 1), (1, .2, 0), A(.46, -.62, 1.50), (-.50, .25, 1), (-.75, .75, .1), lpole=(1, .3, -.8))
LIFTC['head'] = (-6, 0, 8)
DRAW1 = arms(m.fight(1, .34, 1.0, 22, 8, (0, -.75)), A(-.66, -1.02, 1.38), (-.30, -1, -.12), (.9, -.2, .3), A(.56, -.40, 1.30), (-.2, .1, 1), (-.9, .4, 0), lpole=(1, .5, -.5))
DRAW2 = arms(m.fight(1, .34, 1.0, 10, 9, (0, -.85)), A(-.05, -1.16, 1.30), (.30, -1, -.18), (.9, .3, .3), A(.60, -.30, 1.30), (-.2, .1, 1), (-.9, .4, 0), lpole=(1, .5, -.5))
DRAW3 = arms(m.fight(1, .28, 1.0, 34, 2, (0, -.80)), A(-.52, -.92, 1.92), (-.10, -1, .35), (.9, 0, .3), A(.58, -.36, 1.36), (-.2, .1, 1), (-.9, .4, 0), lpole=(1, .5, -.5))
CALM = arms(m.fight(1, .12, .72, 14, -3, (0, -.72)), A(-.66, -.66, 1.28), (-.10, -.10, 1), (1, -.2, 0), A(.44, -.98, 2.08), (-.45, .20, 1), (-.80, .55, .1), lpole=(1, .1, -.8))
CALM['head'] = (-9, -4, 2)
SNAPD = arms(m.fight(1, .14, .72, 8, 0, (0, -.76)), A(-.67, -.68, 1.27), (-.10, -.10, 1), (1, -.2, 0), A(.46, -1.16, 1.94), (-.75, -.35, .65), (-.45, .75, -.4), lpole=(1, .1, -.8))
SNAPD['head'] = (-3, -5, 0)
BACK = arms(m.fight(1, .10, .55, 16, 1, (0, -.35)), A(-.62, -.50, 1.34), (-.03, -.03, 1), (1, -.3, 0), A(.45, -.74, 1.60), (-.50, .25, 1), (-.75, .75, .1), lpole=(1, .3, -.8))
K = lift_cape(m.blink({}, 34, 62, shut=.2), [(0, 0), (7, 7), (14, 15), (52, 15), (64, 8), (ATT, 0)])
SW, SH = 1.75, 2.05
rise = lambda f0: [(f0, 0, 0), (f0 + 1, .05, 0), (f0 + 5, 1.06, 0), (f0 + 7, 1, 0), (HIT - 1, 1, 0), (HIT, 1.03, 4)]
walls = []
for i, f0 in enumerate((14, 18, 22, 25)):                                   # the walls rise one after the other as the cane goes round
    walls.append(rise(f0) + [*([(HIT + 4, 1, 52, .75, .35), (HIT + 9, .98, 100, 1.35, .30), (HIT + 14, .8, 140, 1.7, .05), (HIT + 17, 0, 150, 1.8, 0)] if i != 2 else [(HIT + 4, .80, 24, .15, .75), (HIT + 8, .45, 60, .20, 1.35), (HIT + 12, 0, 90, .25, 1.7)])])     # the one next to him flies up
box(K, TG, (SW, SH), walls, [(27, 0, .9, -60), (28, .3, .9, -60), (32, 1.02, .25, -12), (34, 1, 0, 0), (HIT - 1, 1, 0, 0), (HIT, 1.02, .05, 0), (HIT + 6, .95, 1.45, 120), (HIT + 13, .75, 1.75, 250), (HIT + 17, 0, 1.6, 300)])
TP = TG + UP * .06
path = {14: (-.5, -.5), 18: (.5, -.5), 22: (.5, .5), 25: (-.5, .5), 28: (-.5, -.5)}
for i, (f, (x, y)) in enumerate(path.items()):                              # a spark runs round the floor of the box, where the ruby points
    K.setdefault(f, {})['fx_tip'] = dict(scale=1.25, loc=tuple(TP + A(x * SW, -y * SW * -1, 0) - BX), rot=(0, 0, 0))
K.setdefault(11, {})['fx_tip'] = dict(scale=.001, loc=tuple(TP + A(-.5 * SW, -.5 * SW, 0) - BX))
K.setdefault(30, {})['fx_tip'] = dict(scale=.001, loc=tuple(TP + A(-.5 * SW, -.5 * SW, .4) - BX))
hand = lambda p: np.array(m._D(p, 'hand.L') @ Vector(m.grip[1][0]))
hs = hand(SNAPD) + A(0, -.10, .14)
show(K, 'fx_snap', (SNAP - 1, .2, tuple(hs - BX)), (SNAP + 1, 1.15, tuple(hs - BX)), (SNAP + 4, 1.0, tuple(hs - BX), (0, 20, 0)), (SNAP + 7, 0, tuple(hs - BX), (0, 30, 0)))
MID = TG + UP * SH * .48
show(K, 'fx_star', (HIT - 1, .2, tuple(MID - BX)), (HIT + 2, 1.35, tuple(MID - BX), (0, 0, 10)), (HIT + 6, 1.15, tuple(MID - BX), (0, 0, 22)), (HIT + 11, 0, tuple(MID - BX), (0, 0, 30)))
show(K, 'fx_ring0', (HIT, .3, tuple(TG - BX)), (HIT + 7, 1.7, tuple(TG - BX)), (HIT + 12, 2.1, tuple(TG - BX)), (HIT + 15, 0, tuple(TG - BX)))
show(K, 'fx_ring1', (HIT + 2, .3, tuple(MID - BX), (24, 0, 0)), (HIT + 8, 1.35, tuple(MID - BX), (24, 0, 0)), (HIT + 12, 1.6, tuple(MID - BX), (24, 0, 0)), (HIT + 15, 0, tuple(MID - BX), (24, 0, 0)))


def fly(K, f0, c, far, up, T=22, size=1.0, bits=None):
    """The scraps burst out of c, slow down in the air and fall."""
    for i, b in enumerate(SCRAP):
        a = 2.39996 * i + .4
        r = far * (.55 + .45 * ((i * .618) % 1))
        h_ = up * (.45 + .55 * ((i * .382 + .3) % 1))
        rows = []
        for j, k in enumerate((0, .16, .36, .60, .84, 1)):
            q = 1 - (1 - k) ** 2.2
            z = h_ * (2.3 * k - 2.6 * k * k)
            rows.append((f0 + int(round(T * k)), (.25, 1.15, 1.2, 1.1, .9, 0)[j] * size, tuple(np.asarray(c) - BX + A(cos(a) * r * q, sin(a) * r * q, max(z, -c[2] + .08))), (140 * k + 30 * i, 110 * k, 130 * k)))
        show(K, b, *rows)


fly(K, HIT, MID, 2.1, 1.5)
m.play('attack', ATT, {8: LIFTC, 14: DRAW1, 21: DRAW2, 27: DRAW3, 33: CALM, SNAP - 1: CALM, SNAP: SNAPD, 52: SNAPD, 64: BACK}, K, hit=HIT)

# ---- defend: he strikes the ground with the cane; the foil closes round him and is tied over his hat
DEF, GA, GB, BLOW = 68, 14, 48, 31
RAISE = arms(m.stand(1, 4, .9, -4), A(-.52, -.48, 1.62), (-.02, -.05, 1), (1, -.3, 0), A(.46, -.50, 1.58), (-.50, .25, 1), (-.75, .75, .1), lpole=(1, .3, -.8))
WRAP = arms(m.stand(1, 2, .8, 0), A(-.36, -.58, HAND - .02), (.03, -.03, 1), (1, -.1, 0), A(.22, -.56, 1.52), (-.9, -.1, .45), (.1, 1, .1), lpole=(1, .2, -.8))
WRAP['hips']['loc'] = (.08 * U, 0, -.09 * U); WRAP['head'] = (5, 0, 0)
PUSH = arms(m.stand(1, 2, .8, 0, at=(0, .12)), A(-.36, -.54, HAND - .04), (.03, -.03, 1), (1, -.1, 0), A(.22, -.52, 1.48), (-.9, -.1, .45), (.1, 1, .1), lpole=(1, .2, -.8))
PUSH['hips']['loc'] = (.08 * U, .12 * U, -.17 * U); PUSH['head'] = (12, 0, 0); PUSH['chest'] = (8, 4, 3)
K = m.blink({}, 29, 58, shut=.35)
for h, b in enumerate(SHELLS):
    s_ = 1 if h == 0 else -1
    show(K, b, (GA - 6, (.35, .10, .5), (0, .25, 0), (0, 0, s_ * 95)), (GA - 1, (.92, .85, .95), (0, .05, 0), (0, 0, s_ * 34)), (GA + 3, (1.03, 1.04, 1.03), (0, 0, 0), (0, 0, -s_ * 3)), (GA + 6, 1, (0, 0, 0), (0, 0, 0)),
         (BLOW - 1, 1), (BLOW + 1, (1.09, .955, 1.09), (0, .05, 0), (0, 0, 0)), (BLOW + 5, (.97, 1.03, .97), (0, .03, 0), (0, 0, 0)), (BLOW + 9, 1, (0, 0, 0), (0, 0, 0)), (GB, 1, (0, 0, 0), (0, 0, 0)), (GB + 5, (1.02, .75, 1.05), (0, .10, 0), (0, 0, s_ * 60)), (GB + 9, .001, (0, .25, 0), (0, 0, s_ * 100)))
show(K, 'fx_knot', (GA + 1, .2, (0, 0, .5)), (GA + 5, 1.15, (0, 0, 0)), (GA + 8, 1, (0, 0, 0)), (BLOW - 1, 1), (BLOW + 1, 1.12, (0, .05, -.13)), (BLOW + 5, .97, (0, .03, .09)), (BLOW + 9, 1, (0, 0, 0)), (GB - 1, 1, (0, 0, 0)), (GB + 3, 1.2, (0, 0, .35), (0, 0, 60)), (GB + 6, 0, (0, 0, .6), (0, 0, 90)))
show(K, 'fx_ring0', (9, .2, (0, 0, 0)), (14, 1.35, (0, 0, 0)), (18, 1.6, (0, 0, 0)), (21, 0, (0, 0, 0)))
HP = A(0, -1.10, 1.35)
show(K, 'fx_star', (BLOW - 1, .15, tuple(HP - BX)), (BLOW + 1, .62, tuple(HP - BX)), (BLOW + 4, .55, tuple(HP - BX), (0, 0, 20)), (BLOW + 8, 0, tuple(HP - BX), (0, 0, 30)))
show(K, 'fx_ring1', (BLOW, .2, tuple(HP - BX), (90, 0, 0)), (BLOW + 6, .95, tuple(HP - BX), (90, 0, 0)), (BLOW + 10, 1.15, tuple(HP - BX), (90, 0, 0)), (BLOW + 12, 0, tuple(HP - BX), (90, 0, 0)))
m.play('defend', DEF, {6: RAISE, 10: WRAP, BLOW - 1: WRAP, BLOW + 2: PUSH, BLOW + 10: WRAP, GB: WRAP}, K, guard=(GA, GB))

# ---- summon: a gilded box stands on the card. The lid flies up, the walls fall open like petals, and he rises out of a bow
SUM = 64
BOW = arms(m.fight(1, 1.15, .62, 6, 34, (0, .10)), A(-.44, -.36, .92), (-.10, -.20, 1), (1, -.2, 0), A(.10, -.62, .88), (-.9, -.2, .4), (.2, 1, .1), lpole=(1, .3, -.6))
BOW['head'] = (20, 0, 0)
GREET = arms(m.stand(1, 4, 1.0, 4), A(-.60, -.42, 1.42), (-.04, -.06, 1), (1, -.3, 0), A(.62, -.60, 1.80), (-.35, .35, 1), (-.60, -.75, .2), lpole=(1, .4, -.7))
GREET['chest'] = (-6, 5, 4); GREET['head'] = (-12, 0, 4)
SETD = arms(m.stand(1, 8, 1.0, -8), *CANE, A(.46, -.62, 1.62), (-.50, .25, 1), (-.75, .75, .1), lpole=(1, .3, -.8))
SETD['hips']['loc'] = (.11 * U, 0, -.09 * U)
K = {}
for f, v in ((0, .15), (20, .15), (27, 1.25), (34, 1), (SUM, 1)):
    K.setdefault(f, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
SW, SH = 1.55, 2.30
lift_cape(K, [(0, 9), (18, 9), (32, 0), (SUM, 0)])
walls = [[(0, 1, 0), (6, 1, 0), (9, .96, -2), (12, 1.03, 2), (15, 1, 0), (18 + i, 1, 0), (26 + i, 1, 88), (29 + i, 1, 80), (32 + i, 1, 90), (44, 1, 90), (52, .02, 90), (54, 0, 90)] for i in range(4)]
box(K, A(0, 0, .02), (SW, SH), walls, [(0, 1, 0, 0), (6, 1, 0, 0), (9, 1, -.05, 0), (12, 1, .10, 6), (15, 1, 0, 0), (24, 1, 1.35, 100), (32, .85, 1.75, 220), (38, 0, 1.6, 300)])
fly(K, 17, A(0, 0, 1.55), 1.9, 1.7, 26, .95)
show(K, 'fx_ring0', (17, .3, (0, 0, 0)), (24, 1.5, (0, 0, 0)), (29, 1.9, (0, 0, 0)), (32, 0, (0, 0, 0)))
show(K, 'fx_ring1', (48, .2, (-.60, -.42, 0)), (54, .8, (-.60, -.42, 0)), (58, 1.0, (-.60, -.42, 0)), (60, 0, (-.60, -.42, 0)))
m.play('summon', SUM, {0: BOW, 18: BOW, 32: GREET, 40: GREET, 49: SETD, SUM: READY}, K)


def card():
    """He looks down at the one who holds the card; over his open palm stands a little box of light, its lid just lifting."""
    p = arms(m.fight(1, .10, .66, 26, -2), A(-.70, -.36, 1.335), (-.22, -.10, 1), (1, -.3, 0), A(.86, -.66, 1.50), (.75, .65, .10), (.05, -.10, 1), pole=(-1, .3, -.4), lpole=(.7, .5, -.9))
    p['head'] = (3, 4, -2)
    K = {}
    q = hand(p) + A(.03, -.04, .13)
    w = .33
    box(K, q, (w, w), [[(0, 1, a), (4, 1, a), (8, 1, a)] for a in (16, 13, 16, 13)], [(f, 1, .20, 24) for f in (0, 4, 8)])
    for f in (0, 4, 8):
        K[f]['fx_star'] = dict(scale=.16, loc=tuple(q + UP * w * .80 - BX), rot=(0, 0, 15))
        K[f]['fx_ring0'] = dict(scale=.92, loc=(.05, 0, 0))
        for i, (x, y, z, r_) in enumerate(((.72, -.70, 2.34, 20), (1.18, -.62, 2.16, 60), (.62, -.80, 1.98, 110), (1.24, -.70, 1.80, 40), (1.06, -.72, 2.42, 80), (1.32, -.52, 2.30, 150), (.62, -.62, 2.44, 200))):
            K[f][SCRAP[i]] = dict(scale=(.72, .65, .80)[i % 3], loc=tuple(A(x, y, z) - BX), rot=(r_, r_ * .7, r_ * 1.3))
        for nm, y in (('capeL', -10), ('capeM', -6), ('capeR', -2)):
            for i in range(4):
                K[f][f'{nm}{i + 1}'] = (9 + 2 * i, y, 0)
    m.play('card', 8, {0: p, 4: p, 8: p}, K, soft=[])


m.card_pose = card

# ---------------------------------------------------------------- leave out what can never be seen
def lighten(rays=22):
    """Rigid parts of one bone hide each other for good: drop the faces that are closed in on every side, and thin the densest pieces."""
    from mathutils.bvhtree import BVHTree
    m._dress()
    for f in m._forms:
        f._dress()
    m._forms.clear(); m._dress = lambda: None
    count = lambda: sum(len(q) - 2 for g in m.parts for q in g.f)
    k = np.arange(rays) + .5
    ph, th_ = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([cos(th_) * sin(ph), sin(th_) * sin(ph), cos(ph)], 1)]
    n0, groups = count(), {}
    for g in m.parts:
        if g.fx:
            continue
        if g.w[0] == 'map' and max(v.max() for v in g.w[1].values()) > .985 and max(np.ptp(v) for v in g.w[1].values()) < .02:
            g.w = ('rigid', [max(g.w[1], key=lambda q: g.w[1][q].max())], 0)
        if g.w[0] == 'rigid':
            groups.setdefault(g.w[1][0], []).append(g)
    def thin(g, n):
        """Fewer triangles for a soft part, its weights carried over from the nearest old points."""
        if sum(len(q) - 2 for q in g.f) <= n:
            return
        if g.w[0] == 'map':
            v0, w0_ = g.v.copy(), g.w[1]
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            g.decimate(n)
            near = [kd.find_n(p, 3) for p in g.v]
            ix = np.array([[x[1] for x in q] for q in near]); ds = np.array([[1 / (x[2] + 1e-5) for x in q] for q in near]); ds /= ds.sum(1, keepdims=True)
            g.w = ('map', {b: (np.asarray(v)[ix] * ds).sum(1) for b, v in w0_.items()}, 0)
        else:
            g.decimate(n)

    dense = lambda g: sum(len(q) - 2 for q in g.f)
    for g in m.parts:
        if g.fx or getattr(g, 'keep', False):
            continue
        c_ = dense(g)
        if g.mat == 'skin' and c_ > 4000:                                   # the undersuit hardly shows
            thin(g, 2600)
        elif g.mat == 'skin' and c_ > 2000 and g.w[0] == 'skin':
            thin(g, 1700)
        elif g.mat == 'gem' and c_ > 4000 and set(g.w[1]) == {'head'}:
            thin(g, 4200)
        elif g.mat in ('gem', 'bone', 'cloth') and c_ > 1500 and g.w[0] == 'map' and not any('cape' in b for b in g.w[1]):
            thin(g, int(c_ * .66))
        elif g.mat == 'metal' and c_ > 500 and g.w[0] == 'map' and not any('cape' in b for b in g.w[1]):
            thin(g, int(c_ * .60))
    for gs_ in groups.values():
        v, f, n = [], [], 0
        for g in gs_:
            v.append(g.v); f += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
        tr = BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)
        for g in gs_:
            keep = []
            for q in g.f:
                p = g.v[list(q)]; c = p.mean(0)
                nn_ = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l = np.linalg.norm(nn_)
                if l < 1e-13:
                    continue
                nn_ = Vector(nn_ / l)
                if not all(tr.ray_cast(Vector(x) + nn_ * .0012, d, 4)[0] is not None for x in (c, *(c + (p - c) * .8)) for d in dirs if d.dot(nn_) > .08):
                    keep.append(q)
            if 0 < len(keep) < len(g.f):
                ids = sorted({i for q in keep for i in q}); mp_ = {i: j for j, i in enumerate(ids)}
                p0_ = g._p0()[ids]
                g.v, g.col, g.f = g.v[ids], g.col[ids], [tuple(mp_[i] for i in q) for q in keep]
                g.p0 = p0_
    print('  hidden triangles left out:', n0 - count())
    if '--count' in sys.argv:
        by = {}
        for g in m.parts:
            k_ = (g.mat, list(g.w[1])[0] if g.w[0] == 'rigid' else '*' + list(g.w[1])[0]); by[k_] = by.get(k_, 0) + sum(len(q) - 2 for q in g.f)
        print('   ', sorted(((v, k_) for k_, v in by.items()), reverse=True)[:22])
        for g in sorted(m.parts, key=lambda g: -len(g.f))[:28]:
            print('   ', sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[:3], np.round(g.v.mean(0), 2))
        fx_ = {}
        for g in m.parts:
            if g.fx:
                fx_[g.w[1][0]] = fx_.get(g.w[1][0], 0) + dense(g)
        print('    fx', sum(fx_.values()), fx_)
        for mt in ('gem', 'metal', 'bone', 'cloth', 'skin'):
            print('   ', mt, sum(len(q) - 2 for g in m.parts if g.mat == mt for q in g.f))


if '--draft' not in sys.argv or '--count' in sys.argv or 'LIGHT' in os.environ:
    lighten()


if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=12, pitch=-4, zoom=1.22, shift=(.0, -.01)), ao_tint='#5a1c34', ao=0 if '--draft' in sys.argv else .5, soft=1)

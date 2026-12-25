"""Verdantis, Verdict of the Old Forest: Rosabriar and Sylvagrand in one body. A tall queen in leaf armour over polished bark, a closed bud for a face,
antlers in blossom, a bow grown from one branch, and a great train of leaves whose ribs are living roots. The train is her garden wall as well:
it rises round her as the cup of a flower when she guards, and she steps out of it, closed like a bud, when she comes.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('verdantis', 'Verdantis, Verdict of the Old Forest', H=3.12, heads=8.0, build='f', attribute='EARTH', type='Plant', deck='Garden', role='fusion', level=7, atk=2900, defense=2800,
          range='ranged', accent='#ffc83a',
          lore='When the last knight of the garden laid her sword against the last tree, neither of them fell. What rose in their place has not yet decided whether the kingdoms may stay.')
U = m.U
m.budget = 120000
G0, G1, G2, G3 = '#0d4124', '#21813b', '#5fbd4b', '#d6f59c'                # leaves, dark to light
B0, B1, B2 = '#557a3d', '#a3c67c', '#eaf4cb'                             # polished bark
PK0, PK1, PK2 = '#a42a58', '#f07fa4', '#ffe3ea'                          # blossom
HAIR = ('#4d160c', '#a23a1c', '#f2935a')
LIGHT = '#ffd45a'
SUIT = '#2c5a3a'
BK = [(0, B0), (.5, B1), (1, B2)]
LF = [(0, G0), (.55, G1), (1, G2)]
SIDES = ((1, '.L'), (-1, '.R'))


# ---------------------------------------------------------------- small helpers
def mapped(g, w):
    """Weights by hand: {bone: array}."""
    t = sum(w.values())
    g.w = ('map', {b: v / t for b, v in w.items() if np.max(v) > 1e-3}, 0)
    return g


def thin(g, share):
    """Fewer triangles; the weights are taken over from the nearest old points."""
    old, w = g.v.copy(), g.w
    n = sum(len(q) - 2 for q in g.f)
    g.decimate(max(24, int(n * share)))
    if w and w[0] == 'map' and len(g.v) != len(old):
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        I = [kd.find_n(v, 3) for v in g.v]
        J = np.array([[k for _, k, _ in q] for q in I]); D = 1 / (np.array([[d for *_, d in q] for q in I]) + 1e-5)
        D /= D.sum(1, keepdims=True)
        w = ('map', {b: (np.asarray(a)[J] * D).sum(1) for b, a in w[1].items()}, 0)
    g.w = w
    return g


def blade(o, d, nr, L, W, bend=0, cup=-.2, curl=0, cols=LF, thick=.022, n=13, sides=14, rim=GOLD, wide=.42, pointed=.85, base=.5, crest=.012, rimw=.10, under=G0, mid=G3):
    """A leaf plate with a gold edge and a light midrib."""
    return tone(petal(o, d, nr, L, W, bend, bud(n, pointed, base, wide), thick * U, cup, sides, curl, crest * U), cols, under, rim, rimw, mid, .05).use('bone')


def edged(g, bone, r=.011, sides=16):
    """A leaf plate with a real rolled edge of gold instead of a painted one."""
    m.add(g, bone)
    n = (len(g.v) - 2) // sides
    R_ = g.v[:n * sides].reshape(n, sides, 3)
    P = np.vstack([R_[:, 0], R_[-1:].mean(1), R_[::-1, sides // 2]])
    N = np.vstack([R_[:, 1] - R_[:, -1], (R_[-1:, sides // 4] - R_[-1:, -sides // 4]), (R_[:, sides // 2 - 1] - R_[:, sides // 2 + 1])[::-1]])
    k = np.linspace(0, 1, len(P))
    m.add(cord(P, N, r * U * np.minimum(1, .4 + 6 * np.minimum(k, 1 - k)), 1, False, None, GOLD, 6), bone)


def blossom(R, n=5, tilt=24, cols=(PK0, PK1, PK2), seed=0, rows=1):
    """An open blossom that looks along +Z, with a gold heart."""
    out = []
    for r in range(rows):
        for i in range(n):
            a = 2 * pi * (i + .5 * r) / n + seed
            o = A(cos(a), sin(a), 0)
            e = math.radians(tilt + 26 * r)
            d, nr = o * cos(e) + UP * sin(e), o * sin(e) - UP * cos(e)
            g = petal(o * R * .10, d, nr, R * (1 - .18 * r), R * .98, -14, bud(6 + 4 * (R > .099), .10, .30, .60), R * .06, -.30, 6 + 6 * (R > .099), 26)
            g.col[:, :3] = ramp([(0, cols[0]), (.28, cols[1]), (1, cols[2])], g.t)
            out.append(g)
    out.append(ball((R * .20, R * .20, R * .16), 10, 6).move(0, 0, R * .10).paint(LIGHT))
    return many(out).use('cloth')


# ---------------------------------------------------------------- body: undersuit, bark, leaves
m.hands(left=232, right=70)
m.suit(SUIT, lines=False)

# ---- trunk: a breastplate of polished bark; two great leaves grow over it from the waist and leave the heart free
bust = lambda c: 130.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
almond = lambda c: (np.sqrt((c.x / 3.7) ** 2 + ((c.z - 119.0) / 7.2) ** 2) - 1) * 3.6        # the opening over the heart
m.shell(lambda c: lo(4.2 - almond(c), bust(c), -c.y), .020, lambda c: ramp(BK, (c.z - 106) / 22), None, mat='bone', relax=8)
leafy = lambda c: lo(bust(c), c.z - 98, hi(almond(c) - 1.4, c.y * 2.0), c.trunk + 1)
m.shell(leafy, .052, lambda c: ramp(LF, (c.z - 98) / 34 + .15 * (c.ax < 9)), GOLD, mat='bone', relax=14)
# each leaf has its midrib and a few long veins; the two meet under the heart
m.draw([(0, 109.8), (0, 106), (0, 100)], off=.060, r=.013)
m.draw([(3.2, 100.5), (6.2, 108), (8.0, 116), (8.4, 124), (7.0, 128.6)], off=.050, r=.012, col=G3, mat='bone', mirror=True)
# the back: a spine of polished bark between two leaves
m.draw([(0, 129), (0, 118), (0, 108), (0, 100)], off=.060, r=.034, col=B1, mat='bone', back=True)
for z_ in (104, 114):
    m.draw([(.6, z_), (4.5, z_ + 1.8), (8.6, z_ + 6.0)], off=.050, r=.011, col=G2, mat='bone', back=True, mirror=True)

# ---- arms: bark over the upper arm, a long leaf bracer
m.shell(lambda c: lo((c.up - .30) * 29, (.88 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp(BK, 1 - c.up), GOLD, mat='bone', relax=6)
m.shell(lambda c: lo((c.fo - .10) * 24, (1.0 - c.fo) * 24, c.arm), .034, lambda c: ramp(LF, 1.1 - c.fo), GOLD, mat='bone', relax=6, lift=lambda c: .050 * smoothstep(c.fo, .55, .12))
# ---- legs: long bark greaves with a leaf at the knee
m.shell(lambda c: lo((c.th - .30) * 40, (.86 - c.th) * 40, c.leg + 3), .030, lambda c: ramp(LF, 1.1 - c.th), GOLD, mat='bone', relax=6)
m.shoes('#2b6b3c', '#16301f', shaft=None, trim=GOLD)
m.shell(lambda c: lo((c.sh + .02) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 3, (1.0 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, G0), (.6, G1), (1, G2)], 1.05 - c.sh), GOLD, mat='bone', relax=6)
for q_, n_ in SIDES:
    o = m.limb('shin' + n_, np.array([.20]), np.array([0.]), np.array([.085 * U]))[0]
    edged(blade(o - UP * .26 * U, UP, FRONT, .96 * U, .50 * U, -8, -.28, cols=BK, under=B0, mid=None, rim=None, n=14, sides=16, base=.16), 'shin' + n_)
    an, to = m.P['ankle'] * [q_, 1, 1], m.P['toe'] * [q_, 1, 1]
    fd = unit((to - an) * [1, 1, 0])
    edged(blade(an + UP * .13 * U + fd * .06 * U, unit(fd - UP * .46), unit(UP + fd * .46), .74 * U, .36 * U, -14, -.40, cols=[(0, G1), (1, G2)], n=11, sides=12, rim=None), 'foot' + n_, .009, 12)

# ---- the heart: gold light behind the opening in the breast
hp, hn, hw = m.spot(0, 119.0)
HRT = hp + hn * .035 * U
m.bone('heart', HRT, HRT + A(0, 0, .1), 'chest')
g = ball((.125 * U, .075 * U, .250 * U), 20, 14)
g.col[:, :3] = ramp([(0, '#ff9a1e'), (.6, '#ffd45a'), (1, '#fff4c0')], smoothstep(g.v[:, 2], -.25 * U, .22 * U))
m.add(g.aim(HRT, UP, FRONT).use('glow:#ffb52e'), 'heart')

# ---- collar and shoulders
m.gorget((G0, G1), 2, high=140.6, point=3.6)
for q_, n_ in SIDES:
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .02, .01, .06) * U
    for d, nr, L, W, bend, z, x in ((A(q_ * 1, -.02, -.62), UP, 1.02, 1.00, 34, .02, -.06), (A(q_ * 1, .02, -.02), UP, 1.16, 1.16, 62, .17, -.34)):
        edged(blade(c + UP * z * U + A(q_ * x, 0, 0) * U, unit(d), nr, L * U, W * U, bend, -.34, thick=.034, n=15, sides=20, crest=.022, rim=None, wide=.44, base=.62, pointed=.62), 'upper' + n_, .014, 20)

# ---------------------------------------------------------------- the head: a closed bud
m_shape = dict(keel=.075, muzzle=.020, wide=.95, brow=.0, top=.66, jaw=.42)
import human as _h
m._forms = []
F = Form(m, _h._helm_shape(m, **m_shape), 144, 80)
EY = lambda c: 151.3 + .46 * (c.ax - 4.2)
hole = lambda c: (np.sqrt(((c.ax - 4.4) / 3.0) ** 2 + ((c.z - EY(c)) / (1.05 - .10 * (c.ax - 4.4))) ** 2) - 1) * 1.6
F.shell(lambda c: lo(hole(c), (1.5 - c.aa) * 9, c.z - 139.6), .030, lambda c: ramp(BK, .25 + (c.z - 140) / 20), GOLD, mat='bone', trim_r=.010, relax=1)      # the face of polished bark
cheek = lambda c: (c.ax - .1 - .74 * np.maximum(c.z - 141.0, 0) ** .98 + .9 * np.maximum(c.z - 153.5, 0) ** 1.2 * 0) * .8
F.shell(lambda c: lo(cheek(c), c.z - 138.6, (2.6 - c.aa) * 9, 158 - c.z), .066, lambda c: ramp(LF, (c.z - 138) / 15), GOLD, mat='bone', trim_r=.012, relax=2)                    # two sepals that close over the chin
F.shell(lambda c: lo(c.z - EY(c) - 1.75 - .34 * np.maximum(c.ax - 1.0, 0) * (c.ax < 6) + .8 * np.maximum(1.8 - c.ax, 0), hi(c.y + 9, c.z - 147)), .070, lambda c: ramp([(0, G0), (.4, G1), (1, G2)], (c.z - 145) / 23), GOLD, mat='bone', trim_r=.012, relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 24, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 12)], True)
m.add(g.paint('#0a120c').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes('#ffe07a', x=.198, z=(151.3 - 153.08) / 22.16, w=.128, h=.054, slant=.46, lift=.034)
# petals of the bud: they stand round the crown and lean together to one tip
HC = m.HC
m.add(rod(np.array([F.spot(0, z_)[0] + F.spot(0, z_)[1] * .034 * U for z_ in (141.5, 144, 146.5, 148.4)]), np.array([.006, .013, .013, .006]) * U, 8, 3).paint(GOLD).use('metal'), 'head')
for aa, L, W, e0, z_ in ((pi, 1.36, .86, .46, -.26), (2.05, 1.30, .92, .43, -.18), (-2.05, 1.30, .92, .43, -.18)):
    r_ = A(sin(aa), -cos(aa), 0)
    edged(blade(HC + r_ * e0 * U + UP * z_ * U, unit(UP + r_ * (.42 if aa else .02)), r_, L * U, W * U, 66 if aa else 50, -.34, 26, n=15, sides=16, thick=.03, base=.5, crest=.03, wide=.40, rim=None), 'head')

for q_ in (1, -1):
    hs = _h._helm_shape(m, **m_shape); p_ = hs(q_ * .78, .42)
    n_ = unit(p_ - HC)
    edged(blade(p_ + n_ * .085 * U, unit(UP - n_ * n_[2] + n_ * .12), n_, .92 * U, .50 * U, 52, -.30, 18, n=13, sides=14, thick=.03, base=.12, crest=.03, wide=.45, rim=None), 'head', sides=14)
p_, n_, _w = F.spot(0, 156.4)
edged(blade(p_ + n_ * .072 * U, unit(UP - n_ * n_[2] - FRONT * .10), n_, 1.02 * U, .50 * U, 30, -.30, 14, n=16, sides=16, thick=.03, base=.10, crest=.03, wide=.45, rim=None), 'head')      # the front one rises from the brow

# ---- antlers in blossom, each on its own bone (they grow when she comes)
ANT = []
for q_, n_ in SIDES:
    P = lambda *a: HC + A(q_ * a[0], a[1], a[2]) * U
    beam = [P(.30, -.05, .36), P(.52, .02, .62), P(.98, .16, .92), P(1.34, .20, 1.42), P(1.36, .10, 1.98), P(1.12, -.06, 2.44)]
    b = m.bone('antler' + n_, beam[0], beam[0] + A(q_ * .1, 0, .3), 'head')
    tl = spline(beam, 10)
    parts = [rod(beam, np.array([.115, .105, .092, .078, .056, .018]) * U, 12, 4)]
    at = lambda t: tl[int(t * (len(tl) - 1))]
    tines = [(.16, (.10, -.34, .22), (.10, -.52, .62), .060), (.40, (.42, .02, .10), (.76, -.02, .50), .066), (.58, (.42, .06, .18), (.66, .02, .62), .058), (.60, (-.20, .02, .34), (-.26, -.06, .78), .054), (.78, (.26, .02, .22), (.36, -.04, .56), .044)]
    tips = [(beam[-1], unit(beam[-1] - beam[-2]))]
    for t, a1, a2, r in tines:
        o = at(t)
        e1, e2 = o + A(q_ * a1[0], a1[1], a1[2]) * U, o + A(q_ * a2[0], a2[1], a2[2]) * U
        parts.append(rod([o, e1, e2], np.array([r, r * .78, .014]) * U, 9, 4))
        tips.append((e2, unit(e2 - e1)))
    for g in parts:
        g.col[:, :3] = ramp([(0, B0), (.45, B1), (1, B2)], smoothstep(np.linalg.norm(g.v - beam[0], axis=1), 0, 2.2 * U))
        m.add(g.use('bone'), b)
    for i, (p, d) in enumerate(tips):
        if i in (1,):
            continue
        s_ = (.27, 0, .25, .22, .20, .19)[i]
        look = unit(d * .4 + (A(q_ * .25, -.75, .35) if i % 2 == 0 else A(q_ * .35, .55, .75)))
        m.add(blossom(s_ * U, seed=i * 1.3).aim(p, look), b)
        for k in range(2):
            dd = unit(np.cross(look, d + A(.01, .3, 0)) * (1 if k else -1) - d * .35)
            m.add(blade(p - d * .10 * U, dd, look, .34 * U, .17 * U, 18, -.2, n=6, sides=6, thick=.014, rim=None, crest=.01), b)
    ANT.append(b)

# ---- hair: one long tail from under the bud
kn = HC + A(0, .47, -.12) * U
m.add(ring(.150 * U, .042 * U, 24, 8).aim(kn, unit(A(0, 1, -.2)), UP).paint(GOLD).use('metal'), 'head')
m._tail('tail', [kn - A(0, .05, 0) * U, kn + A(0, .28, -.10) * U, kn + A(.02, .52, -.70) * U, kn + A(.05, .56, -1.60) * U, kn + A(-.03, .62, -2.40) * U, kn + A(.03, .80, -3.05) * U], .25 * U, HAIR, 4, 7)

# ---- the ring of the fused: gold light broken into two halves behind head and shoulders
HALO = HC + A(0, .74, .22) * U
RH = 1.55 * U
for i in range(2):
    a_ = np.radians(np.linspace(-72, 72, 44)) + pi * i
    b = m.bone(f'halo{i}', HALO, HALO + A(0, 0, .3), 'chest')
    k = np.linspace(-1, 1, 44)
    P = HALO + np.stack([RH * cos(a_), 0 * a_, RH * sin(a_)], 1) + UP * (.05 if i else -.05) * U
    N = np.stack([cos(a_), 0 * a_, sin(a_)], 1)
    w_ = (1 - np.abs(k) ** 2.2)
    g = sweep(P, N, (.016 + .070 * w_) * U, (.020 + .105 * w_) * U, 0, 14)          # a crescent: broad in the middle, fine at its ends
    m.add(g.paint(GOLD).use('metal'), b)
    for y in (-1, 1):
        g = cord(P[4:-4] + A(0, y * .066, 0) * U * w_[4:-4, None], np.tile(A(0, y, 0), (36, 1)), (.012 + .040 * w_[4:-4]) * U, .7, False, None, '#ffe28a', 6, 'glow:#ffc83a')
        m.add(g, b)

# ---------------------------------------------------------------- gown: long leaves in front and at the sides, a bark belt
m.belt(100.6, .20, .095, B0, tilt=0, thick=.034, mat='bone')
for a_, z, L, W, tip in ((1.42, 100.5, 3.55, 1.02, .97), (-1.42, 100.5, 3.55, 1.02, .97), (.70, 100, 2.75, .84, .97), (-.70, 100, 2.75, .84, .97), (0, 99.5, 2.15, .60, .97)):
    m.panel(a_, z, L, W, (G0 if a_ else B0, G2 if a_ else B2), GOLD, .08 + .05 * (abs(a_) < 1) + .05 * (a_ == 0), .62 if a_ else .16, tip, inside=G1, mat='bone', thick=.034)
    m.parts.pop()                                                          # one gold edge is enough
    pn = next(p for p in m.parts[::-1] if p.mat == 'bone' and len(p.v) == 18 * 18 + 2)
    q = np.linspace(0, 1, 18)                                              # its midrib and long side veins, laid on its face
    C_, L_, R_ = (pn.v[[i * 18 + j for i in range(18)]] for j in (0, 0, 9)); top_ = pn.v[[i * 18 + 4 for i in range(18)]] * .5 + pn.v[[i * 18 + 5 for i in range(18)]] * .5
    rad = unit(A(sin(a_), -cos(a_), 0))
    W_ = {b: np.asarray(w)[[i * 18 + 4 for i in range(18)]] for b, w in pn.w[1].items()}
    face = pn.v[:18 * 18].reshape(18, 18, 3)[:, 1:9]                        # outer side, edge to edge
    lines = [(np.linspace(.05, .92, 16), np.zeros(16), .011)] + [(k + .15 * np.linspace(0, 1, 6), sg * .66 * np.linspace(0, 1, 6), .0065) for k in (.22, .40, .58) for sg in (1, -1)]
    ca = cos(np.linspace(0, 2 * pi, 18, endpoint=False))[1:9]
    for t_, u_, r_ in lines:
        P = []
        for t, u in zip(t_, u_):
            i = min(int(t * 17), 16); ff = t * 17 - i
            row = face[i] * (1 - ff) + face[i + 1] * ff
            P.append([np.interp(-u, -ca, row[:, c]) for c in range(3)])
        P = np.array(P) + rad * .002
        c = cord(P, rad, r_ * (1 - .5 * np.linspace(0, 1, len(P))), .8, False, None, GOLD if r_ > .01 else G3, 5, 'metal' if r_ > .01 else 'bone')
        tt = np.concatenate([np.repeat(t_, 5), [t_[0], t_[-1]]])
        c.w = ('map', {b: np.interp(tt, q, w) for b, w in W_.items()}, 0)
        m.add(c)
f_ = m.torso(np.zeros(1), 101.0, np.array([.155 * U]))[0]
m.add(blossom(.25 * U, 5, 26, rows=2).aim(f_, FRONT, UP), 'hips')

# ---------------------------------------------------------------- the train: seven roots, and one great leaf round each of them
NR, NB = 7, 5
X = np.linspace(-1, 1, NR)
WZ = m.torso(np.array([pi]), 100.0, np.array([0.]))[0][2]


def lay(i, extra=0.0):
    """Joints of root i as the train lies on the ground."""
    x = X[i]
    a = pi - x * 1.42                                                      # x = +1 her left
    r = A(sin(a), -cos(a), 0)
    p0 = m.torso(np.array([a]), 98.0, np.array([.05 * U]))[0]
    back = unit(r + A(0, .75, 0))
    L = 1 - .30 * abs(x) ** 1.5
    return np.array([p0, p0 * [1, 1, 0] + r * .20 + UP * WZ * .66, p0 * [1, 1, 0] + r * .42 + UP * WZ * .29, p0 * [1, 1, 0] + r * .62 + back * .16 * L + UP * .13,
                     p0 * [1, 1, 0] + r * .66 + back * .66 * L + UP * .075, p0 * [1, 1, 0] + r * .66 + back * 1.22 * L + UP * .10])


LAY = np.array([lay(i) for i in range(NR)])
ROOT = [[m.bone(f'root{i}_{k + 1}', LAY[i][k], LAY[i][k + 1], 'hips') for k in range(NB)] for i in range(NR)]      # each joint is placed by itself
HEM = .90


def along(P, v):
    """Point of a smooth curve through joints, v = 0..1 over the joints."""
    c = spline(P, 14)
    t = np.clip(v, 0, 1) * (len(c) - 1)
    return np.stack([np.interp(t, np.arange(len(c)), c[:, k]) for k in range(3)], -1)


def skin_w(u, v):
    """Weights of the train at u (0..NR-1 across) and v (0..1 along)."""
    w = {}
    f = v * NB
    i0 = np.clip(np.floor(u).astype(int), 0, NR - 2)
    r = smoothstep(u - i0)
    wb = [smoothstep(f, k - .5, k + .5) * (1 - smoothstep(f, k + .5, k + 1.5)) if 0 < k < NB - 1 else (1 - smoothstep(f, .5, 1.5)) if k == 0 else smoothstep(f, k - .5, k + .5) for k in range(NB)]
    for i in range(NR):
        h = (i0 == i) * (1 - r) + (i0 + 1 == i) * r
        for k in range(NB):
            w[ROOT[i][k]] = h * wb[k]
    h_ = 1 - smoothstep(v, .0, .10)
    w = {b: x * (1 - h_) for b, x in w.items()}
    w['hips'] = h_
    return w


CU = 10
us = np.linspace(0, NR - 1, (NR - 1) * CU + 1)
VS = np.linspace(0, 1, 27)
CRV = np.array([along(LAY[i], VS) for i in range(NR)])                      # root x row x 3


def sheet(u, v):
    """The train's middle surface: arches between the roots, a hem that runs out to a point along every root."""
    fr = u - np.floor(u)
    arch = np.sin(pi * fr) ** .8
    d_ = 1 - 2 * np.abs(fr - .5)                                           # 0 on a root, 1 half way to the next
    hem = HEM - .20 * (1 - np.sqrt(np.maximum(1 - d_ ** 2.2, 0))) - .03 * d_ ** .6
    vv = v * hem
    P = np.array([along(LAY[i], vv) for i in range(NR)])                    # NR x n x 3
    k = np.clip(u, 0, NR - 1.0001); j = k.astype(int); t = (k - j)[:, None]
    g = lambda q: P[np.clip(q, 0, NR - 1), np.arange(len(u))]
    a, b, c, d = g(j - 1), g(j), g(j + 1), g(j + 2)
    a = np.where((j == 0)[:, None], 2 * b - c, a); d = np.where((j + 2 > NR - 1)[:, None], 2 * c - b, d)
    p = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
    return p, vv, arch


UU, VV = np.meshgrid(us, VS)
P0, VR, AR_ = sheet(UU.ravel(), VV.ravel())
nu, nv = len(us), len(VS)
S = P0.reshape(nv, nu, 3)
Nn = np.cross(np.gradient(S, axis=1), np.gradient(S, axis=0)); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True) + 1e-12
if (Nn[nv // 2, nu // 2] @ A(0, 1, .4)) < 0:
    Nn = -Nn
puff = (AR_ * smoothstep(VV.ravel(), .02, .35)).reshape(nv, nu, 1)
S = S + Nn * (puff * .050 + .004)                                          # each field bulges a little between its roots
S[..., 2] = np.maximum(S[..., 2], .030)
th = .011
lines_ = np.tile(np.arange(nu), 1)
rows = [np.vstack([S[i] + Nn[i] * th, S[i][::-1] - Nn[i][::-1] * th]) for i in range(nv)]
g = rings(rows, False)
n2 = nu * 2
u2, v2 = np.tile(np.concatenate([us, us[::-1]]), nv), np.repeat(VS, n2)
out = np.tile(np.concatenate([np.ones(nu, bool), np.zeros(nu, bool)]), nv)
# close the hem
last = (nv - 1) * n2
g.f += [(last + j, last + j + 1, last + n2 - 2 - j, last + n2 - 1 - j) for j in range(nu - 1)]
mid_ = nu * (nv // 2) + nu // 2
fr = np.abs(u2 - np.round(u2)) * 2                                          # 0 on a root, 1 between two
g.col[:, :3] = ramp([(0, G2), (.35, G1), (1, G0)], np.clip(fr * .95 + .15 * (1 - v2), 0, 1))
g.tint(G2, smoothstep(v2, .72, 1.0) * .55 * out)
lin = ramp([(0, PK0), (.55, PK1), (1, PK2)], np.clip(v2 * 1.1 - .20 * (1 - fr), 0, 1))
g.col[~out, :3] = lin[~out]
VRr = VR.reshape(nv, nu)
vr2 = np.concatenate([np.concatenate([VRr[i], VRr[i][::-1]]) for i in range(nv)])
f0 = g.f[(nv // 2) * n2 + nu // 2]
nrm = np.cross(g.v[f0[1]] - g.v[f0[0]], g.v[f0[2]] - g.v[f0[0]])
if nrm @ Nn[nv // 2, nu // 2] < 0:
    g.f = [q[::-1] for q in g.f]
m.add(mapped(g.use('cloth'), skin_w(u2, vr2)))


def on_train(u, v, h=.0):
    """Points on the outer side of the train; v runs to the hem."""
    iu, iv = np.asarray(u, float) * CU, np.asarray(v, float) * (nv - 1)
    a, b = np.clip(iu.astype(int), 0, nu - 2), np.clip(iv.astype(int), 0, nv - 2)
    s_, t_ = (iu - a)[:, None], (iv - b)[:, None]
    B_ = lambda Q: (Q[b, a] * (1 - s_) + Q[b, a + 1] * s_) * (1 - t_) + (Q[b + 1, a] * (1 - s_) + Q[b + 1, a + 1] * s_) * t_
    N_ = B_(Nn); N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
    return B_(S) + N_ * (th + h), N_, B_(VRr[..., None])[:, 0]


def train_cord(u, v, r, col, mat='metal', h=.0, sides=6, closed=False):
    p, n, vr = on_train(u, v, h)
    c = cord(p, n, r, .8, False, None, col, sides, mat)
    uu, vv = np.concatenate([np.repeat(u, sides), [u[0], u[-1]]]), np.concatenate([np.repeat(vr, sides), [vr[0], vr[-1]]])
    m.add(mapped(c, skin_w(uu, vv)))


train_cord(us, np.ones(nu), .014, GOLD)
for e in (0, NR - 1.0):
    train_cord(np.full(24, e), np.linspace(.02, 1, 24), .014, GOLD)
for i in range(NR):                                                       # side veins, long and even
    for k in range(5):
        for s_ in (1, -1):
            t = np.linspace(0, 1, 8)
            u = i + s_ * .44 * t ** .9
            if u.min() < 0 or u.max() > NR - 1:
                continue
            v = .28 + .125 * k + .17 * t
            train_cord(u, np.minimum(v, .97), .0085 * (1 - .75 * t) + .0015, G3, 'bone', -.002, 4)
RT = np.linspace(0, 1, 28)
for i in range(NR):                                                       # the roots themselves
    P = along(LAY[i], RT)
    sw = np.array([Nn[min(int(x / HEM * (nv - 1)), nv - 1), i * CU] for x in RT])
    P = P + sw * .035
    # the end rolls up into a small coil
    e, d = P[-1], unit((P[-1] - P[-3]) * [1, 1, 0])
    c = np.linspace(0, 1, 15)[1:]
    R0 = .115
    an = c * 1.5 * pi
    P = np.vstack([P, e + np.outer(R0 * (1 - .45 * c) * sin(an), d) + np.outer(R0 - R0 * (1 - .45 * c) * cos(an), UP)])
    q = np.linspace(0, 1, len(P))
    r_ = .030 + .042 * sin(pi * np.clip(q * 1.15 + .12, 0, 1)) ** 1.2
    r_ = r_ * np.clip((1 - q) * 5 + .25, 0, 1) * (.35 + .65 * smoothstep(q, 0, .14))
    P[:, 2] = np.maximum(P[:, 2], r_ + .004)
    g = tube(P, r_, 10, 1, sharp=180)
    rw = np.concatenate([[0] * 3, np.arange(len(P)), [len(P) - 1] * 3])
    rr = np.repeat(rw, 10)[:len(g.v)]
    rr = np.concatenate([rr, [0, len(P) - 1]])[:len(g.v)]
    vq = np.concatenate([RT, np.ones(14)])[rr]
    g.col[:, :3] = ramp([(0, B0), (.5, B1), (1, B2)], q[rr])
    m.add(mapped(g.use('bone'), skin_w(np.full(len(g.v), float(i)), vq)))

# ---------------------------------------------------------------- the bow: one branch
_g, _a, _p = m.grip[1]
fw = unit(np.cross(_a, _p)); fw = fw if fw @ (m.P['palm'] - m.P['wrist']) > 0 else -fw
_fv = m.V[list(set().union(*[m.sets[i] for q in _h._FING[1][1:] for i in q]))]          # the closed fingers; the bow runs through their middle
GB = _fv.mean(0) + _p * .0
GB = _g + fw * ((GB - _g) @ fw) + _p * ((GB - _g) @ _p)
m.grip[1] = (GB, _a, _p)
B = lambda f, u, s=0.0: GB + fw * f + _a * u + _p * s
m.bone('bow', B(0, 0), B(0, .2), 'hand.L')
UPL = [(.0, 0), (.045, .20), (.020, .50), (-.12, .90), (-.27, 1.24), (-.27, 1.46), (-.14, 1.60)]
DNL = [(.0, 0), (.045, -.20), (.020, -.46), (-.11, -.80), (-.25, -1.08), (-.25, -1.27), (-.13, -1.38)]
TU, TD = B(-.27, 1.27), B(-.25, -1.10)
NOCK = (TU + TD) / 2
for nm, L_, tip in (('U', UPL, TU), ('D', DNL, TD)):
    m.bone('bow' + nm, B(*L_[1]), B(*L_[3]), 'bow'); m.bone('bow' + nm + '2', B(*L_[3]), B(*L_[5]), 'bow' + nm)
    m.bone('str' + nm, tip, NOCK, 'bow' + nm + '2')
    P = np.array([B(*q) for q in L_])
    C = spline(P, 7)
    q = np.linspace(0, 1, len(C))
    r_ = np.interp(q, [0, .12, .3, .55, .8, .93, 1], [.034, .046, .056, .050, .036, .026, .010])
    g = tube(C, np.stack([r_ * .82, r_], 1), 12, 1, up=_a, sharp=180, cap='round')
    kd = np.linalg.norm(g.v[:, None] - C[None], axis=2).argmin(1) / (len(C) - 1)
    g.col[:, :3] = ramp([(0, B0), (.35, B0), (.7, B1), (1, B2)], kd)
    w1, w2 = smoothstep(kd, .14, .34), smoothstep(kd, .48, .68)
    m.add(mapped(g.use('bone'), {'bow': 1 - w1, 'bow' + nm: w1 * (1 - w2), 'bow' + nm + '2': w1 * w2}))
    s_ = 1 if nm == 'U' else -1
    h = np.linspace(0, 1, 40)                                              # a line of light winds up the limb
    idx = (.18 + .62 * h) * (len(C) - 1)
    cc = np.stack([np.interp(idx, np.arange(len(C)), C[:, k]) for k in range(3)], 1)
    T = unit_rows = np.gradient(cc, axis=0); T = T / np.linalg.norm(T, axis=1, keepdims=True)
    s1 = np.tile(_p, (40, 1)); s2 = np.cross(T, s1)
    rr = np.interp(idx, np.arange(len(C)), r_)
    N = s1 * cos(h * 9)[:, None] * .82 + s2 * sin(h * 9)[:, None]
    c = cord(cc + N * rr[:, None], N, .011 * (1 - .5 * h), .8, False, None, '#ffe28a', 6, 'glow:#ffc83a')
    kk = np.concatenate([np.repeat(.18 + .62 * h, 6), [.18, .80]])
    w1, w2 = smoothstep(kk, .14, .34), smoothstep(kk, .48, .68)
    m.add(mapped(c, {'bow': 1 - w1, 'bow' + nm: w1 * (1 - w2), 'bow' + nm + '2': w1 * w2}))
    for f, u, dr, L, bn in ((.045, .24, (.7, .9), .30, 'bow'), (.035, .42, (.8, .5), .26, 'bow' + nm), (-.13, .92, (.9, .5), .28, 'bow' + nm + '2'), (-.27, 1.36, (.8, .7), .22, 'bow' + nm + '2')):
        u *= s_ * (1 if s_ > 0 else .86)
        m.add(blade(B(f, u), fw * dr[0] + _a * dr[1] * s_, _p if s_ > 0 else -_p, L, L * .42, 14, -.2, n=9, sides=10, thick=.03, crest=.016), bn)
    m.add(ring(.052, .016, 20, 8).aim(B(.045, .19 * s_), _a, fw).paint(GOLD).use('metal'), 'bow')
    m.add(rod([tip, tip * .5 + NOCK * .5, NOCK], .0085, 6, 1).paint('#fff0b0').use('glow:#ffd45a'), 'str' + nm)
m.add(rod([B(.043, -.19), B(.022, -.09), B(.0, 0), B(.022, .09), B(.043, .19)], [.060, .058, .056, .058, .060], 14, 4).paint('#6b3b22').use('skin'), 'bow')
m.add(blossom(.105, 5, 26, rows=2).aim(B(.055, .62, .0), unit(fw * .9 + _a * .2)), 'bowU')


# ---------------------------------------------------------------- moves
def V3(p, d):
    return Vector(tuple(p)), Vector(tuple(d))


def fingers():
    """Where the right hand holds a string: between its curled fingers (rest place, moves with hand.R)."""
    g_, a_, p_ = m.grip[-1]
    return g_ + p_ * .02 * U


FNG = fingers()
WAVE = [0.0]
CUP_R = [None, .50, .86, 1.17, 1.15, .94]
CUP_Z = [None, .86, .20, .84, 1.72, 2.46]


def cup(i, close=0.0, turn=0.0):
    """Joints of root i when the train stands up round her as the cup of a flower."""
    b_ = pi - X[i] * pi * .975 + turn
    r = A(sin(b_), -cos(b_), 0)
    out = [LAY[i][0]]
    for k in range(1, 6):
        R = CUP_R[k] * (1 - close * (.0, .0, .0, .05, .30, .84)[k])
        out.append(r * R + UP * CUP_Z[k] * (1 + close * .13 * (k > 3)))
    return np.array(out)


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def train(a, f, L, up=0.0, close=0.0, turn=0.0, lift=0.0, sway=1.0, spread=0.0, cycles=1):
    """Every joint of every root goes to a true place: on the ground it stays where it lies, however the body moves."""
    hp = np.array(a.at('hips', m.bones['hips'][0])) - m.bones['hips'][0]
    JJ = []
    for i in range(NR):
        L0 = LAY[i].copy()
        s0 = np.array(a.at('hips', LAY[i][0]))
        ph = 2 * pi * (cycles * f / L) + i * .8
        side = np.cross(UP, unit((L0[5] - L0[3]) * [1, 1, 0]))
        J = L0.copy()
        for k in range(6):
            c_ = (1, .8, .55, .35, .18, .08)[k]
            J[k] = L0[k] + hp * c_ + side * sway * (0, .012, .030, .035, .05, .07)[k] * sin(ph - k * .9) + UP * lift * (0, .06, .22, .35, .50, .80)[k] * (1 + .25 * sin(ph * 2 - k))
            J[k] += side * 0 + A(X[i], 0, 0) * spread * (0, .1, .25, .4, .5, .6)[k]
        if up > 0:
            C_ = cup(i, close, turn) + hp * np.array([1, .8, .3, .1, 0, 0])[:, None]
            w = np.array([smoothstep(up * 1.6 - .12 * k, 0, 1) for k in (0, 0, 1, 2, 3, 4)])[:, None]
            arc_ = np.sin(pi * w) * (A(0, 0, .0) + unit(LAY[i][5] * [1, 1, 0]) * .25)
            J = J * (1 - w) + C_ * w + arc_
        J[0] = s0
        JJ.append(J)
    JJ = np.array(JJ)
    fr_ = lambda d, s_: Matrix([list(d), list(s_), list(np.cross(d, s_))]).transposed()

    def across(Q, i, k):                                                   # the direction of the leaf's width between two joints
        a_, b_ = max(i - 1, 0), min(i + 1, NR - 1)
        d = unit(Q[i][k + 1] - Q[i][k])
        s_ = (Q[b_][k] + Q[b_][k + 1] - Q[a_][k] - Q[a_][k + 1]) / 2
        return d, unit(s_ - d * (s_ @ d))
    for i in range(NR):
        for k in range(NB):
            W = fr_(*across(JJ, i, k)) @ fr_(*across(LAY, i, k)).transposed()
            q_ = np.linalg.norm(JJ[i][k + 1] - JJ[i][k]) / np.linalg.norm(LAY[i][k + 1] - LAY[i][k])
            a.put(ROOT[i][k], JJ[i][k], W.to_quaternion(), (1, min(max(q_, .4), 1.25 if k == NB - 1 else 3), 1))


def string(a, w, bend=1.0):
    """w = 0: the string is straight, 1: it lies in the fingers of the right hand."""
    ang = math.radians(10 * w * bend)
    axs = Vector(tuple(np.cross(_a, fw)))
    for nm, s_ in (('U', 1), ('D', -1)):
        for n in ('bow' + nm, 'bow' + nm + '2'):
            a._set(n, Quaternion(axs, -ang * s_))
    tu, td = a.at('strU', TU), a.at('strD', TD)
    rest = (tu + td) / 2
    nk = rest.lerp(a.at('hand.R', FNG), min(max(w, 0), 1))
    for nm, t0, t1 in (('U', TU, tu), ('D', TD, td)):
        r0, r1 = Vector(tuple(NOCK - t0)), nk - t1
        a.turn('str' + nm, r0.rotation_difference(r1))
        a._set('str' + nm, sc=(1, r1.length / r0.length, 1))
    return nk


def bowhand(p, at, up=(0, 0, 1), fwd=(0, -1, 0), pole=(.8, .5, -.7)):
    """The left fist holds the bow at a point, the bow's upper limb along up, its back towards fwd."""
    u, f = unit(up), np.asarray(fwd, float)
    f = unit(f - u * (f @ u))
    s_ = np.sign(np.dot(np.cross(_a, fw), _p)) or 1
    m.hold(p, 1, at, u, np.cross(u, f) * s_, pole)
    return p


def ready(t=0):
    p = m.stand(-1, 0, 1.0, 10, .62)
    bowhand(p, A(.84, -.46, 1.66 + .02 * t), (.24, .06, 1), (.65, -1, 0), (.9, .6, -.5))
    m.place(p, 'arm.R', A(-.66, -.30, 1.42 + .06 * t), (-.8, .7, 0), quat((-14, 8, 24)))
    p['head'] = (p['head'][0] + 2 * t, p['head'][1], p['head'][2] + 4 * t)
    p['chest'] = (p['chest'][0] - 2.4 * t, *p['chest'][1:])
    return p


READY = ready()
m.stance(READY)
BREATH = ready(1)
BREATH['hips']['loc'] = tuple(np.array(BREATH['hips']['loc']) + A(0, 0, -.010 * U))
IDLE = 96
KI = m.blink({}, 34, 78)
for f, s_ in ((0, 1), (24, 1.10), (48, 1), (72, 1.10), (IDLE, 1)):
    KI.setdefault(f, {})['heart'] = dict(scale=s_)
for f, z, r in ((0, 0, 0), (48, .035, 5), (IDLE, 0, 0)):
    KI.setdefault(f, {}).update(halo0=dict(loc=(0, 0, z), rot=(0, r, 0)), halo1=dict(loc=(0, 0, z), rot=(0, r, 0)))


def live_idle(a, f):
    train(a, f, IDLE, sway=1.7)
    string(a, 0)


m.play('idle', IDLE, {0: READY, 48: BREATH}, KI, live_idle, loop=True, step=4)

# ---------------------------------------------------------------- effects
O0 = A(0, 0, 1.4)                                                        # effects are modelled round this point


def fxb(n, p=O0, d=UP, L=.4):
    return m.bone(n, p, np.asarray(p, float) + unit(d) * L, 'root')


END = A(0, -6.2, 1.55)                                                    # where the arrow blossoms
AL = 1.78
fxb('fx_arrow', O0, FRONT, 1.0)                                           # nock at O0, point towards the front
m.add(rod([O0, O0 + FRONT * AL * .5, O0 + FRONT * (AL - .16)], .016, 8, 2).paint('#fff3c0').use('glow:#ffd45a'), 'fx_arrow')
for nr in (UP, A(1, 0, 0)):
    m.add(petal(O0 + FRONT * (AL - .32), FRONT, nr, .44, .17, 0, bud(10, 1, .3, .30), .030, 0, 10).paint('#ffe79a').use('glow:#ffc83a'), 'fx_arrow')
for k in range(3):
    d = A(cos(2 * pi * k / 3 + .5), 0, sin(2 * pi * k / 3 + .5))
    g = petal(O0 + FRONT * .30, unit(-FRONT + d * .45), d, .26, .10, -20, bud(7, .5, .3, .5), .010, -.2, 6)
    g.col[:, :3] = ramp([(0, PK2), (1, PK1)], g.t)
    m.add(g.use('cloth'), 'fx_arrow')
for k in range(2):                                                       # the path of the arrow: two briars of light, one metre long, stretched along the flight
    n = fxb(f'fx_path{k}', O0, FRONT, 1.0)
    q = np.linspace(0, 1, 44)
    an = 2 * pi * 2.5 * q + pi * k
    P = O0 + np.outer(q, FRONT) + (.05 + .20 * sin(pi * q) ** .8)[:, None] * np.stack([cos(an), 0 * an, sin(an)], 1)
    g = tube(P, .034 * sin(pi * np.clip(q * .94 + .03, 0, 1)) ** .7 + .002, 7, 1, sharp=180)
    m.add(g.paint('#c9f58a' if k else '#ffe28a').use('glow:' + ('#a6ea5c' if k else '#ffc83a')), n)
fxb('fx_bloom')
for cnt, tl, L, W, ph, cl in ((7, 8, 1.15, .72, 0, (PK0, PK1, PK2)), (6, 34, .95, .66, .5, (PK0, PK1, PK2)), (5, 62, .66, .50, .2, ('#d6466f', '#ffa9bf', '#fff4f6'))):
    for i in range(cnt):                                                  # a great open blossom that looks back at her, and up
        b0 = 2 * pi * (i + ph) / cnt
        o, e = A(cos(b0), 0, sin(b0)), math.radians(tl)
        AXB = A(0, 1, 0)
        d, nr = o * cos(e) + AXB * sin(e), o * sin(e) - AXB * cos(e)
        g = petal(O0 + o * .08, d, nr, L, W, -22, bud(9, .14, .30, .60), .024, -.28, 10, 34)
        g.col[:, :3] = ramp([(0, cl[0]), (.35, cl[1]), (1, cl[2])], g.t)
        m.add(g.use('glow:#f07fa4'), 'fx_bloom')
m.add(ball((.22, .16, .22), 14, 8).move(*(O0 + A(0, .14, 0))).paint('#fff0a8').use('glow:#ffd45a'), 'fx_bloom')
fxb('fx_star'); m.add(star(2.1, 8, .14, '#ffffff', '#ffe27a').aim(O0, (0, 1, .35), UP), 'fx_star')
fxb('fx_ring'); m.add(disc_ring(1.25, .20, 56, '#fff6cf', '#ffc83a', 1, 0).aim(O0, (0, 1, .30), UP), 'fx_ring')
for k in range(4):                                                       # roots that break from the ground under the blossom
    n = fxb(f'fx_root{k}', A(0, 0, .0), UP, .5)
    b0 = 2 * pi * (k + .5) / 4
    r = A(cos(b0), sin(b0), 0); t_ = A(-sin(b0), cos(b0), 0)
    q = np.linspace(0, 1, 7)
    P = np.array([r * (.95 - .35 * x + .55 * max(x - .6, 0) ** 1.0) + t_ * .30 * sin(3.4 * x) + UP * (1.75 * x - .08) for x in q])
    g = rod(P, [.120, .110, .095, .080, .060, .040, .010], 8, 3)
    g.col[:, :3] = ramp(BK, smoothstep(g.v[:, 2], 0, 1.6))
    m.add(g.use('bone'), n)
    for x, sg in ((3, 1), (5, -1)):
        m.add(blade(P[x], unit(r * .7 + t_ * sg + UP * .5), UP, .36, .17, 20, -.2, n=7, sides=8, thick=.03), n)
FLY = []
rnd = np.random.default_rng(4)
for i in range(10):
    n = fxb(f'fx_petal{i}')
    FLY.append(unit(A(cos(2 * pi * i / 10 + .3), rnd.uniform(-.1, .9), sin(2 * pi * i / 10 + .3) * .8 + .3)))
    if i % 3 == 2:
        g = blade(O0 - A(0, 0, .15), UP, FRONT, .30, .15, 30, -.2, n=7, sides=8, thick=.02, rim=None)
    else:
        g = petal(O0 - A(0, 0, .12), UP, FRONT, .25, .20, 40, bud(7, .15, .4, .6), .010, -.3, 8, 20)
        g.col[:, :3] = ramp([(0, PK0), (.4, PK1), (1, PK2)], g.t); g.use('cloth')
    m.add(g, n)
G_ = A(0, 0, .0)                                                          # the sign on the ground: two rings and a wreath of leaves
fxb('fx_sign', G_)
m.add(disc_ring(1.50, .10, 72, '#fff2b8', '#ffc83a', .95, .15, .03), 'fx_sign')
m.add(disc_ring(1.06, .05, 56, '#fff2b8', '#ffc83a', .9, .3, .03), 'fx_sign')
for k in range(12):
    b0 = 2 * pi * k / 12
    c_, d = A(cos(b0), sin(b0), 0), A(-sin(b0), cos(b0), 0)
    e = unit(c_ * .55 + d)
    sd = np.cross(UP, e)
    p0 = c_ * 1.13 + UP * .032
    tt = np.linspace(0, 1, 7)
    ed = np.vstack([[p0 + e * .36 * x + sd * .075 * sin(pi * x ** .8) for x in tt], [p0 + e * .36 * x - sd * .075 * sin(pi * x ** .8) for x in tt[-2:0:-1]]])
    v = np.vstack([ed.mean(0), ed]); nn = len(ed)
    col = np.tile(np.append(rgb('#d9f58a'), .85), (nn + 1, 1)); col[0, 3] = .25
    m.add(Geo(v, [(0, i + 1, (i + 1) % nn + 1) for i in range(nn)], col, mat='fx', sharp=180), 'fx_sign')
fxb('fx_seal')                                                            # the flower of light that locks the cup
for k in range(8):
    b0 = 2 * pi * k / 8
    d = A(cos(b0), 0, sin(b0))
    g = petal(O0 + d * .10, d, FRONT, (.24 if k % 2 else .38), .12, 0, bud(6, 1, .25, .38), .040, .0, 6)
    m.add(g.paint('#ffe79a' if k % 2 else '#fff6cf').use('glow:#ffc83a'), 'fx_seal')
for k in range(5):
    n = fxb(f'fx_mote{k}')
    m.add(ball(.045, 10, 6).move(*O0).paint('#fff0a8').use('glow:#ffd45a'), n)


# ---------------------------------------------------------------- moves with the bow, the train and the ring
def ring_to(a, w, pos, spin=0.0, sc=1.0, tilt=0.0, gap=0.0):
    """The two halves leave their place behind her head and close to a ring round pos (w = 0..1)."""
    if w < 1e-3:
        return
    for i in range(2):
        b = f'halo{i}'
        p0, q0 = a.at(b, HALO), a.d(b).to_quaternion()
        q1 = Quaternion((1, 0, 0), math.radians(tilt)) @ Quaternion((0, 1, 0), math.radians(spin))
        off = q1 @ Vector(((1 if i == 0 else -1) * gap, 0, 0))
        a.put(b, p0.lerp(Vector(tuple(pos)) + off, w), q0.slerp(q1, w), 1 + (sc - 1) * w)


def bowdraw(p, at, w=1.0):
    bowhand(p, at, (.06, 0, 1), (0, -1, -.10), (.9, .3, -.6))
    return p


ATT, HIT, REL = 74, 38, 33
LIFT = bowdraw(m.fight(1, .10, .85, 50, 0), A(.32, -1.10, 2.02))
m.hold(LIFT, -1, A(-.02, -.86, 2.02), UP, (1, 0, 0), (-1, .4, -.3))
DRAWN = bowdraw(m.fight(1, .26, 1.10, 74, -3, (0, .10)), A(.14, -1.40, 2.42))
m.hold(DRAWN, -1, A(-.14, -.16, 2.52), UP, (1, 0, 0), (-.5, 1, .25))
FULL = bowdraw(m.fight(1, .30, 1.10, 77, -5, (0, .16)), A(.14, -1.40, 2.45))
m.hold(FULL, -1, A(-.16, -.08, 2.55), UP, (1, 0, 0), (-.5, 1, .25))
LOOSE = bowdraw(m.fight(1, .30, 1.10, 80, -4, (0, .12)), A(.16, -1.44, 2.38))
m.hold(LOOSE, -1, A(-.46, .56, 2.50), unit(A(-.2, .3, 1)), (1, .2, 0), (-.4, 1, -.1))
LOWER = bowhand(m.fight(1, .08, .75, 30, 0, (0, .05)), A(.62, -.86, 1.92), (.05, 0, 1), (.2, -1, 0))
m.place(LOWER, 'arm.R', A(-.66, -.10, 1.52), (-.8, .7, 0), quat((-14, 8, 24)))


def sees(a, f, k):
    """Keep the head level: look at the rival however the shoulders turn."""


def live_att(a, f):
    k = curve(f, {0: 0, 12: .0, 26: .7, 32: 1, 37: 1.0, 48: .2, ATT: 0})
    train(a, f, ATT, lift=.30 * curve(f, {0: 0, 14: 0, 30: 1, REL + 1: 1.1, 44: .1, 52: 0, ATT: 0}), sway=1.7 + 1.5 * k, spread=.35 * curve(f, {0: 0, 14: 0, 31: 1, 40: 1.1, 56: 0, ATT: 0}))
    w = curve(f, {0: 0, 11: 0, 14: 1, REL - 1: 1, REL + 1: -.10, REL + 3: .05, REL + 5: 0, ATT: 0})
    pull = curve(f, {0: 0, 12: .15, 26: .9, 31: 1, REL - 1: 1, REL + 1: -.15, REL + 4: .04, REL + 7: 0, ATT: 0})
    nk = string(a, w if f < REL else 0, pull if f < REL else 0)
    gp = a.at('bow', GB)
    aim = (gp - nk).normalized() if f < REL else Vector((0, -1, -.12)).normalized()
    if 13 <= f < REL:
        s_ = curve(f, {13: .05, 20: .8, 27: 1, REL: 1.05})
        a.put('fx_arrow', nk, Vector((0, -1, 0)).rotation_difference(aim), (s_, max(s_, .3), s_))
        a._start = nk.copy()
    if REL <= f <= HIT:
        p0, p1 = a._start, Vector(tuple(END)) - Vector((0, -AL, 0))
        t = (f - REL) / (HIT - REL)
        v = (p1 - p0).normalized()
        a.put('fx_arrow', p0.lerp(p1, t), Vector((0, -1, 0)).rotation_difference(v), 1.25)
    if REL <= f <= HIT + 8:
        p0 = a._start; p1 = Vector(tuple(END)); v = p1 - p0
        t = min((f - REL + 1) / (HIT - REL + 1), 1)
        fat = 1 if f <= HIT else 1 - (f - HIT) / 8.5
        for i in range(2):
            a.put(f'fx_path{i}', p0, Vector((0, -1, 0)).rotation_difference(v) @ Quaternion((0, 1, 0), .16 * (f - REL)), (fat, v.length * t, fat))
    r_ = curve(f, {0: 0, 12: 0, 24: 1, 41: 1, 58: 0, ATT: 0})
    ring_to(a, r_, gp + aim * (.62 + .25 * curve(f, {0: 0, REL: 0, REL + 2: 1, 41: .6, ATT: 0})), spin=curve(f, {0: 0, 12: 0, 32: 270, 42: 360, ATT: 360}), sc=curve(f, {0: .62, 24: .62, 31: .52, REL + 1: .95, 42: .8, ATT: 1}), tilt=6)
    for i in range(5):                                                    # sparks run into the arrow
        t = (f - 13 - 2.4 * i) / 9
        if 0 < t < 1:
            b0 = 2 * pi * i / 5 + 3 * t
            a.put(f'fx_mote{i}', gp + aim * .5 + Vector((cos(b0), 0, sin(b0))) * (1.1 * (1 - t) ** 1.3), None, 1.6 * sin(pi * t) ** .5)


K = m.blink({}, 60)
show(K, 'fx_sign', (12, .1, (0, 0, 0), (0, 0, 0)), (22, .95, (0, 0, 0), (0, 0, 70)), (REL, 1.0, (0, 0, 0), (0, 0, 140)), (REL + 9, 0, (0, 0, 0), (0, 0, 190)))
E_ = tuple(END - O0)
show(K, 'fx_bloom', (HIT - 1, .05, E_, (0, 0, 0)), (HIT + 4, 1.18, E_, (0, 25, 0)), (HIT + 14, 1.05, E_, (0, 40, 0)), (HIT + 22, 0, E_, (0, 90, 0)))
show(K, 'fx_star', (HIT - 1, .3, E_), (HIT + 2, 1.2, E_), (HIT + 8, 0, E_))
show(K, 'fx_ring', (HIT, .3, E_), (HIT + 6, 1.35, E_), (HIT + 12, 1.7, E_), (HIT + 14, 0, E_))
for k in range(4):
    e_ = (END[0], END[1], 0)
    show(K, f'fx_root{k}', (HIT - 1, (.5, .05, .5), e_, (0, 0, -30)), (HIT + 5 + k % 2, (1.05, 1.1, 1.05), e_, (0, 0, 0)), (HIT + 15, (1, 1, 1), e_, (0, 0, 8)), (HIT + 24, (.2, .02, .2), e_, (0, 0, 20)))
for i, d in enumerate(FLY):
    s_ = 1.1 + .4 * (i % 3)
    show(K, f'fx_petal{i}', (HIT + 1, .04, E_, (0, 0, 0)), (HIT + 8, 1.3, tuple(E_ + d * s_), (90, 40 * i, 60)), (HIT + 18, 1.2, tuple(E_ + d * 1.4 * s_ - A(0, 0, .2)), (200, 40 * i, 160)),
         (HIT + 28, 0, tuple(E_ + d * 1.6 * s_ - A(0, 0, .8)), (300, 40 * i, 260)))
m.play('attack', ATT, {12: LIFT, 25: DRAWN, REL - 1: FULL, REL + 2: LOOSE, 46: LOOSE, 59: LOWER}, K, live_att, hit=HIT)

# ---- defend: the train rises round her as the cup of a flower, and the ring of gold locks it
DEF, GA, GB_ = 72, 17, 48
WARD = bowhand(m.fight(1, .30, .62, 26, 6, (0, .15)), A(.50, -.50, 1.72), (.20, .08, 1), (.35, -1, 0), (1, .3, -.5))
m.hold(WARD, -1, A(-.34, -.56, 2.06), UP, (.0, -1, .0), (-1, .1, -.7))
BRACE = bowhand(m.fight(1, .42, .62, 28, 10, (0, .25)), A(.50, -.40, 1.62), (.20, .08, 1), (.35, -1, 0), (1, .3, -.5))
m.hold(BRACE, -1, A(-.34, -.48, 1.98), UP, (.0, -1, .0), (-1, .1, -.7))
SEAL = A(0, -1.58, 1.62)


def live_def(a, f):
    string(a, 0)
    train(a, f, DEF, up=curve(f, {0: 0, 4: 0, GA: 1, GB_: 1, GB_ + 17: 0, DEF: 0}), close=curve(f, {0: 0, 10: 0, GA + 2: .40, 27: .32, 31: .55, 38: .36, GB_: .34, GB_ + 10: 0, DEF: 0}), sway=1.7)
    w = curve(f, {0: 0, 6: 0, GA + 1: 1, GB_: 1, GB_ + 15: 0, DEF: 0})
    push = curve(f, {0: 0, 27: 0, 30: .14, 38: 0, DEF: 0})
    ring_to(a, w, SEAL + A(0, push, 0), spin=curve(f, {0: 0, GA: 180, GB_: 270, GB_ + 15: 360, DEF: 360}), sc=.66 + push, tilt=0)
    z_ = curve(f, {0: 0, GA - 3: 0, GA + 3: 1, 27: .9, 30: 1.35, 36: 1, GB_ - 1: 1, GB_ + 6: 0, DEF: 0})
    if z_ > .01:
        a.put('fx_seal', SEAL + A(0, push, 0), Quaternion((0, 1, 0), math.radians(-3 * f)), z_)


K = m.blink({}, 29, 60, shut=.4)
show(K, 'fx_sign', (5, .1, (0, 0, 0), (0, 0, 0)), (GA, 1.05, (0, 0, 0), (0, 0, 60)), (30, 1.12, (0, 0, 0), (0, 0, 110)), (GB_, 1.0, (0, 0, 0), (0, 0, 170)), (GB_ + 9, 0, (0, 0, 0), (0, 0, 200)))
S_ = tuple(SEAL + A(0, -.1, 0) - O0)
show(K, 'fx_ring', (28, .3, S_), (33, .9, S_), (38, 1.15, S_), (40, 0, S_))
for i, d in enumerate(FLY):
    s_ = .7 + .25 * (i % 3); d = d * A(1, -1, 1)
    show(K, f'fx_petal{i}', (28, .04, S_, (0, 0, 0)), (35, 1.0, tuple(S_ + d * s_), (90, 40 * i, 60)), (44, .9, tuple(S_ + d * 1.4 * s_ - A(0, 0, .3)), (200, 40 * i, 160)), (53, 0, tuple(S_ + d * 1.6 * s_ - A(0, 0, .9)), (300, 40 * i, 260)))
m.play('defend', DEF, {GA - 3: WARD, 27: WARD, 31: BRACE, 38: WARD, GB_: WARD}, K, live_def, guard=(GA, GB_))

# ---- summon: a closed bud of leaves; it opens on the queen, curled round the ring of light, who rises while antlers and bow grow
SUM = 63


def kneel(lift=0.0, bow_=1.0):
    p = m.stand(1, -6, 1, 0, .4)
    p['hips'] = dict(rot=(8, 0, -6), loc=(0, .34, -(1.86 - lift) * U))
    p['spine'] = (11 * bow_, 0, 2); p['chest'] = (12 * bow_, 0, 3); p['neck'] = (15 * bow_, 0, 0); p['head'] = (18 * bow_, 0, 2)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.20, -.28, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.17, .84, an + .20), (-.15, -1, -.8), quat((58, 0, -6)))
    bowhand(p, A(.36, -.40, 1.04), (-.55, -.2, .9), (.2, -1, .1), (.9, .4, -.5))
    m.place(p, 'arm.R', A(-.38, -.42, 1.06), (-.9, .4, -.4), quat((-55, 0, 35)))
    return p


KN = kneel()
RISE = bowhand(m.stand(-1, 4, 1.05, 0, .6), A(.56, -.50, 2.30), (.16, -.05, 1), (.30, -1, 0), (.9, .5, -.7))
m.place(RISE, 'arm.R', A(-.78, -.34, 2.02), (-.9, .5, -.7), quat((-70, 10, 40)))
RISE['head'] = (-9, 2, RISE['head'][2]); RISE['chest'] = (-6, *RISE['chest'][1:])


def live_sum(a, f):
    train(a, f, SUM, up=curve(f, {0: 1, 9: 1, 41: 0, SUM: 0}), close=curve(f, {0: 1, 7: 1, 22: .05, SUM: 0}), turn=.5 * curve(f, {0: 1, 24: 0, SUM: 0}), sway=1.7)
    s_ = curve(f, {0: .04, 20: .04, 37: 1.10, 44: 1, SUM: 1})
    for b in ANT:
        a._set(b, sc=s_)
    a._set('bow', sc=curve(f, {0: .10, 20: .10, 36: 1.06, 42: 1, SUM: 1}))
    string(a, 0)
    w = curve(f, {0: 1, 16: 1, 44: 0, SUM: 0})
    ring_to(a, w, A(0, -.44, 1.06 + .5 * curve(f, {0: 0, 16: 0, 34: 1, SUM: 1})), spin=curve(f, {0: 0, 16: 120, 44: 360, SUM: 360}), sc=curve(f, {0: .42, 10: .50, 30: .9, SUM: 1}), tilt=0, gap=.0)


K = {}
for f_, v in ((0, .06), (18, .06), (25, 1.25), (36, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_sign', (1, .55, (0, 0, 0), (0, 0, 0)), (14, .9, (0, 0, 0), (0, 0, 60)), (30, 1.25, (0, 0, 0), (0, 0, 130)), (42, 0, (0, 0, 0), (0, 0, 180)))
C_ = A(0, -.2, .3)
for i, d in enumerate(FLY):
    s_ = .9 + .3 * (i % 3)
    show(K, f'fx_petal{i}', (12, .3, tuple(C_), (0, 0, 0)), (22, 1.1, tuple(C_ + d * s_ + A(0, 0, .3)), (90, 40 * i, 60)), (36, 1, tuple(C_ + d * s_ * 1.5), (200, 40 * i, 160)), (50, 0, tuple(C_ + d * s_ * 1.7 - A(0, 0, 1.0)), (300, 40 * i, 260)))
for k in range(5):
    b0 = 2 * pi * k / 5
    show(K, f'fx_mote{k}', (3 + k, .6, (cos(b0) * 1.3, sin(b0) * 1.3, -1.2)), (18 + k, 1.4, (cos(b0 + 2) * 1.1, sin(b0 + 2) * 1.1, .2)), (34 + k, 1.2, (cos(b0 + 4) * .8, sin(b0 + 4) * .8, 1.6)), (42 + k, 0, (cos(b0 + 5) * .6, sin(b0 + 5) * .6, 2.2)))
m.play('summon', SUM, {0: KN, 14: KN, 24: kneel(.35, .5), 38: RISE, 45: RISE, SUM: READY}, K, live_sum, step=2)


def cost():
    n = {}
    for g in m.parts:
        w = g.w[1]
        k = (max(w, key=lambda b: float(np.sum(w[b]))) if isinstance(w, dict) else w[0]).split('.')[0].rstrip('0123456789_') + ' ' + g.mat.split(':')[0]
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print(sorted(n.items(), key=lambda q: -q[1]))


if __name__ == '__main__':
    m._dress(); [f._dress() for f in m._forms]
    for p_ in m.parts:                                                     # the tailor's meshes are finer than smooth forms need
        n_ = sum(len(q) - 2 for q in p_.f)
        if n_ > 700 and p_.mat in ('bone', 'skin', 'metal') and p_.sharp == 180 and not hasattr(p_, 'keep'):
            thin(p_, max(.31 if p_.w[1] == ['head'] or 'head' in p_.w[1] else .42, 700 / n_) if p_.mat != 'metal' else .6)
    cost()
    yw, pt, zm, sx, sy = (float(x) for x in next((q[7:] for q in sys.argv if q.startswith('--card=')), '-28,-2,1.34,-.035,.004').split(','))
    m.finish(card=dict(clip='attack', frame=32, yaw=yw, pitch=pt, zoom=zm, shift=(sx, sy)), ao_tint='#2f4a2a', ao=0 if '--draft' in sys.argv else .5, soft=1)

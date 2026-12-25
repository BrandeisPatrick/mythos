"""Confectra, Empress of the Last Course: Macarella and Marchipane in one body. Her gown is a palace: one poured skirt of pink glaze runs down over lit windows of
sugar glass, slender columns and four spires, on a foot of macaron. A smooth white mask under a tall crown of spun sugar, a halo of gold light broken into two halves,
a sceptre like a fountain that froze.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('confectra', 'Confectra, Empress of the Last Course', H=3.22, heads=7.7, build='f', skin='#ffe3d2', deck='Candy', role='fusion', attribute='WATER', type='Spellcaster',
          level=7, atk=2900, defense=2500, accent='#ffd98a', range='ranged',
          lore='When the duchess entered the seventh gate, the castle rose and curtsied. Since then the table has been laid every night, and no guest has been seen to leave.')
U = m.U
m.budget = 120000
P0, P1, P2, P3 = '#bd3d78', '#ff8abb', '#ffb2d3', '#ffdfeb'            # glaze, deep to light
D0, D1, D2 = '#4f1836', '#83305b', '#b9527f'                            # dark cherry
C0, C1, C2 = '#ecc0cf', '#fff2ee', '#ffffff'                            # cream
F0, F1, F2 = '#b9741c', '#f4bf4e', '#ffeeb0'                            # caramel gold
W0, W1, W2 = '#2f97d6', '#8fdcff', '#eefbff'                            # frozen water
LIT, HALO = '#ffd27a', '#ffce66'
HAIR = ('#b23f70', '#ff97c1', '#fff0f6')
SIDES = ((1, '.L'), (-1, '.R'))
glz = lambda t: ramp([(0, P0), (.42, P1), (1, P2)], t)
ANG = np.linspace(0, 2 * pi, 48, endpoint=False)


# ---------------------------------------------------------------- helpers
def lighter(n0, share, least=60):
    """Thin the parts added since n0. Weights that vary are taken over from the nearest old points."""
    for g in m.parts[n0:]:
        old, w, n = g.v.copy(), g.w, sum(len(q) - 2 for q in g.f)
        g.decimate(max(least, int(n * share)))
        if w[0] == 'map' and len(g.v) != len(old):
            kd = KDTree(len(old))
            for i, p in enumerate(old):
                kd.insert(p, i)
            kd.balance()
            I = [kd.find(p)[1] for p in g.v]
            g.w = ('map', {b: np.asarray(v)[I] for b, v in w[1].items()}, 0)


def hoop(r, z, w, col, mat='bone', n=72, sides=8, lobes=0, amp=.0, cy=0.0, flat=1.0):
    """A ring round the gown; lobes: piped cream, shell after shell."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    k = 1 + amp * (np.abs(cos(lobes * a / 2)) ** .7 * 2 - 1) if lobes else np.ones(n)
    P = np.stack([r * sin(a), cy - r * cos(a), np.full(n, z)], 1)
    g = cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), w * k, flat, True, None, col, sides, mat)
    if lobes:
        g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], np.repeat((k - k.min()) / np.ptp(k), sides))
    return g


def swirl(P, R, turns, amp, k, starts, cols, hand=1, up=UP):
    """Cream turned by a star nozzle: grooves wind along the path."""
    P = np.asarray(P, float); T, S, N = frame_along(P, up)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    a = np.arange(k) * 2 * pi / k
    w = ((sin(starts * a / 2) ** 2 + .012) / 1.012) ** .31
    rows = []
    for i in range(len(P)):
        b = a - hand * 2 * pi * turns * d[i] / starts
        q = (1 - amp + amp * w) * R[i]
        rows.append(P[i] + np.outer(q * cos(b), S[i]) + np.outer(q * sin(b), N[i]))
    g = rings(rows, True)
    g.col[:, :3] = ramp([(0, cols[0]), (.45, cols[1]), (1, cols[2])], np.concatenate([np.tile(w, len(P)), [1, 1]]))
    return g.use('bone')


def stone(at, r, bone=None, cols=('#1d7fae', '#dffaff')):
    p, n, w = at
    for g in (ring(r * 1.14, r * .26, 20, 6, sharp=180).paint(GOLD).use('metal'), ball((r, r, r * .66), 14, 8).grad(*cols, 'y').use('gem')):
        g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT)
        m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))


# ---------------------------------------------------------------- the empress, waist to head
m.hands(left=28, right=232, spread=.5)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, c.z - 90 + 60 * (c.arm > 0)), .006, D1, None, mat='skin', relax=1)
F = m.mask(('#f3cfdc', '#ffffff'), eye='#8fe9ff', slant=.55, lower=138.6, upper=166.0, side=1.52, holes=.95, jaw=.34, keel=.075, trim=GOLD)
F.draw([(1.15, 154.2), (3.2, 154.6), (5.4, 156.0), (6.9, 158.2)], mirror=True, off=.046, r=.013)       # brows of gold
for pts, r in (([(-1.75, 145.05), (-.75, 145.30), (0, 145.10), (.75, 145.30), (1.75, 145.05)], .020), ([(-1.45, 144.92), (-.7, 144.60), (0, 144.50), (.7, 144.60), (1.45, 144.92)], .025)):
    F.draw(pts, off=.043, r=r, col='#d43f7e', mat='gem')                 # closed lips, one calm line of rose glaze
for g in m.parts:
    g.sharp = 180
    b = next(iter(g.w[1]))
    if b[:4] == 'eye.':                                                  # wider lights, so that they carry from afar
        c = m.on_face(.20 if b[-1] == 'L' else -.20, -.064)
        g.v = c + (g.v - c) * [1.12, 1, 1.45] + FRONT * .008 * U
lighter(0, .5, 90)
o, nn, _ = F.spot(0, 157.4)
stone((o + nn * .05 * U, nn, None), .055 * U, 'head')

# hair of drawn sugar: combed back from the brow into the crown, a heavy tail down her back
aa = np.linspace(-pi, pi, 60, endpoint=False)
g = rings([m.scalp(aa, m.hairline(aa) * q, .012 * U) for q in np.linspace(.03, 1.02, 12)], True)
m.add(g.paint(HAIR[0]).use('hair').surface('hair'), 'head')
for i, a in enumerate(np.linspace(-pi, pi, 20, endpoint=False) + pi / 20):
    q = np.linspace(1.04, .30, 8)
    P = m.scalp(a + .16 * (1 - q) * np.sign(sin(a) + 1e-9), m.hairline(a) * q, (.010 + .085 * sin(pi * np.minimum(1, 1.25 * (1 - q)))) * U)
    m.add(lock(P, P - m.HC, .37 * U * (1.0 if abs(a) < 1.6 else 1.12), .050 * U, HAIR, 4, i, .38, .8, .8), 'head')
a = np.linspace(-1.75, 1.75, 40)                                         # a rolled rim of gold where mask and hair meet
P = m.scalp(a, m.hairline(a) * 1.0, .062 * U)
for w, c, o_ in ((.030, GOLD, 0), (.017, C2, .030)):
    m.add(cord(P + (P - m.HC) / np.linalg.norm(P - m.HC, axis=1, keepdims=True) * o_ * U, P - m.HC, w * U, 1, False, None, c, 8, 'metal' if c == GOLD else 'bone'), 'head')
kn = m.HC + A(0, .40, .20) * U
TAIL = ('#e06a9c', *HAIR[1:])
n0 = len(m.parts); m._tail('tail', [kn, kn + A(0, .22, .02) * U, kn + A(.03, .44, -.55) * U, kn + A(.08, .46, -1.35) * U, kn + A(-.03, .52, -2.15) * U, kn + A(.05, .66, -2.75) * U, kn + A(.02, .84, -3.20) * U], .30 * U, TAIL, 3, 8); lighter(n0, .42)
m.add(lathe([(.12 * U, -.05 * U), (.22 * U, -.05 * U), (.255 * U, .0), (.22 * U, .05 * U), (.12 * U, .05 * U)], 30, 2, 180).aim(kn + A(0, .10, .0) * U, unit(A(0, 1, .05)), UP).paint(GOLD).use('metal'), 'head')

# the crown: a circlet with drops of ice, and over it a tower of spun sugar
th = 1.02
B_ = lambda a, off: m.scalp(np.asarray(a, float), th - .10 * cos(np.asarray(a, float)), off * U)
P = B_(ANG, .085); CC = P.mean(0)
cn = unit(np.cross(P[0] - CC, P[12] - CC)); cn = cn * np.sign(cn[2])
N = P - CC; N -= np.outer(N @ cn, cn); N /= np.linalg.norm(N, axis=1, keepdims=True)
n0 = len(m.parts)
m.add(cord(P, N, .070 * U, .55, True, None, GOLD, 10), 'head')
for s_, w in ((.075, .026), (-.075, .026)):
    m.add(cord(P + cn * s_ * U + N * .012 * U, N, w * U, 1, True, None, F2, 8), 'head')
for i in range(12):
    j = i * 4
    stone((P[j] + N[j] * .040 * U, N[j], None), (.046 if i % 2 else .034) * U, 'head', ('#1d7fae', '#dffaff') if i % 2 == 0 else ('#d8d0da', '#ffffff'))
lighter(n0, .72)
CT = lambda a, h, r: CC + np.outer(h * np.ones(len(a)), cn) * U + (np.outer(cos(a), N[0]) + np.outer(sin(a), unit(np.cross(cn, N[0])))) * (np.asarray(r)[..., None] * U)
rad = lambda h: pchip([0, .26, .55, .88, 1.15, 1.36], [.43, .49, .42, .26, .11, .02], np.asarray(h, float))          # an onion, slender and tall
NA, TH, TW_ = 7, 1.36, 1.5
q = np.linspace(0, .985, 15)
g = rings([CT(np.linspace(0, 2 * pi, 28, endpoint=False), TH * x, rad(TH * x) * .965) for x in q], True)
g.col[:, :3] = ramp([(0, P0), (.35, P1), (.75, P3), (1, C2)], np.clip((g.v - CC) @ cn / (TH * U), 0, 1))
m.add(g.use('gem'), 'head')
for k in range(NA):                                                      # threads of drawn sugar that wind up to one point, caramel one way, rose the other
    a0 = 2 * pi * k / NA
    q = np.linspace(0, 1, 14)
    for s_, r, c in ((1, .027, (F1, '#fff0bd')), (-1, .024, (C1, '#ffffff'))):
        g = tube(CT(a0 + s_ * TW_ * q, TH * q, rad(TH * q) * (1 if s_ > 0 else 1.03)), r * U * (1.15 - .6 * q), 6, 1, sharp=180)
        m.add(g.grad(*c, 'z').use('gem'), 'head')
    for c_, r in ((1, .046), (2, .036)):                      # a pearl on every crossing
        q_ = c_ * pi / NA / TW_
        m.add(ball(r * U, 9, 6).move(*CT(np.array([a0 + TW_ * q_]), TH * q_, rad([TH * q_]) * 1.03)[0]).paint(C2).use('bone'), 'head')
tp = CC + cn * 1.45 * U
m.add(ball(.075 * U, 16, 10).move(*tp).paint(GOLD).use('metal'), 'head')
m.add(lathe([(0, -.02), (.085, .10), (.105, .18), (.075, .29), (.030, .40), (0, .46)], 16, 3, 180).scale(U).aim(tp + cn * .05 * U, cn, FRONT).grad(W0, W2, 'z').use('gem'), 'head')

# ---- bodice: one shell of glaze with a cream heart, laced in gold
bust = lambda c: 130.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 91, bust(c), c.trunk + 2), .036, lambda c: glz(np.clip((c.z - 94) / 34, 0, 1)), GOLD, mat='gem', trim_r=.014, relax=10)
m.shell(lambda c: lo(5.0 + .30 * np.maximum(c.z - 104, 0) - .030 * np.maximum(c.z - 116, 0) ** 2 - c.ax, bust(c) - 1.6, c.z - 98, -c.y + 1), .092, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], (c.z - 98) / 28), GOLD, mat='bone', trim_r=.013, relax=14)
o, nn, w = m.spot(0, 122.0)
stone((o + nn * .112 * U, nn, w), .085 * U)
for k in range(6):                                                       # a row of gold buttons below the stone, each a little smaller
    o, nn, w = m.spot(0, 117.2 - 3.1 * k)
    m.stick(lathe([(0, 0), (.040, 0), (.044, .014), (.030, .034), (0, .040)], 12, 1, 180).scale(U * (1.15 - .09 * k)).move(0, 0, .088 * U).paint(GOLD).use('metal'), (o, nn, w))

c_ = cord(m.P['neck'] * [0, 1, 0] + A(0, .0, m.M(A(0, 0, 1.414))[2]) + np.stack([.250 * sin(ANG), -.235 * cos(ANG), 0 * ANG], 1) * U, np.stack([sin(ANG), -cos(ANG), 0 * ANG], 1), .066 * U, 1, True, None, C1, 10, 'bone')
m.add(c_, 'neck')
n0 = len(m.parts); m.gorget((P0, P2), 2, GOLD, high=140.4, point=3.0, wide=.98, mat='gem'); lighter(n0, .55)

# ---- sleeves: close to the elbow, then a bell of glaze lined with cream; gloves of dark cherry
m.shell(lambda c: lo((c.up - .10) * 29, (1.02 - c.up) * 29, c.arm + 3), .030, lambda c: glz(1 - .8 * c.up), None, mat='gem', relax=6)
m.shell(lambda c: lo((c.fo + .02) * 24, (.62 - c.fo) * 24, c.arm), .036, lambda c: glz(.55 + .3 * c.fo), None, mat='gem', relax=5)
for q_, n_ in SIDES:
    x, y = m.P['elbow'] * [q_, 1, 1], m.P['wrist'] * [q_, 1, 1]
    d = unit(y - x); L = np.linalg.norm(y - x)
    pr = [(.150, .10), (.175, .22), (.215, .42), (.30, .66), (.40, .74), (.52, .83), (.55, .86), (.525, .87), (.40, .78), (.28, .66), (.18, .50)]
    g = lathe([(r * U, z * L) for r, z in pr], 32, 1, 180)
    b = np.arctan2(g.v[:, 1], g.v[:, 0]); zz = np.clip(g.v[:, 2] / L, 0, 2)
    down = np.maximum(-cos(b + 0), 0)                                    # the under side hangs lower
    g.v[:, 2] += down * smoothstep(zz, .40, .86) * .70 * L
    k = len(g.v)
    ins = np.zeros(k, bool); ins[int(k * .62):] = True
    g.col[:, :3] = glz(np.clip(1.1 - zz * .55 + .12 * cos(6 * b), 0, 1)); g.tint(C1, ins * 1.0)
    f_ = unit(UP - d * d[2])
    g.v = g.v @ np.array([f_, np.cross(d, f_), d]) + x
    m.add(g.use('gem'), 'fore' + n_)
    t = ANG[::1]
    rr, zt = .55 * U, .86 * L + np.maximum(-cos(t), 0) * .70 * L
    P = x + np.outer(rr * cos(t), f_) + np.outer(rr * sin(t), np.cross(d, f_)) + np.outer(zt, d)
    m.add(cord(P, P - x - np.outer((P - x) @ d, d), .034 * U, 1, True, None, GOLD, 8), 'fore' + n_)
    rr, zt = .165 * U, .16 * L
    P = x + np.outer(rr * cos(t), f_) + np.outer(rr * sin(t), np.cross(d, f_)) + d * zt
    m.add(cord(P, P - x - d * zt, .036 * U, 1, True, None, C2, 8, 'bone'), 'fore' + n_)

# ---- shoulders: three long petals of glaze each, swept up and out like the eaves of a roof
for q_, n_ in SIDES:
    n0 = len(m.parts)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .06, 0, .10) * U
    for ang_, L, wd, dz in ((-46, 1.05, .60, -.03), (46, 1.05, .60, -.03), (0, 1.60, .78, .03)):
        d = unit(A(q_ * cos(math.radians(ang_)), sin(math.radians(ang_)), .10))
        g = petal(c - d * .18 * U + UP * (.10 + dz) * U, d, UP, L * U, wd * U, 26, bud(15, .80, .55, .42), .040 * U, -.24, 16, 78, .022 * U)
        m.add(tone(g, [(0, P0), (.55, P1), (1, P3)], P0, GOLD, .12).use('gem'), 'upper' + n_)
    stone((c + A(q_ * .10, -.02, .20) * U, unit(A(q_ * .25, -.35, 1)), None), .070 * U, 'upper' + n_)
    for g in m.parts[n0:]:
        g.w = ('map', {'chest': np.full(len(g.v), .70), 'upper' + n_: np.full(len(g.v), .30)}, 0)

n0 = len(m.parts)
# ---- a standing collar of sugar glass behind the head, leaded in gold
NC = 9
cz = m.M(A(0, 0, 1.345))[2]


def fan(u, v, off=0.0):
    """u -1..1 from shoulder to shoulder round the back, v 0..1 up."""
    a = 1.62 * u
    e = .86 + .14 * np.abs(cos(pi * NC * (u + 1) / 2 + pi / 2 * (NC % 2 == 0))) ** .6
    tall = (.88 + .30 * cos(a * .9)) * e
    r = .36 + .34 * v + .10 * v ** 2 + off
    return A(0, m.P['neck'][1], cz) + np.stack([r * 1.20 * sin(a), r * cos(a) + .10 * v, (tall * v - .10 * np.abs(u) ** 2 * (1 - v))], -1) * U


u, v = np.linspace(-1, 1, NC * 5 + 1), np.linspace(0, 1, 7)
rows = [fan(u, np.full(len(u), x)) for x in v]
g = Geo(np.array(rows).reshape(-1, 3), [(i * len(u) + j, i * len(u) + j + 1, (i + 1) * len(u) + j + 1, (i + 1) * len(u) + j) for i in range(6) for j in range(len(u) - 1)], sharp=180)
g.solidify(.022 * U); g.sharp = 180
vv = np.clip((g.v[:, 2] - cz) / (1.15 * U), 0, 1)
g.col[:, :3] = ramp([(0, P0), (.5, '#ff9cc7'), (1, '#ffe9f1')], vv)
m.add(g.use('gem'), 'chest')
for k in range(NC + 1):
    x = -1 + 2 * k / NC
    P = fan(np.full(8, x), np.linspace(0, 1.0, 8))
    Nn = P - A(0, m.P['neck'][1], 0); Nn[:, 2] = 0
    m.add(cord(P, Nn, .024 * U, 1, False, None, GOLD, 8), 'chest')
    m.add(ball(.052 * U, 12, 8).move(*P[-1]).paint(C2).use('bone'), 'chest')
P = fan(u, np.ones(len(u)))
m.add(cord(P, np.tile(UP, (len(P), 1)), .022 * U, 1, False, None, GOLD, 8), 'chest')

lighter(n0, .75)

# ---------------------------------------------------------------- the halo: a ring of gold light, broken into two halves
HC_, HR = A(0, .36, m.HC[2] + .10), .72
n0 = len(m.parts)
for s_, nm in ((1, 'haloL'), (-1, 'haloR')):
    m.bone(nm, HC_, HC_ + UP * .3, 'chest')
    a = np.radians(np.linspace(-80, 80, 34))
    E = np.stack([s_ * cos(a), 0 * a, sin(a)], 1)
    k = np.sin(np.linspace(.12, pi - .12, 34)) ** .45
    m.add(cord(HC_ + E * HR, E, .036 * k, .8, False, None, HALO, 10, 'glow:' + HALO), nm)
    for r_, w in ((HR + .052, .016), (HR - .052, .016)):
        m.add(cord(HC_ + E * r_, E, w * k, 1, False, None, GOLD, 8), nm)
    for j in (3, 10, 17, 23, 30):                                        # small rays, longest in the middle
        L = .09 + .11 * math.sin(pi * j / 33) ** 2
        g = lathe([(0, 0), (.030, .015), (.034, L * .45), (.012, L * .90), (0, L)], 10, 2, 180)
        m.add(g.aim(HC_ + E[j] * (HR + .055), E[j], FRONT).paint(F1).use('metal'), nm)

lighter(n0, .7)

# ---------------------------------------------------------------- the palace
WZ = m.P['waist'][2]                                                     # where gown and bodice meet
m.bone('gown', (0, 0, 0), (0, 0, WZ), 'root')
CY = .04
wallr = lambda z: np.interp(z, [.24, .40, .60, .80, 1.0, 1.2, 1.5], [.985, .925, .865, .815, .768, .725, .66])


def wall(a, z, off=0.0):
    a, z = np.asarray(a, float), np.asarray(z, float)
    r = wallr(z) + off
    return np.stack([r * sin(a), CY - r * cos(a), z + 0 * a], -1)


g = rings([wall(ANG, np.full(48, z)) for z in np.linspace(.22, 1.20, 7)])
m.add(g.grad(D1, D2, 'z', .2, 1.1).use('gem'), 'gown')
# the foot: a macaron as wide as the hall, piped with cream
sp = lambda r0, z0, h: [(r0 - .16, z0), (r0 - .02, z0 + .004), (r0 + .02, z0 + h * .30), (r0, z0 + h * .62), (r0 - .07, z0 + h * .90), (r0 - .20, z0 + h)]
for r0, z0, h, c in ((1.165, .0, .125, (P0, P1)), (1.105, .150, .105, (P1, P2))):
    m.add(lathe([(0, z0)] + sp(r0, z0, h) + [(0, z0 + h)], 72, 1, 180).move(0, CY, 0).grad(*c, 'z').use('gem'), 'gown')
n0 = len(m.parts)
m.add(hoop(1.085, .138, .040, C1, n=144, lobes=72, amp=.30, cy=CY), 'gown')
m.add(hoop(1.010, .268, .050, C1, n=144, lobes=48, amp=.34, cy=CY), 'gown')
lighter(n0, .6)
NW = 12
TW = {2: 1.22, 9: 1.22, 3: 1.56, 8: 1.56, 4: 1.92, 7: 1.92}               # columns that are towers, higher towards her back


def pane(a0, zs, zt, hw, off, cols, frame, fr, nr=9, nc=7, mull=True, bone='gown', mat='glow:' + LIT):
    """An arched window of sugar glass with light behind it: a = its place round the wall, zs..zt its height, hw its half width."""
    q = np.linspace(0, 1, nr)
    H_ = zt - zs
    ar = min(hw * 1.25, H_ * .5) / H_                                    # the part that is arch
    w = np.where(q < 1 - ar, 1, np.sqrt(np.maximum(1 - np.maximum((q - 1 + ar) / ar, 0) ** 1.7, 0)))
    w[-1] = .03
    X = np.linspace(-1, 1, nc)
    V = [wall(a0 + X * hw * w[i] / wallr(zs + H_ * .4), np.full(nc, zs + H_ * q[i]), off) for i in range(nr)]
    g = Geo(np.array(V).reshape(-1, 3), [(i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j) for i in range(nr - 1) for j in range(nc - 1)], sharp=180)
    t = np.repeat(q, nc); xx = np.tile(np.abs(X), nr)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.clip(1.05 - .75 * np.abs(t - .42) * 1.3 - .35 * xx ** 2, 0, 1))
    m.add(g.use(mat), bone)
    t = np.concatenate([[0, .3, .6], np.linspace(1 - ar, 1, 7)])
    wd = np.interp(t, q, w)
    side = lambda s_: wall(a0 + s_ * hw * wd / wallr(zs + H_ * .4), zs + H_ * t, off + .008)
    P = np.vstack([side(-1), side(1)[::-1][1:]])
    n_ = np.tile(A(sin(a0), -cos(a0), 0), (len(P), 1))
    m.add(cord(P, n_, fr, 1, False, None, frame[0], 8, frame[1]), bone)
    if mull:
        nv_ = np.tile(A(sin(a0), -cos(a0), 0), (5, 1)); Rm = wallr(zs + H_ * .4)
        for x in ((-.36, .36) if hw > .15 else (0,)):                    # leaded like a church of sugar: upright bars, two rails, a round light above
            m.add(cord(wall(np.full(5, a0 + x * hw / Rm), np.linspace(zs, zs + H_ * (1 - ar * .95), 5), off + .010), nv_, fr * .48, 1, False, None, F1, 5), bone)
        for h_ in (.34, 1 - ar * .95):
            m.add(cord(wall(a0 + np.linspace(-1, 1, 5) * hw / Rm, np.full(5, zs + H_ * h_), off + .010), nv_, fr * .48, 1, False, None, F1, 5), bone)
        x = np.linspace(0, 2 * pi, 12, endpoint=False); rr = hw * .40
        P = wall(a0 + rr * cos(x) / Rm, zs + H_ * (1 - ar * .95) + rr * 1.12 + rr * sin(x), off + .012)
        m.add(cord(P, np.tile(nv_[0], (12, 1)), fr * .48, 1, True, None, F1, 5), bone)
    P = wall(a0 + np.linspace(-1.25, 1.25, 7) * hw / wallr(zs), np.full(7, zs - .012), off + .012)
    m.add(cord(P, np.tile(A(sin(a0), -cos(a0), 0), (7, 1)), fr * 1.25, 1, False, None, C2, 8, 'bone'), bone)


n0 = len(m.parts)
for j in range(NW):
    a0 = 2 * pi * j / NW
    if j == 0:                                                           # the gate
        pane(0, .33, 1.10, .170, .030, ('#e8741e', LIT, '#fff6d8'), (GOLD, 'metal'), .030, 11, 9)
    else:
        pane(a0, .41, 1.05, .125, .022, ('#ee8a3a', LIT, '#fff6d8'), (C1, 'bone'), .024)
    a1 = a0 + pi / NW
    if j not in TW:                                                      # a slender column of cream
        z = np.linspace(.33, 1.14, 7)
        m.add(tube(wall(np.full(7, a1), z, .028), .034 * np.array([1.15, 1, .95, .92, .92, .95, 1.1]), 12, 1, 'none', sharp=180).grad(C0, C2, 'z', .3, .9).use('bone'), 'gown')
        for zz, r_ in ((.385, .046), (1.06, .044)):
            m.add(ring(r_, .013, 20, 8, sharp=180).move(*wall(a1, zz, .028)).paint(GOLD).use('metal'), 'gown')
lighter(n0, .58)

# six slim towers with spires of turned cream, that climb behind her like the pipes of an organ
for j, top in TW.items():
    a1 = 2 * pi * j / NW + pi / NW
    r_ = A(sin(a1), -cos(a1), 0); s_ = A(cos(a1), sin(a1), 0)
    foot, lean = wall(a1, .26, .10), -.06                                # they lean in a little, with the line of the gown
    ax_ = unit(UP + r_ * lean)
    n0 = len(m.parts)
    H_ = top - .26
    m.add(lathe([(.150, 0), (.146, .05), (.112, .10), (.104, .26), (.098, H_ - .14), (.108, H_ - .09), (.138, H_ - .03), (.146, H_), (.12, H_ + .012)], 26, 1, 180).grad(P0, P2, 'z', 0, H_).aim(foot, ax_, r_).use('gem'), 'gown')
    x = ANG[::2]
    m.add(cord(foot + ax_ * (H_ + .004) + (np.outer(cos(x), r_) + np.outer(sin(x), s_)) * .142, np.outer(cos(x), r_) + np.outer(sin(x), s_), .026, 1, True, None, C2, 8, 'bone'), 'gown')
    m.add(ring(.108, .011, 22, 6, sharp=180).aim(foot + ax_ * (H_ - .105), ax_, r_).paint(GOLD).use('metal'), 'gown')
    q = np.linspace(0, 1, 13)
    P = foot + ax_ * H_ + np.outer(q * (.46 + .10 * (top > 1.4)), ax_) + np.outer(.05 * q ** 2.5, r_)
    m.add(swirl(P, np.interp(q, [0, .12, .35, .65, .9, 1], [.118, .134, .098, .050, .018, .005]), 1.1, .17, 25, 5, (P0, P1, C2), 1 if sin(a1) > 0 else -1, up=r_), 'gown')
    m.add(ball(.026, 12, 8).move(*(P[-1] + ax_ * .012)).paint(GOLD).use('metal'), 'gown')
    for z0, z1 in ([(.24, H_ - .20)] if H_ < 1.1 else [(.24, .24 + (H_ - .52) / 2), (.32 + (H_ - .52) / 2, H_ - .20)]):       # tall lights, one above the other
        t = np.concatenate([[0, .5], np.linspace(.80, 1, 5)]); w = np.where(t < .8, 1, np.sqrt(np.maximum(1 - (np.maximum(t - .8, 0) / .2) ** 2, 0)))
        V = np.array([foot + ax_ * (z0 + (z1 - z0) * t[i]) + np.outer(cos(b) * .110, r_) + np.outer(sin(b) * .110, s_) for i, b in ((i, np.linspace(-1, 1, 5) * .46 * max(w[i], .04)) for i in range(7))])
        g = Geo(V.reshape(-1, 3), [(i * 5 + k, i * 5 + k + 1, (i + 1) * 5 + k + 1, (i + 1) * 5 + k) for i in range(6) for k in range(4)], sharp=180)
        m.add(g.grad('#ee8a3a', '#fff0c0', 'z').use('glow:' + LIT), 'gown')
        P = np.vstack([V[:, 0], V[::-1, -1][1:]]) + r_ * .004
        m.add(cord(P, np.tile(r_, (len(P), 1)), .012, 1, False, None, C1, 6, 'bone'), 'gown')
    lighter(n0, .60)

# the poured skirt: one bell of glaze from the waist, that runs down over the hall and hangs in drops along the columns
NS = 96
a = np.linspace(0, 2 * pi, NS, endpoint=False)
dr = (.5 - .5 * cos(NW * a)) ** 1.35                              # 1 on the columns, 0 over the windows
R0 = np.linalg.norm((m.torso(a, 101, .02 * U) - m.P['waist'])[:, :2], axis=1)
kk = np.concatenate([np.linspace(0, .84, 14), [.90, .95, .98, 1.0]])


def skirt(k, off=0.0):
    zl = 1.20 - .235 * dr * (.72 + .28 * cos(2 * a + .4)) + .035 * cos(a)       # the hem of drops
    z1 = 1.40                                                            # above this the folds are level
    z = WZ + .015 + (z1 - WZ) * (k / .66) ** 1.12 if k <= .66 else z1 + (zl - z1) * ((k - .66) / .34)
    d = WZ - np.asarray(z)
    flare = np.interp(d, [-.02, .05, .15, .30, .50, .70, .90, 1.15], [0, .055, .135, .235, .345, .435, .515, .600])
    r = R0 * (1 - .15 * min(k * 2, 1)) + flare
    r = (r ** 9 + ((wallr(np.asarray(z)) + .062) * smoothstep(k, .05, .80)) ** 9) ** (1 / 9)
    fold = .018 * smoothstep(k, .10, .60) * cos(NW * a)
    lip = .026 * dr * float(np.exp(-((k - .955) / .05) ** 2))
    rr = r + fold + lip + off
    return np.stack([rr * sin(a), CY + (m.P['waist'][1] - CY) * smoothstep(k, .45, 0) - rr * cos(a), np.broadcast_to(z, a.shape)], 1)


rows = [skirt(k) for k in kk] + [skirt(1.0, -.020) - A(0, 0, -.004)] + [skirt(k, -.036) for k in (.95, .85, .72)]
g = rings(rows)
K = np.repeat(np.concatenate([kk, [1], [.95, .85, .72]]), NS)
g.col[:, :3] = ramp([(0, P1), (.35, P2), (.7, P1), (1, P0)], np.clip(K + .10 * np.tile(cos(NW * a), len(rows)) * smoothstep(K, .1, .5), 0, 1))
g.w = ('map', {'hips': 1 - smoothstep(K, .0, .42), 'gown': smoothstep(K, .0, .42)}, 0)
m.add(g.use('gem'))
P = skirt(.40, .012); a_ = a                                             # garlands of cream pearls across the bell
for j in range(NW):
    x = np.linspace(0, 1, 9)
    ix = 2 * pi * (j - .5 + x) / NW
    kz = .44 + .16 * np.sin(pi * x)
    pts = []
    for q, k in zip(ix, kz):
        S = skirt(k, .020); i = int(round((q % (2 * pi)) / (2 * pi) * NS)) % NS
        pts.append(S[i])
    pts = np.array(pts)
    m.add(cord(pts, np.tile(A(sin(2 * pi * j / NW), -cos(2 * pi * j / NW), .4), (9, 1)), .012, 1, False, None, GOLD, 6), 'gown')
    m.add(ball(.028, 10, 7).move(*pts[0]).paint(C2).use('bone'), 'gown')
    m.add(ball((.021, .021, .034), 10, 7).move(*(pts[4] - UP * .035)).grad(W0, W2, 'z').use('gem'), 'gown')
# waist: a girdle of gold with a drop of ice
m.belt(102.4, .14, .085, GOLD, trim=F2, tilt=0, thick=.045, mat='metal')
o = m.torso(np.zeros(1), 102.4, np.array([.150 * U]))[0]
stone((o, FRONT, None), .095 * U, 'hips')

# ---------------------------------------------------------------- the sceptre: a fountain that froze
g_, ax, pn = m.grip[-1]
sd_ = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd_ * x * U + pn * y * U + ax * z * U
m.bone('sceptre', B(0, 0, .2), B(0, 0, 2.8), 'hand.R')
TOP = 2.75
m.add(tube([B(0, 0, -1.55), B(0, 0, -.5), B(0, 0, .6), B(0, 0, TOP - .3)], [.040 * U, .052 * U, .052 * U, .062 * U], 14, 3, sharp=180).paint(GOLD).use('metal'), 'sceptre')
t = np.linspace(0, 1, 36)                                                # a thread of ice winds up the shaft
m.add(cord(np.array([B(.066 * cos(x * 22), .066 * sin(x * 22), -1.2 + (TOP + .9) * x) for x in t]), np.array([sd_ * cos(x * 22) + pn * sin(x * 22) for x in t]), .020 * U, 1, False, None, W1, 6, 'gem'), 'sceptre')
for zz, r_, w in ((-1.52, .05, .055), (-.42, .058, .036), (.42, .058, .036), (TOP - .52, .070, .044)):
    m.add(cord(np.array([B(r_ * cos(x), r_ * sin(x), zz) for x in ANG[::2]]), np.array([sd_ * cos(x) + pn * sin(x) for x in ANG[::2]]), w * U, 1, True, None, P1 if abs(zz) < 1 else GOLD, 8, 'gem' if abs(zz) < 1 else 'metal'), 'sceptre')
m.add(lathe([(0, 0), (.05, .10), (.075, .20), (.055, .32), (0, .42)], 16, 3, 180).scale(U).aim(B(0, 0, -1.55), -ax, sd_).grad(W0, W2, tuple(ax)).use('gem'), 'sceptre')
bowl = lathe([(.05, -.34), (.10, -.30), (.24, -.16), (.36, .02), (.385, .07), (.35, .07), (.22, -.06), (0, -.12)], 36, 3, 180).scale(U)
m.add(bowl.aim(B(0, 0, TOP), ax, sd_).grad(P0, P2, tuple(ax)).use('gem'), 'sceptre')
m.add(cord(np.array([B(.375 * cos(x), .375 * sin(x), TOP + .075) for x in ANG]), np.array([sd_ * cos(x) + pn * sin(x) for x in ANG]), .034 * U, 1, True, None, GOLD, 8), 'sceptre')


def splash(r0, r1, z0, high, lobes, drop, col=(W0, W1, W2), n=5):
    """Water thrown up from the bowl and frozen as it opened: a crown whose points end in round drops."""
    a = np.linspace(0, 2 * pi, lobes * n, endpoint=False)
    pt = (.5 + .5 * cos(lobes * a)) ** 1.6                               # 1 on a point, 0 between two
    def row(t, off=0.0):
        r = r0 + (r1 - r0) * (t ** 1.7) * (1 + .10 * pt * t) + off
        z = z0 + high * (.56 * t + .44 * t * pt)
        return np.array([B(r[i] * cos(a[i]), r[i] * sin(a[i]), TOP + z[i]) for i in range(len(a))])
    T = np.linspace(0, 1, 8)
    g = rings([row(np.full(len(a), t)) for t in T] + [row(np.full(len(a), t), -.035) for t in T[::-1][:7]])
    t = np.repeat(np.concatenate([T, T[::-1][:7]]), len(a))
    g.col[:, :3] = ramp([(0, col[0]), (.55, col[1]), (1, col[2])], np.clip(t * (.72 + .28 * np.tile(pt, 15)), 0, 1))
    m.add(g.use('gem'), 'sceptre')
    top = row(np.full(len(a), 1.0), -.015)
    for k in range(lobes):
        c = top[k * n]
        e = unit(c - B(0, 0, TOP + z0))
        m.add(ball((drop * U, drop * U, drop * 1.25 * U), 10, 7).aim(c + e * drop * .7 * U, e, sd_).paint(col[2]).use('gem'), 'sceptre')


n0 = len(m.parts)
splash(.20, .86, -.04, .98, 8, .070)
splash(.13, .44, .10, 1.28, 6, .056, ('#5fc0f0', '#bfeaff', '#ffffff'))
q = np.linspace(0, 1, 9)
m.add(tube(np.array([B(0, 0, TOP - .05 + 1.95 * x) for x in q]), .115 * U * np.array([1.0, .9, .78, .66, .56, .50, .72, .62, .08]), 12, 2, sharp=180).grad(W0, W2, tuple(ax)).use('gem'), 'sceptre')
lighter(n0, .72)

# ---------------------------------------------------------------- posture
def pose(p, sc, tip, palm, left, thumb=(.70, .70, .1), up=(-.15, -.20, 1), lpole=(.9, .5, -.7), pole=(-.9, .5, -.7)):
    """Sceptre hand at sc, its shaft along tip; the open left hand at `left`, its thumb and its palm looking where told."""
    m.hold(p, -1, sc, tip, palm, pole)
    m.hold(p, 1, left, thumb, up, lpole)
    return p


at_ = lambda t, f, d: d if t is None else float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))
WAIST = m.P['waist']


def wear(open_=None, front=None, spin=None, size=None):
    """What she carries with her on every frame: the gown stands on the ground and stretches to her waist; the two halves of the halo stand upright behind
    her head. open_: how far they are parted (1 as at rest); front: 0 behind the head, 1 before the breast."""
    def live(a, f):
        w = 2 * pi * f / a.L
        q = np.array(a.at('hips', WAIST))
        a.put('gown', (q[0] * .6, q[1] * .6, 0), None, (1, q[2] / WAIST[2], 1))
        h = np.array(a.at('head', m.HC)) + (HC_ - m.HC)
        b = np.array(a.at('chest', m.P['chest'])) + A(0, -.62, .05)
        k = at_(front, f, 0.0)
        for s_, nm in ((1, 'haloL'), (-1, 'haloR')):
            o = at_(open_, f, 1.0)
            p_ = h * (1 - k) + b * k + A(s_ * (.035 * o), 0, s_ * (.055 + .012 * sin(w)) * o)
            a.put(nm, p_, quat((-4 * (1 - k), at_(spin, f, 0) + (8 + 1.5 * sin(w)) * o, 0)), at_(size, f, 1.0))
    return live


def upright(turn=0.0, lean=0.0, head=0.0, weight=1):
    p = m.stand(weight, turn, 1.0, head)
    p['hips']['loc'] = (.05 * U * weight, 0, -.02 * U)
    p['spine'] = tuple(A(*p['spine']) + A(lean, 0, 0))
    return p


READY = pose(upright(-4, 0, 6), (-.84, -.52, 2.02), (-.14, -.08, 1), (.8, -.4, 0), (.80, -.66, 2.12))
BREATH = pose(upright(-2, -1.5, 3), (-.85, -.53, 2.045), (-.15, -.10, 1), (.8, -.4, 0), (.81, -.67, 2.16))
for nm, s_ in (('haloL', 1), ('haloR', -1)):                             # the stance itself carries the halo upright too
    M_ = m._D(READY, 'chest')
    h = np.array(m._D(READY, 'head') @ Vector(m.HC)) + (HC_ - m.HC) + A(s_ * .035, 0, s_ * .055)
    READY[nm] = dict(rot=deg(M_.to_quaternion().inverted() @ quat((-4, 8, 0))), loc=tuple(M_.inverted() @ Vector(h) - Vector(HC_)))
m.stance({k: v for k, v in READY.items()})


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


PRO = spline(np.array([(.42, 0, 0), (.20, 0, .26), (.05, 0, .58), (-.03, 0, .88), (-.18, 0, 1.10), (-.42, 0, 1.17), (-.62, 0, 1.02), (-.66, 0, .84)]), 2)      # a breaking wave from the side
CREST = []
YS = (-1.75, -2.60, -3.50, -4.45, -5.45, -6.40)
for i, y in enumerate(YS):                                               # six waves of sugar glass, each higher than the last
    n = fxb(f'fx_wave{i}', (0, y, 0))
    wd, hg = .85 + .20 * i, .74 + .165 * i
    u = np.linspace(-1, 1, 19)
    k = (1 - np.abs(u) ** 2.6) ** .75 * (1 + .07 * cos(5 * u * pi / 2 + i))
    k = np.maximum(k, .02)
    V = np.array([[(x * wd, y + .30 * x * x + PRO[j, 0] * hg * (.35 + .65 * kk), PRO[j, 2] * hg * kk) for x, kk in zip(u, k)] for j in range(len(PRO))])
    nr = len(PRO)
    g = Geo(V.reshape(-1, 3), [(a * 19 + b, a * 19 + b + 1, (a + 1) * 19 + b + 1, (a + 1) * 19 + b) for a in range(nr - 1) for b in range(18)], sharp=180)
    t = np.repeat(np.linspace(0, 1, nr), 19); uu = np.tile(u, nr)
    ribs = np.abs(cos(uu * pi * 4.5)) ** 10
    g.col[:, :3] = ramp([(0, '#ff8fc2'), (.35, '#9fdcff'), (.75, '#dff6ff'), (1, '#ffffff')], np.clip(t + .12 * ribs, 0, 1))
    g.col[:, 3] = np.clip(.34 + .46 * t ** 2 + .35 * ribs * t, 0, .95)
    m.add(g.use('fx'), n)
    m.add(cord(V[-1], np.tile(FRONT, (19, 1)), (.030 + .006 * i) * np.minimum(1, .25 + 3 * k ** 2), 1, False, None, '#ffffff', 8, 'gem'), n)      # its lip
    for b in range(4, 16, 5):                                            # drops along the lip
        m.add(ball((.030 + .006 * i,) * 3, 9, 6).move(*(V[-1][b] + A(0, -.03, -.07 - .02 * (b % 2)))).grad(W1, '#ffffff').use('gem'), n)
    CREST.append(n)
END = A(0, -6.45, 1.35)
fxb('fx_star', END)
m.add(star(1.9, 6, .11, '#ffffff', '#ffc9de').aim(END, (0, .8, .6), UP).move(0, .3, .2), 'fx_star')
fxb('fx_ring', (0, -6.2, .06))
m.add(disc_ring(1.6, .26, 72, '#ffffff', '#8fdcff', 1, 0).move(0, -6.2, .06), 'fx_ring')
SHARD = []
for i in range(10):
    n = fxb(f'fx_shard{i}', END)
    b = 2 * pi * i / 10 + .2
    SHARD.append(A(cos(b) * (.95 + .3 * (i % 3)), .25 - .3 * (i % 3), sin(b) * .8 + .45))
    g = petal(END - UP * .16, UP, FRONT, .34 if i % 2 else .26, .19, 30, bud(8, .85, .4, .5), .020, -.2, 10)
    m.add(g.grad(*((W1, '#ffffff') if i % 3 else (P1, '#fff0f6')), 'z').use('gem'), n)
fxb('fx_cast', (0, 0, 0))                                                # light at the head of the sceptre
m.add(star(.95, 8, .16, '#ffffff', '#9fe6ff').rot(90, 0, 0), 'fx_cast')
m.add(disc_ring(.62, .08, 48, '#ffffff', '#8fdcff', .95, 0).rot(90, 0, 0), 'fx_cast')
fxb('fx_floor', (0, 0, .05))
m.add(disc_ring(1.62, .20, 80, '#ffffff', '#ffce66', .95, 0).move(0, 0, .05), 'fx_floor')
m.add(disc_ring(1.80, .05, 80, '#ffffff', '#ffb0d2', .9, .2).move(0, 0, .05), 'fx_floor')
GLASS = []
TINT = (('#ff8fc2', '#ffd9ea'), ('#ffb84f', '#fff0c4'), ('#7fd2ff', '#e4f7ff'))
for i in range(7):                                                       # the windows of the palace, that step out and close before her
    b0 = math.radians(-81 + 27 * i)
    r_, s_ = A(sin(b0), -cos(b0), 0), A(cos(b0), sin(b0), 0)
    o = r_ * 1.62
    n = fxb(f'fx_glass{i}', o, UP, .6)
    hw, hg = .345, 2.55 + .55 * cos(b0 * 1.05)
    t = np.linspace(0, 1, 13); ar = .30
    w = np.where(t < 1 - ar, 1, np.maximum(1 - np.maximum((t - 1 + ar) / ar, 0) ** 1.75, .015))
    x = np.linspace(-1, 1, 9)
    V = np.array([o + s_ * (q * hw * w[j]) + r_ * (.05 * (1 - (q * w[j]) ** 2)) + UP * (hg * t[j] + .02) for j in range(13) for q in x])
    g = Geo(V, [(a * 9 + b, a * 9 + b + 1, (a + 1) * 9 + b + 1, (a + 1) * 9 + b) for a in range(12) for b in range(8)], sharp=180)
    c0, c1 = TINT[i % 3] if i != 3 else TINT[1]
    tt, xx = np.repeat(t, 9), np.tile(x, 13)
    dia = np.abs(((tt * 6 + np.abs(xx) * .8) % 1) - .5) * 2
    g.col[:, :3] = ramp([(0, c0), (1, c1)], np.clip(.15 + .75 * tt * (.6 + .4 * dia), 0, 1)); g.col[:, 3] = .46 + .22 * dia
    m.add(g.use('fx'), n)
    V = V.reshape(13, 9, 3)
    P = np.vstack([V[:, 0], V[::-1, -1][1:]])
    m.add(cord(P, np.tile(r_, (len(P), 1)), .042, 1, False, None, GOLD, 6), n)
    for q in (2, 6):
        m.add(cord(V[:10:3, q] + r_ * .01, np.tile(r_, (4, 1)), .018, 1, False, None, F2, 5), n)
    for j in (3, 6, 9):
        m.add(cord(V[j] + r_ * .012, np.tile(r_, (9, 1)), .019, 1, False, None, F2, 5), n)
    m.add(ball((.085, .085, .11), 14, 9).move(*(V[-1, 4] + UP * .10)).grad(W1, '#ffffff', 'z').use('gem') if i % 2 else ball(.075, 14, 9).move(*(V[-1, 4] + UP * .07)).paint(GOLD).use('metal'), n)
    x_ = np.linspace(0, 2 * pi, 18, endpoint=False)
    c = o + r_ * .065 + UP * hg * .80
    m.add(cord(c + (np.outer(cos(x_), s_) + np.outer(sin(x_), UP)) * .150, np.tile(r_, (18, 1)), .020, 1, True, None, F2, 5), n)
    GLASS.append((n, b0))

# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 30, 72), wear(), loop=True, step=3)


def head_of(p, z=TOP + .5):
    """Where the fountain is in a pose."""
    return np.array(m._D(p, 'sceptre') @ Vector(B(0, 0, z)))


def lean(p, spine, chest, head):
    for b, v in (('spine', spine), ('chest', chest), ('head', head)):
        p[b] = tuple(A(*p[b]) + A(*v))
    return p


ATT, HIT = 72, 40
GATHER = pose(lean(upright(-16, 0, 14), (-3, 0, -6), (-5, 0, -8), (2, 0, 6)), (-.92, -.10, 2.42), (-.30, .42, .86), (.8, -.3, 0), (.52, -.86, 2.30), (.75, .2, .62), (-.55, -.5, .65))
RAISE = pose(lean(upright(-10, 0, 8), (-5, 0, 0), (-8, 0, -4), (4, 0, 4)), (-.52, -.30, 2.98), (-.06, .10, 1), (.7, -.7, 0), (.86, -.40, 2.52), (.5, .5, .7), (-.6, -.3, .7), pole=(-1, .3, -.2))
CAST = pose(lean(upright(12, 0, -6), (7, 0, 4), (9, 0, 8), (-8, 0, -6)), (-.36, -.98, 2.36), (.05, -.86, .50), (.6, -.1, -.8), (.98, .10, 2.10), (.3, .9, .2), (-.2, .1, 1), pole=(-1, .2, -.4))
CAST2 = pose(lean(upright(13, 0, -6), (8, 0, 4), (10, 0, 9), (-9, 0, -6)), (-.35, -1.00, 2.33), (.05, -.88, .46), (.6, -.1, -.8), (.99, .14, 2.12), (.3, .9, .2), (-.2, .1, 1), pole=(-1, .2, -.4))
K = m.blink({}, 60)
hr, hc = head_of(RAISE), head_of(CAST)
show(K, 'fx_cast', (13, .15, tuple(hr), (0, 0, 0)), (18, 1.15, tuple(hr), (0, 30, 0)), (22, .75, tuple(hr), (0, 45, 0)), (26, 1.35, tuple(hc), (0, 70, 0)), (31, .5, tuple(hc), (0, 90, 0)), (34, 0, tuple(hc), (0, 100, 0)))
show(K, 'fx_floor', (14, .3), (22, 1.0), (28, 1.18), (33, 0))
for i, n in enumerate(CREST):
    f = 23 + int(round(3.0 * i))
    show(K, n, (f, (.75, .05, .75), (0, .45, 0)), (f + 4, (1.0, 1.08, 1.0), (0, .05, 0)), (f + 8, (1.05, .92, 1.0), (0, -.22, 0)), (f + 13, (1.08, .04, 1.1), (0, -.45, 0)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.15), (HIT + 6, .7), (HIT + 9, 0))
show(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.3), (HIT + 10, 1.6), (HIT + 12, 0))
for i, d in enumerate(SHARD):
    show(K, f'fx_shard{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.3, tuple(d), (80, 50 * i, 40)), (HIT + 14, 1.1, tuple(d * [1.35, 1.35, 1] - A(0, 0, .30)), (170, 80 * i, 90)), (HIT + 22, 0, tuple(d * [1.6, 1.6, 1] - A(0, 0, 1.0)), (250, 100 * i, 130)))
m.play('attack', ATT, {9: GATHER, 17: RAISE, 21: RAISE, 26: CAST, HIT + 6: CAST2}, K, wear({0: 1, 18: 2.2, 26: .3, 34: .6, 52: 1.2, ATT: 1}, None, {0: 0, 18: -10, 27: 14, 48: 4, ATT: 0}, {0: 1, 18: 1.05, 26: 1.14, 40: 1.05, ATT: 1}), hit=HIT)

DEF, GA, GB = 68, 16, 49
WARD = pose(lean(upright(0, 0, 0), (2, 0, 0), (4, 0, 0), (0, 0, 0)), (-.26, -.80, 2.12), (.10, -.06, 1), (.75, .6, 0), (.40, -.84, 2.36), (.92, .1, .35), (-.1, -.96, .25), pole=(-1, .2, -.5))
PUSH = pose(lean(upright(0, 0, 0), (-2, 0, 0), (0, 0, 0), (3, 0, 0)), (-.26, -.72, 2.10), (.10, -.02, 1), (.75, .6, 0), (.40, -.76, 2.36), (.92, .1, .35), (-.1, -.96, .25), pole=(-1, .2, -.5))
K = m.blink({}, 30, 58, shut=.35)
for i, (n, b) in enumerate(GLASS):
    f = 4 + 2 * abs(i - 3)                                               # the middle one first, the others beside it
    tl = lambda v: tuple(v * x for x in (cos(b), sin(b), 0))             # leaning out from her
    show(K, n, (f, (.7, .03, .7), (0, 0, 0), tl(0)), (f + 6, (1.0, 1.06, 1.0), (0, 0, 0), tl(0)), (max(GA + 2, f + 8), 1.0, (0, 0, 0), tl(0)), (28, 1.0, (0, 0, 0), tl(0)), (31, 1.0, (0, 0, 0), tl(-6)), (37, 1.0, (0, 0, 0), tl(0)),
         (GB + abs(i - 3), 1.0, (0, 0, 0), tl(0)), (GB + 7 + abs(i - 3), (.8, .03, .8), (0, 0, 0), tl(0)))
show(K, 'fx_floor', (4, .3), (GA, 1.0), (28, .98), (32, 1.22), (38, 1.0), (GB + 2, 1.0), (GB + 9, 0))
m.play('defend', DEF, {12: WARD, 28: WARD, 32: PUSH, 38: WARD, GB: WARD}, K, wear({0: 1, 12: .1, 28: .1, 32: .8, 38: .1, GB: .1, DEF: 1}, None, None, {0: 1, 14: 1.10, GB: 1.10, DEF: 1}), guard=(GA, GB))

# summon: she sits curled round the ring of light, the palace folded beneath her; it rises storey by storey, the ring lifts behind her head and breaks in two
SUM = 64
DROP = -1.12


def sunk(p, dz):
    """The same pose with the whole of her let down by dz; the hands go with her."""
    p['hips'] = dict(rot=p['hips']['rot'], loc=tuple(A(*p['hips']['loc']) + A(0, 0, dz)))
    return p


def curled(dz, bend, sc, tip, left, thumb, up):
    return pose(sunk(lean(upright(0, 0, 0), (22 * bend, 0, 0), (24 * bend, 0, 0), (26 * bend, 0, 0)), dz), sc, tip, (.8, -.5, 0), left, thumb, up, lpole=(1, .2, -.4), pole=(-1, .2, -.4))


CURL = curled(DROP, 1.0, (-.50, -.66, 1.06), (-.42, -.12, .90), (.42, -.88, .98), (.2, -.2, 1), (-1, .1, .2))
RISE = curled(DROP * .35, .35, (-.66, -.62, 1.72), (-.30, -.10, 1), (.66, -.78, 1.86), (.5, .3, .8), (-.8, -.2, .5))
OPEN = pose(lean(upright(-6, 0, 4), (-6, 0, 0), (-9, 0, 0), (-4, 0, 0)), (-.96, -.24, 2.42), (-.26, .05, 1), (.8, -.4, 0), (.96, -.22, 2.46), (.6, .75, .2), (-.35, -.25, .9))
K = {}
for f_, v in ((0, .06), (16, .06), (26, 1.3), (38, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_floor', (10, .3), (22, 1.0), (34, 1.12), (42, 1.4), (45, 0))
hr = head_of(OPEN)
show(K, 'fx_cast', (37, .15, tuple(hr), (0, 0, 0)), (42, 1.1, tuple(hr), (0, 30, 0)), (47, .6, tuple(hr), (0, 45, 0)), (51, 0, tuple(hr), (0, 55, 0)))
for i, d in enumerate(SHARD):
    o_ = A(0, -.1, 3.0) - END
    d = d * [.95, .9, .75]
    show(K, f'fx_shard{i}', (36, .3, tuple(o_), (0, 0, 0)), (43, .9, tuple(o_ + d), (80, 50 * i, 40)), (51, .8, tuple(o_ + d * 1.3 - A(0, 0, .35)), (170, 80 * i, 90)), (60, 0, tuple(o_ + d * 1.5 - A(0, 0, 1.2)), (250, 100 * i, 130)))
m.play('summon', SUM, {0: CURL, 12: CURL, 26: RISE, 38: OPEN, 45: OPEN, SUM: READY}, K,
       wear({0: 0, 32: 0, 39: 2.4, 48: 1.3, SUM: 1}, {0: 1, 14: 1, 32: 0, SUM: 0}, {0: -180, 14: -120, 34: 0, SUM: 0}, {0: .62, 14: .70, 32: 1.05, 39: 1.15, SUM: 1}))


def dress():
    """Cut the garments now and thin what the tailor made finer than such smooth forms need."""
    for f in [m, *m._forms]:
        n0 = len(m.parts); f._dress()
        for k in range(n0, len(m.parts)):
            n = sum(len(q) - 2 for q in m.parts[k].f)
            if n > 500:
                one, rest = m.parts[k], m.parts
                m.parts = [one]; lighter(0, .46 if f is m else .34); m.parts = rest


def cost():
    import collections
    a = collections.Counter()
    for q in m.parts:
        a[(q.mat[:5], '/'.join(sorted(q.w[1]))[:24], q.sharp < 180)] += sum(len(f) - 2 for f in q.f)
    print(a.most_common(26))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 6), ('body', 155, 8), ('head', 25, 3), ('chest', 20, 4))
        if os.environ.get('VIEWS'):                                      # close looks: x,y,z,width,yaw,pitch;...
            v = [((q[:3], q[3]), q[4], q[5]) for q in (tuple(map(float, x.split(','))) for x in os.environ['VIEWS'].split(';'))]
        dress()
        cost()
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        dress()
        m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-3, zoom=1.09, shift=(-.012, -.014)), ao_tint='#7a2a4a', ao=0 if '--draft' in sys.argv else .5, soft=1)

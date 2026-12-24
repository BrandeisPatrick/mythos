"""Shizuren, Blade of the New Moon: a shadow warrior sealed in midnight lacquer and cloth. A silver crescent crowns the deep hood, a pale mask covers
the face below two cold lights, a scarf longer than she is tall trails behind, and the sword in her right hand is a sliver of the moon itself.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

_kit_ring = ring

m = Human('shizuren', 'Shizuren, Blade of the New Moon', H=2.4, build='f', attribute='DARK', type='Warrior', level=5, atk=2200, defense=1500,
          range='melee', reach=3.4, deck='Shadow', role='medium', accent='#a9c8ff',
          lore='On nights without a moon the watchmen count their lanterns twice, for she carries the missing light at her side. '
               'Nobody has seen her draw it; they have only seen the sky grow dark, and then the house.')
U = m.U
N0, N1, N2, N3 = '#17153a', '#2f2d66', '#4f4c9c', '#8f90dc'              # midnight indigo, dark to light
SIL, SIL2, PALE = '#d5dcee', '#8d97bd', '#eef2ff'                       # silver, its shade, moon white
INK, RED, RED2 = '#0d0c1c', '#c9303a', '#7c1526'
MOON, GL = '#dcecff', 'glow:#a9d0ff'

m.hands(left=196, right=232)
for q, (a_, b_) in {-1: (.155, -.205), 1: (-.145, -.150)}.items():          # hilt and sheath lie where the closed fingers really meet
    g_, ax, pn = m.grip[q]
    m.grip[q] = (g_ + np.cross(ax, pn) * a_ * U + pn * b_ * U, ax, pn)
m.suit(INK, lines=False)


def edged(o, d, nr, L, W, bend=0.0, shape=None, thick=.026, cup=-.24, sides=16, curl=0.0, crest=0.0, cols=(N0, N1, N2), r=.0105, bone=None, close=False):
    """A lacquer plate with a rolled silver edge of its own: crisp, whatever the size."""
    g = petal(o, d, nr, L * U, W * U, bend, shape, thick * U, cup, sides, curl, crest)
    n = (len(g.v) - 2) // sides
    G = g.v[:n * sides].reshape(n, sides, 3)
    l, r_ = G[:, 0], G[:, sides // 2]
    ctr = G.mean(1)
    rim = np.vstack([l, r_[::-1]])
    out_ = np.vstack([l - ctr, (r_ - ctr)[::-1]])
    nn = np.vstack([np.cross(np.gradient(ctr, axis=0), r_ - l)] * 1)
    nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
    nn *= np.sign(nn @ np.asarray(nr, float))[:, None]
    tone(g, [(0, cols[0]), (.55, cols[1]), (1, cols[2])], cols[0])
    c = cord(rim, np.vstack([nn, nn[::-1]]) + out_ * .001, r * U, .9, close, None, SIL)
    m.add(g.use('bone'), bone)
    m.add(c, bone)
    return G


def line(S, pts, off=.03, r=.009, col=SIL, back=False, mirror=False, ends=.25, n=None):
    """Fine raised line work on the body or a head cover: smoother than draw(), thin at both ends. pts in cm as seen from the front."""
    Q = spline(np.array([(x, 0, z) for x, z in pts], float), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = n or int(np.clip(d[-1] * 2.6, 14, 90))
    Q = np.stack([np.interp(np.linspace(0, d[-1], n), d, Q[:, i]) for i in range(3)], 1)
    for sx in ((1, -1) if mirror else (1,)):
        h = [S.spot(sx * x + .017, z + .011, back) for x, _, z in Q]       # never exactly along an edge
        h = [x for x in h if x is not None]
        if len(h) < 6:
            print('  a line misses the surface', pts[0]); continue
        P, N, Wt = (np.array([x[i] for x in h]) for i in range(3))
        for _ in range(3):
            P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .7
        k = np.linspace(0, 1, len(P))
        g = cord(P + N * off * U, N, r * U * np.minimum(1, ends + 5 * np.minimum(k, 1 - k)), .8, False, Wt, col)
        m._put(g, g.cordw)


def curl(S, x, z, R, turn_=0, flip=1, coils=1.3, tail=1.6, **kw):
    """A tendril that rolls into a spiral at x, z; its tail leaves towards `turn_` degrees."""
    a = np.linspace(0, 2 * pi * coils, 30)
    q = R * (.10 + .90 * (a / a[-1]) ** 1.25)
    b = math.radians(turn_) + flip * (a - a[-1])
    P = [(x + i * cos(j), z + i * sin(j)) for i, j in zip(q, b)]
    e, dd, o = np.array(P[-1]), np.array([-sin(b[-1]), cos(b[-1])]) * flip, np.array([cos(b[-1]), sin(b[-1])])
    P += [tuple(e + dd * R * k + o * R * .45 * k * k) for k in np.linspace(.3, tail, 5)]
    line(S, P[::3] + P[-1:], **kw)


def stone(at, r, col, bone):
    """A small round stone in a silver ring, lighter in triangles than jewel()."""
    p, n, _ = at
    R = r * U
    m.add(_kit_ring(R * 1.10, R * .24, 20, 8).aim(p + n * R * .06, n).paint(SIL).use('metal'), bone)
    g = ball((R, R, R * .62), 16, 8)
    g.grad(tuple(np.array(rgb(col)) * .40), tuple(mix(col, '#ffffff', .45)), 'y')
    m.add(g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT).use('gem'), bone)


def moon(R, w, t_, a0=-212, a1=32, n=41, sx=1.0):
    """Points and half widths of a crescent in the XZ plane, horns up."""
    a = np.radians(np.linspace(a0, a1, n)); k = np.linspace(0, 1, n)
    b = sin(pi * k) ** .75
    return np.stack([R * sx * cos(a), 0 * a, R * sin(a)], 1), .010 * U + w * b, .008 * U + t_ * b


# ---------------------------------------------------------------- head: hood, crescent crown, pale half mask
H_ = m.hood((N0, N1), eye='#a4d4ff', trim=SIL, point=.20, open_=.96, cowl=False, slant=.52, folds=6)
veil = lambda c: lo(c.z - 151.4 - 6.0 * np.sqrt(np.maximum(1 - (c.ax / 7.4) ** 2, 0)) + 9.0 * smoothstep(c.y, 1, 9) + .9 * np.abs(cos(c.az * 3.0)) * (c.y > 0), c.z - 139)
H_.shell(veil, .048, lambda c: ramp([(0, N1), (.6, N2), (1, '#6a67bd')], .5 + .5 * cos(c.el * 7 + c.aa * 2.6)), SIL, mat='cloth', trim_r=.016, double=True,
         lift=lambda c: .016 * cos(c.el * 9 + c.aa * 3) * smoothstep(c.aa, .7, 1.4) * smoothstep(c.el, 1.0, .4))
for q in (1, -1):
    curl(H_, q * 8.0, 160.2, 1.5, 250 if q > 0 else -70, -q, off=.070, r=.010)
    curl(H_, q * 9.6, 157.4, 1.0, 60 if q > 0 else 120, q, off=.070, r=.008)
F = Form(m, _hk._helm_shape(m, keel=.075, muzzle=.075, wide=.94, brow=.0, top=.50, jaw=.30), 92, 50)
top = lambda c: 149.3 + .30 * c.ax - 2.2 * np.exp(-(c.ax / 1.5) ** 2) * -1
F.shell(lambda c: lo(top(c) - c.z, (1.18 - c.aa) * 9, c.z - 139.6), .030, lambda c: ramp([(0, SIL2), (.45, '#d9deef'), (1, PALE)], (c.z - 139) / 11), SIL, mat='bone', trim_r=.010, double=True)
for P_, r_, c_ in (([(6.7, 148.3), (5.2, 146.5), (3.3, 145.0), (1.5, 143.4)], .017, RED), ([(5.5, 146.0), (4.1, 144.3), (2.3, 142.7)], .013, RED), ([(6.4, 149.4), (4.2, 148.2), (1.6, 147.6)], .008, SIL)):    # painted fangs
    line(F, P_, off=.072, r=r_, col=c_, mirror=True, ends=.15)
line(F, [(0, 151.6), (0, 149), (0, 145.6)], off=.046, r=.008)
# the crown: a moon that lies on its back, a stone in its cradle, set on a band that follows the hood
def over(phi, off=.06, side=0.0):
    """Point and normal on the middle of the hood: phi 0 = brow, 90 = top, 180 = nape."""
    d = unit(A(side, -cos(math.radians(phi)), sin(math.radians(phi))))
    i = int(np.argmax(((H_.V - m.HC) / np.linalg.norm(H_.V - m.HC, axis=1, keepdims=True)) @ d))
    r = np.linalg.norm(H_.V[i] - m.HC)
    return m.HC + d * (r + off * U), unit(H_._n[i] * .4 + d * .6)


for k, (ph, W, L) in enumerate(((152, .50, .50), (124, .56, .50), (96, .58, .48), (70, .52, .44))):    # a spine of plates from brow to nape
    o, n_ = over(ph - 8, .072 + .012 * k)
    e, _ = over(ph + 24, .085 + .012 * k)
    edged(o, e - o, n_, L, W, 26, bud(12, .55, .62, .50), .034, -.30, 14, 0, .035 * U, bone='head', r=.013)
for k, ph in enumerate((74, 104, 134)):
    o, n_ = over(ph, .125 + .008 * (2 - k))
    stone((o, n_, None), .042, RED if k == 1 else '#8fb8ff', 'head')
th = np.radians(np.linspace(-212, 32, 45))
k = np.linspace(0, 1, 45)
R_ = .52 * U
CC = m.HC + A(0, -.690, .760) * U
tilt = np.array(Euler((math.radians(-8), 0, 0)).to_matrix())
Pc = np.stack([R_ * 1.12 * cos(th), 0 * th, R_ * sin(th)], 1) @ tilt.T + CC
w = sin(pi * k) ** .75
g = sweep(Pc, FRONT @ tilt.T, U * (.012 + .108 * w), U * (.010 + .026 * w), 0, 18, U * .016 * w, True, .85)
tone(g, [(0, PALE), (.5, SIL), (1, PALE)])
m.add(g.use('metal'), 'head')
g = sweep(Pc[8:-8] + (FRONT @ tilt.T) * .034 * U, FRONT, U * .022 * w[8:-8], .010 * U, 0, 10)
m.add(g.paint(MOON).use(GL), 'head')
m.jewel((CC + A(0, -.030, -R_ / U + .150) * U, FRONT, None), .070, '#8fb8ff', SIL, 8, 1.25, 'head')
for q in (1, -1):                                                        # cords with red tassels at the temples
    a_ = H_.spot(q * 8.9, 153.4)
    stone((a_[0] + a_[1] * .10 * U, a_[1], None), .064, RED, 'head')
    p0 = a_[0] + a_[1] * .11 * U
    b = m.chain('cordL' if q > 0 else 'cordR', [p0, p0 + A(q * .04, -.03, -.42) * U, p0 + A(q * .05, -.02, -.95) * U], 'head')
    m.soft.append(dict(bones=b, w=.7, gain=.8, amp=3, phase=q, most=40))
    m.add(rod([p0, p0 + A(q * .04, -.03, -.35) * U, p0 + A(q * .05, -.03, -.62) * U], .014 * U, 8, 5).paint(RED).use('cloth'), bones=b)
    m.add(ball(.040 * U, 14, 9).move(*(p0 + A(q * .05, -.03, -.62) * U)).paint(SIL).use('metal'), b[1])
    m.add(lathe([(.012 * U, 0), (.045 * U, -.03 * U), (.058 * U, -.18 * U), (.050 * U, -.30 * U), (0, -.29 * U)], 16, 3, 180).move(*(p0 + A(q * .05, -.03, -.64) * U)).grad(RED2, RED, 'z').use('cloth'), b[1])

# ---------------------------------------------------------------- body: wrapped tunic, lacquered rows, sash
lap = lambda c, s_: s_ * c.x - 5.6 + (136 - c.z) * .37                      # where the crossing edge runs
m.shell(lambda c: lo(c.trunk + 2, c.z - 95, 135.2 - c.z), .022, lambda c: ramp([(0, N0), (1, N1)], (c.z - 95) / 38), SIL, mat='cloth', trim_r=.008)
for s_, off in ((-1, .040), (1, .054)):                                   # two pale lapels, her left one on top
    m.shell(lambda c, s_=s_: lo(1.55 - np.abs(lap(c, s_)), -c.y + 2.5, 137 - c.z, c.z - 121, (c.z - 125.5) if s_ < 0 else 9), off, lambda c: ramp([(0, '#b9c1df'), (1, PALE)], (c.z - 106) / 30), SIL, trim_r=.006, mat='cloth', relax=4)
up_ = lambda c: 126.0 + 1.2 * smoothstep(c.ax, 0, 6) - .075 * np.maximum(c.ax - 3, 0) ** 1.6 + .5 * (c.y > 0) - c.z
m.shell(lambda c: lo(c.z - 96.5 + .30 * np.maximum(9 - c.ax, 0) * (c.y < 0), up_(c), c.trunk + 2), .062, lambda c: ramp([(0, N0), (.55, N1), (1, N2)], (c.z - 96) / 30), SIL, mat='bone', trim_r=.013, relax=12, double=True)
for k in range(4):                                                      # its rows are drawn in silver
    m.seam(lambda c, k=k: c.z - (99.8 + 3.3 * k) + .22 * np.maximum(9 - c.ax, 0) * (c.y < 0), lambda c: c.trunk + 1.5, .072, SIL, .0075)
curl(m, 6.6, 119.2, 2.3, 200, 1, mirror=True, off=.076, r=.011)
curl(m, 4.2, 114.6, 1.3, 150, -1, mirror=True, off=.076, r=.009)
line(m, [(1.6, 121.4), (5, 123.4), (9.4, 122.6)], off=.076, r=.009, mirror=True)
p, n, w_ = m.spot(0, 119.6)
m.jewel((p + n * .095 * U, unit(n + A(0, 0, .1)), w_), .078, '#8fb8ff', SIL, 12, 1.0)
# the back: a new moon in silver over the lacquer
bk = lambda x, z, off: (lambda s: (s[0] + s[1] * off * U, s[1], s[2]))(m.spot(x, z, True))
t = np.radians(np.linspace(-215, 35, 40))
pts = [bk(8.0 * cos(a), 116.5 + 8.0 * sin(a), .085) for a in t]
P, N, Wt = (np.array([x[i] for x in pts]) for i in range(3))
kk = sin(pi * np.linspace(0, 1, 40)) ** .75
g = sweep(P, N, U * (.012 + .080 * kk), .020 * U, 0, 14)
m.fit(g.paint(SIL).use('metal'))
s_ = m.spot(0, 118.5, True)
m.jewel((s_[0] + s_[1] * .095 * U, s_[1], s_[2]), .080, '#8fb8ff', SIL, 8)
m.belt(98.6, .30, .058, N0, SIL, thick=.040, mat='cloth')
m.belt(98.6, .060, .105, RED, None, thick=.030, mat='cloth')
f_ = m.torso(np.zeros(1), 98.6, np.array([.15 * U]))[0]
m.jewel((f_, FRONT, None), .090, '#8fb8ff', SIL, 0, 1, 'hips')

# ---------------------------------------------------------------- shoulders: hanging rows of lacquer under a domed cap
_sq = (np.linspace(0, 1, 9), np.array([.90, .96, 1.0, 1.0, 1.0, 1.0, .99, .93, .72]))
sq = _sq
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    S, E = m.P['shoulder'] * [q, 1, 1], m.P['elbow'] * [q, 1, 1]
    d = unit(E - S)
    ou = unit(A(q, -.10, .55)); ou = unit(ou - d * (ou @ d))
    for k in range(4):
        o = S + d * (.0 + .215 * k) * U + ou * (.30 - .012 * k) * U
        G = edged(o, unit(d + ou * .10), ou, .33, .98 - .055 * k, 0, sq, .034, -.62, 18, bone='upper' + n_, r=.013)
        for x in (3, 6):
            v = G[5, x]
            m.add(ball((.026 * U, .026 * U, .017 * U), 8, 5).aim(v, ou).paint(SIL).use('metal'), 'upper' + n_)
    m.pauldron(q, .45, (N0, N2), 1, SIL, None, 'bone', .72)
    c = S + unit(A(q * .62, 0, .80)) * (.45 * .72) * U - UP * .10 * U
    stone((c, unit(A(q * .62, 0, .80)), None), .085, '#8fb8ff', 'upper' + n_)

# ---------------------------------------------------------------- arms and legs
m.shell(lambda c: lo((c.up - .30) * 29, (.97 - c.up) * 29, c.arm + 1), .035, lambda c: ramp([(0, N1), (1, N0)], .5 + .5 * sin(c.up * 22)), None, lift=lambda c: .035 * sin(np.clip((c.up - .3) / .67, 0, 1) * pi) + .008 * sin(c.up * 44))
m.shell(lambda c: lo((c.fo - .20) * 24, (.98 - c.fo) * 24, c.arm), .034, lambda c: ramp([(0, N2), (.5, N1), (1, N0)], (c.fo - .2) / .8), SIL, mat='bone', double=True, trim_r=.012)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    for k, (aa, L, W) in enumerate(((-.75, .56, .24), (.75, .56, .24), (0, .80, .30))):
        o = m.limb('fore' + n_, np.array([.90]), np.array([aa + q * 1.2]), np.array([(.045 + .012 * (k == 2)) * U]))[0]
        e = m.limb('fore' + n_, np.array([.12]), np.array([aa + q * 1.2]), np.array([.10 * U]))[0]
        nr = unit(o - (m.P['wrist'] * [q, 1, 1] * .8 + m.P['elbow'] * [q, 1, 1] * .2))
        edged(o, e - o, nr, L, W, 2, bud(13, .8, .55, .45), .026, -.24, 14, 14, .012, bone='fore' + n_)
# wide trousers gathered under the knee
fold = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y) * 7)
m.shell(lambda c: lo((c.th - .06) * 40, (1.10 - c.th) * 40, c.leg + 4), .050, lambda c: ramp([(0, N0), (1, N1)], .5 + .5 * fold(c)), None,
        lift=lambda c: (.10 * sin(np.clip((c.th - .02) / 1.06, 0, 1) * pi) ** .8 + .016 * fold(c)))
m.shoes(N1, INK, trim=SIL)
m.shell(lambda c: lo((c.sh - .10) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.92 - c.sh) * 37, c.leg), .052, lambda c: ramp([(0, N2), (.5, N1), (1, N0)], c.sh), SIL, mat='bone', double=True, trim_r=.012)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.20]), np.array([0.]), np.array([.060 * U]))[0]
    for k, (aa, L, W) in enumerate(((-.60, .40, .26), (.60, .40, .26), (0, .58, .34))):
        dd = UP * cos(aa) + A(1, 0, 0) * sin(aa)
        edged(o - UP * .06 * U - FRONT * (.014 * (k < 2)) * U, dd, FRONT, L, W, -8, bud(12, .75, .55, .45), .026, -.24, 14, 26, .010, bone='shin' + n_)
    lo_ = m.limb('shin' + n_, np.array([.88]), np.array([0.]), np.array([.066 * U]))[0]
    hi_ = m.limb('shin' + n_, np.array([.27]), np.array([0.]), np.array([.072 * U]))[0]
    edged(lo_, hi_ - lo_, FRONT, np.linalg.norm(hi_ - lo_) / U, .30, 0, bud(14, .7, .35, .60), .030, -.34, 16, crest=.03 * U, bone='shin' + n_)
    stone((o + FRONT * .050 * U, unit(FRONT + UP * .1), None), .058, '#8fb8ff', 'shin' + n_)

# ---------------------------------------------------------------- split skirts, tabard, sash tails
moons = lambda a, q: float(q > .70) * float(smoothstep(abs(math.hypot(((a * 9 / pi) % 1 - .5) * 1.15, (q - .84) * 5.2) - .33 - .10 * math.cos(math.atan2((q - .84) * 5.2, ((a * 9 / pi) % 1 - .5)) + pi / 2)), .10, .05))
m.skirt(97.0, 2.95, .80, gap=1.15, pleats=13, col=(N0, N1), inside='#6f74b6', trim=SIL, off=.10, deep=.095, nb=12, seg=88,
        hem=lambda a: .74 + .36 * float(smoothstep(abs(a), .9, 2.9)))
for a_ in (-2.62, -1.95, -1.28, -.70, .70, 1.28, 1.95, 2.62):               # lacquer tassets in two rows over the cloth
    r_ = A(sin(a_), -cos(a_), 0)
    b = f'sk{int(round((a_ % (2 * pi)) / (2 * pi) * 12)) % 12}'
    for k in range(3):
        o = m.torso(np.array([a_]), 97.6, np.array([(.150 + .075 * k) * U]))[0] - UP * .27 * k * U
        edged(o, -UP + r_ * .30, r_, .36, .50 + .03 * k, 0, sq if k < 2 else bud(12, .55, .9, .3), .030, -.32, 10, bone=b, r=.011)
m.panel(0, 97.5, 2.45, .60, (N0, N1), SIL, off=.17, tip=.75, prefix='tab')
o = m.torso(np.zeros(1), 97.5, np.array([.17 * U]))[0]
for q_, R, b in ((.34, .135, 'tab0'), (.62, .19, 'tab0b')):
    P, w_, t_ = moon(R * U, .040 * U, .010 * U, n=25)
    m.add(sweep(P + o + FRONT * (.18 * (1 - (1 - q_) ** 1.7) + .045) * U - UP * q_ * 2.45 * U, FRONT, w_, t_, 0, 12).paint(SIL).use('metal'), b)
for a_, L in ((pi - .20, 2.7), (pi + .24, 2.3)):
    m.panel(a_, 99.5, L, .44, (N2, '#aab2e6'), SIL, off=.34, flare=.95, tip=.8, inside=N1)
kn = m.torso(np.array([pi]), 99.5, np.array([.20 * U]))[0]
P, w_, t_ = moon(.25 * U, .060 * U, .020 * U)
m.add(sweep(P + kn + A(0, .17, .05) * U, A(0, 1, 0), w_, t_, 0, 14).paint(SIL).use('metal'), 'hips')
for q in (1, -1):                                                        # a flat, hard knot under a moon buckle
    m.add(tone(petal(kn + A(0, .06, .02) * U, A(q, .06, -.10), A(0, 1, .1), .40 * U, .30 * U, 12, bud(12, .1, .55, .6), .07 * U, -.30, 16), [(0, N0), (.6, N1), (1, N2)], N0).use('cloth'), 'hips')
m.jewel((kn + A(0, .17, .04) * U, A(0, 1, 0), None), .085, RED, SIL, 0, 1, 'hips')

# ---------------------------------------------------------------- the scarf: two rolls round the neck, two very long tails
a = np.linspace(0, 2 * pi, 48, endpoint=False)
zz = lambda z: m.M(A(0, 0, z / 100))[2]
for i, (r0, z, r, dz, ph) in enumerate(((.335, 139.2, .110, 1.2, .3), (.40, 135.8, .135, 1.8, 2.2))):
    P = np.stack([r0 * 1.10 * sin(a) * U, m.P['neck'][1] + .02 * U - r0 * .92 * cos(a) * U, zz(z) + (dz * .010 * sin(a + ph) - .055 * np.maximum(cos(a), 0) ** 3) * U * 1.0], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    O = np.stack([sin(a), -cos(a), 0 * a], 1); V_ = np.cross(T, O)
    sec = np.linspace(0, 2 * pi, 15)
    rad_ = lambda b: r * U * (1 + .10 * cos(b * 3 + 2.0 * sin(a + ph)))
    g = rings([P + (O * cos(b) + V_ * sin(b) * .92) * (rad_(b) * np.ones(48))[:, None] for b in sec])
    b_ = np.repeat(sec, 48)
    g.col[:, :3] = ramp([(0, N1), (1, N2)], .5 + .5 * cos(b_ * 3 + np.tile(2.0 * sin(a + ph), 15)))
    k_ = .35 if i == 0 else .85
    g.w = ('map', {'chest': np.full(len(g.v), k_), 'neck': np.full(len(g.v), 1 - k_)}, 0)
    m.add(g.use('cloth'))
ROOT_ = A(.42 * U, m.P['neck'][1] + .42 * U, zz(136))
TAILS = []
for nm, up_y, L, wid, wob in (('scarfA', .50, 7.6, .74, 0), ('scarfB', -.05, 5.8, .60, 1.9)):
    s_ = np.linspace(0, 1, 38)
    P = ROOT_ + np.stack([(L * (.62 * s_ + .06 * s_ ** 2)) * U, (.10 + L * (.52 * s_ - .12 * s_ ** 2) + .30 * sin(s_ * 5.6 + wob + 1) * s_ * (1 - .5 * s_)) * U,
                          (up_y * sin(pi * s_ * .8) + .50 * sin(s_ * 5.6 + wob) * s_ ** .7 * (1 - .45 * s_) - L * .17 * s_ ** 1.6) * U], 1)
    tw = .25 + .55 * sin(s_ * 3.8 + wob)
    nr = np.stack([-.25 + 0 * s_, -cos(tw) * .9, .35 + sin(tw) + .3], 1)
    wd = wid / 2 * U * (.36 + .64 * smoothstep(s_, 0, .30)) * (1 - .30 * smoothstep(s_, .93, 1))
    g = sweep(P, nr, wd, .012 * U, .34 * (1 - s_) + .06, 22, .05 * U * (1 - s_) ** 1.5)
    g.col[:, :3] = ramp([(0, N1), (.55, N2), (.82, N3), (1, PALE)], g.t)
    g.tint(N0, (~g.top) * .45)
    g.tint(SIL, smoothstep(np.abs(g.u), .84, .90) * .9)
    ch = m.chain(nm, [P[int(i)] for i in np.linspace(0, 37, 7)], 'chest')
    f_c = g.t * 6
    w = {'chest': 1 - smoothstep(f_c, 0, .5)}
    for i, b in enumerate(ch):
        up = smoothstep(f_c, 0, .5) if i == 0 else smoothstep(f_c, i - .5, i + .5)
        dn = smoothstep(f_c, i + .5, i + 1.5) if i < 5 else 0
        w[b] = up * (1 - dn)
    g.w = ('map', w, 0)
    m.add(g.use('cloth'))
    T_, S_, N_ = frame_along(P, nr)
    for i0, R in ((34, .20), (30, .13)):                                 # silver moons sewn on near the end
        Q, w_, t_ = moon(R * U, R * .30 * U, .006 * U, n=21)
        m.add(sweep(P[i0] + np.outer(Q[:, 0], S_[i0]) + np.outer(Q[:, 2], -T_[i0]) + N_[i0] * .022 * U, N_[i0], w_, t_, 0, 10).paint(SIL if R < .15 else N1).use('metal' if R < .15 else 'cloth'), ch[5] if i0 > 32 else ch[4])
    m.soft.append(dict(bones=ch, w=.34, gain=1.0, amp=4.5, phase=wob, lag=.8, most=55))
    TAILS.append(ch)
m.add(ball((.13 * U, .12 * U, .13 * U), 20, 12).move(*(ROOT_ + A(0, -.02, .02) * U)).paint(N2).use('cloth'), 'chest')

# ---------------------------------------------------------------- the sword: a sliver of the moon
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('sword', B(0, 0, .2), B(0, 0, 3.6), 'hand.R')
m.add(rod(np.array([B(0, 0, z) for z in (-.62, -.3, 0, .26)]), [.040 * U, .044 * U, .042 * U, .046 * U], 16, 4).paint(N0).use('skin'), 'hand.R')
h = np.linspace(0, 1, 32)
for ph in (0, pi):
    for sgn in (1, -1):
        b = sgn * h * 21 + ph
        m.add(cord(np.array([B(.046 * cos(x), .046 * sin(x), -.56 + .78 * k) for x, k in zip(b, h)]), np.outer(cos(b), side) + np.outer(sin(b), pn), .011 * U, .7, False, None, PALE if sgn > 0 else N2, 6, 'cloth'), 'hand.R')
z = np.linspace(0, 1, 48)
L = 4.1
cen = lambda q: (-.10 * q + .95 * q ** 2.1)                              # the belly bows away from the edge side
wb = .035 + .155 * sin(pi * np.clip(z * .93 + .07, 0, 1)) ** .62
wb = np.maximum(wb * (1 - z ** 9), .006)
P = np.array([B(-cen(q), 0, .30 + L * (q - .10 * q ** 3)) for q in z])
g = sweep(P, pn, U * wb, U * np.maximum(.026 * (1 - z ** 6), .004), 0, 18, U * .012 * (1 - z), True, .75)
g.col[:, :3] = ramp([(0, SIL2), (.3, SIL), (1, '#ffffff')], g.t)
g.tint('#7d9be0', smoothstep(g.u, -.1, -.75) * .55)
m.add(g.use('metal'), 'sword')
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
sd = np.cross(T, pn); sd *= np.sign((sd * side).sum(1, keepdims=True))
BLADE, WB = P.copy(), wb.copy()
EDGE = P + sd * (wb * U)[:, None] * .93
g = sweep(EDGE[2:-1], pn, U * np.maximum(.034 * (1 - z[2:-1] ** 8), .006), U * .013, 0, 12)
m.add(g.paint(MOON).use(GL), 'sword')
g = sweep(P[4:-10] - sd[4:-10] * .035 * U + 0, pn, .009 * U, U * .030, 0, 10)
m.add(g.paint('#9cc4ff').use(GL), 'sword')
# guard: a second moon that cradles the blade; pommel ring with a red cord
t = np.radians(np.linspace(-205, 25, 33)); k = sin(pi * np.linspace(0, 1, 33)) ** .7
Pg = np.array([B(.27 * cos(x), 0, .50 + .27 * sin(x)) for x in t])
m.add(sweep(Pg, pn, U * (.012 + .050 * k), U * (.012 + .030 * k), 0, 14).paint(SIL).use('metal'), 'hand.R')
for y in (1, -1):
    stone((B(0, .062 * y, .27), pn * y, None), .052, '#8fb8ff', 'hand.R')
m.add(ring(.075 * U, .024 * U, 28, 12).aim(B(0, 0, -.70), pn, ax).paint(SIL).use('metal'), 'hand.R')
e = B(0, 0, -.76)
tb = m.chain('tassel', [e, e - ax * .32 * U, e - ax * .72 * U], 'hand.R')
m.soft.append(dict(bones=tb, w=.6, gain=.9, amp=4, phase=1, most=60))
m.add(rod([e, e - ax * .2 * U, e - ax * .40 * U], .013 * U, 8, 4).paint(RED).use('cloth'), bones=tb)
m.add(lathe([(.012 * U, 0), (.05 * U, .03 * U), (.060 * U, .20 * U), (.050 * U, .34 * U), (0, .33 * U)], 16, 3, 180).aim(e - ax * .38 * U, -ax).paint(RED).use('cloth'), tb[1])
# the empty sheath rides on her left hip
sh = m.torso(np.array([1.45]), 97.5, np.array([.24 * U]))[0]
q_ = np.linspace(0, 1, 26)
Ps = sh + np.stack([(.10 + .22 * q_) * U, (-.55 + 3.1 * q_) * U, (.28 - 1.05 * q_ - .35 * sin(pi * q_) + .25 * q_ ** 2) * U], 1)
g = sweep(Ps, A(1, 0, .1), U * (.080 + .030 * q_), .050 * U, 0, 14, 0, True, .8)
m.add(tone(g, [(0, N1), (.5, N0), (1, N1)]).use('bone'), 'hips')
for i in (0, 4, 13, 25):
    T_, S_, N_ = frame_along(Ps, A(1, 0, .1))
    ww = (.080 + .030 * q_[i]) * U
    m.add(sweep(Ps[max(i - 1, 0):i + 2] if 0 < i < 25 else (Ps[:3] if i == 0 else Ps[-3:]), A(1, 0, .1), ww * 1.08, .064 * U, 0, 18, 0, True, .8).paint(SIL).use('metal'), 'hips')


# ---------------------------------------------------------------- posture
def arms(p, tip, sword, palm=(0, 0, -1), left=None, lpole=(.8, .5, -.6), pole=(-.8, .5, -.7)):
    m.hold(p, -1, sword, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


def ready(turn=-20, head=20, dz=0.0, sway=0.0):
    """Weight on her left leg, blade low and wide, the other hand on the mouth of the sheath, chin down."""
    p = m.stand(1, turn, 1.45, head, .5)
    p['head'] = (7, -4 + sway, p['head'][2]); p['neck'] = (7, -1, p['neck'][2])
    p['hips'] = dict(p['hips'], loc=(p['hips']['loc'][0], p['hips']['loc'][1], p['hips']['loc'][2] - (.06 + dz) * U))
    m.hold(p, -1, A(-.66, -.30, 1.20 - dz * .1), (-.62, -.34, -.70), (.6, -.7, .2), (-1, .55, -.2))
    H = m._D(p, 'hips')
    m.hold(p, 1, np.array(H @ Vector(Ps[3])), H.to_3x3() @ Vector((-.12, -.93, .36)), H.to_3x3() @ Vector((-1, 0, -.1)), (1, .9, -.1))
    return p


READY = ready()
m.stance(READY)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


Q0, Q1, Q2, Q3 = '#ffffff', '#cfe4ff', '#7f9df0', '#3a35a0'
END = A(0, -3.15, 1.25)                                                  # where the two cuts cross
CUT = []
for i, (sg, a0, a1) in enumerate(((1, -84, 84), (-1, -84, 84))):
    n = fxb(f'fx_cut{i}', END)
    nr = unit(A(.10 * sg, -.12, .98)); u_ = unit(np.cross(nr, A(1, 0, 0))); u_ = u_ if u_[1] > 0 else -u_
    ba = math.radians(38 * sg)
    out = -(A(1, 0, 0) * cos(ba) * 0 + u_ * cos(ba) + A(1, 0, 0) * sin(ba))
    for j, (R, wd, c_, al) in enumerate(((1.75, .52, (Q0, Q2, Q3), .95), (1.80, .13, (Q0, Q0, Q1), 1.0), (1.45, .10, (Q1, Q2, Q3), .8))):
        g = crescent(R, a0, a1, wd, c_, 56, al)
        g.v = g.v + A(0, -1.15, 0)                                       # the bow of the moon swings through the target
        m.add(g.aim(END + nr * (.09 * i + .03 * j), nr, -out), n)
    CUT.append(n)
fxb('fx_star', END)
m.add(star(1.7, 6, .09, Q0, Q1).aim(END + A(0, 0, .26), (0, -.12, .98), FRONT), 'fx_star')
fxb('fx_ring', END); fxb('fx_ring2', END * [1, 1, 0] + UP * .04)
m.add(disc_ring(1.0, .16, 72, Q0, Q2, 1, 0).aim(END + A(0, 0, .20), (0, -.12, .98), FRONT), 'fx_ring')
m.add(disc_ring(1.0, .22, 72, Q1, Q3, .9, 0).move(*(END * [1, 1, 0] + UP * .04)), 'fx_ring2')
MOTE = []
for i in range(10):                                                      # little moons fly off
    n = fxb(f'fx_mote{i}', END)
    P, w_, t_ = moon(.10, .032, .012, n=13)
    m.add(sweep(P + END, FRONT, w_ * .8, t_, 0, 8).paint(Q1 if i % 2 else Q0).use('fx'), n)
    b = 2 * pi * (i + .4) / 10
    MOTE.append(A(cos(b) * 1.5, -.35 + .3 * sin(3 * b), sin(b) * 1.0 + .25))
# smoke of cloth where she vanishes and appears: ribbons that close to a point
PUFF = []
for i in range(3):
    n = fxb(f'fx_puff{i}', (0, 0, 1.1))
    for k in range(4):
        b = 2 * pi * k / 4
        t = np.linspace(0, 1, 17)
        rr = .16 + .62 * sin(pi * t) ** .8
        P = np.stack([rr * cos(b + 2.6 * t), rr * sin(b + 2.6 * t), 1.1 + 1.75 * (t - .5)], 1)
        g = sweep(P, np.stack([cos(b + 2.6 * t), sin(b + 2.6 * t), 0 * t], 1), .15 * sin(pi * t) ** .8 + .003, .010, 0, 8)
        g.col[:, :3] = ramp([(0, N0), (.5, N2), (1, Q2)], g.t)
        g.tint(SIL, smoothstep(np.abs(g.u), .80, .90))
        m.add(g.use('cloth'), n)
    PUFF.append(n)


def shadow(pose):
    """Her own body in a pose, melted to one smooth faint figure."""
    D = [np.array(m._D(pose, b)) for b in _hk.BODY]
    V1 = np.hstack([m.V, np.ones((len(m.V), 1))])
    P = sum(m.W[:, i:i + 1] * (V1 @ d[:3].T) for i, d in enumerate(D))
    mv = lambda v, b: (np.hstack([v, np.ones((len(v), 1))]) @ np.array(m._D(pose, b))[:3].T)
    b_ = Geo(P, m.F.copy(), sharp=180)
    b_.v = P + b_.normals() * .012
    hd = Geo(H_.V.copy(), [tuple(x) for x in H_.F], sharp=180); hd.v = mv(hd.v, 'head')            # the real hood
    nk = ring(.38 * U, .15 * U, 24, 10).move(0, m.P['neck'][1], zz(137)); nk.v = mv(nk.v, 'chest')
    n_ = 40; a_ = np.linspace(0, 2 * pi, n_, endpoint=False); wv = 1 + .07 * cos(9 * a_)
    row = lambda r, z, k=1.0: np.stack([r * U * sin(a_) * (1 + (wv - 1) * k), m.P['waist'][1] - r * U * cos(a_) * (1 + (wv - 1) * k) * .95, np.full(n_, zz(99) + z * U)], 1)
    sk = rings([row(.48, .05, 0), row(.60, -.35, 0), row(.74, -.95, .5), row(1.00, -1.9), row(1.16, -2.75), row(1.02, -2.72), row(.60, -1.2, .4), row(.40, -.1, 0)], True)
    sk.v = mv(sk.v, 'hips')
    plates = []
    for g in m.parts:                                                    # and the real plates of shoulders, arms and shins
        if g.mat == 'bone' and g.w[0] == 'rigid' and g.w[1][0].split('.')[0] in ('upper', 'fore', 'shin'):
            q = Geo(g.v + g.normals() * .010, g.f, sharp=180); q.v = mv(q.v, g.w[1][0]); plates.append(q)
    body = fuse([b_, hd, nk, sk, *plates], .024, 5, 2150)
    P_, w_, t_ = moon(R_, .10 * U, .03 * U, n=15)
    cr = sweep(P_ + CC, FRONT, w_, t_, 0, 8); cr.v = mv(cr.v, 'head')
    bl = sweep(BLADE[::4], pn, WB[::4] * U, .02 * U, 0, 8); bl.v = mv(bl.v, 'hand.R')
    return [body, cr, bl]


GHOST = []
for i, a_ in enumerate((38, 142, 218, 322)):
    n = fxb(f'fx_copy{i}', (0, 0, .02))
    GHOST.append((n, math.radians(a_)))


def halo(P0, R, w, turns, h0, h1, k=0.0, n=60):
    """The scarf flying round her: a broad ribbon that rises as it circles."""
    t = np.linspace(0, 1, n)
    b = 2 * pi * turns * t + k
    P = np.stack([R * cos(b), R * sin(b), h0 + (h1 - h0) * t + .06 * sin(3 * b)], 1)
    nr = np.stack([cos(b) * .8, sin(b) * .8, 0 * b + .6], 1)
    g = sweep(P, nr, w * sin(pi * np.clip(t * .96 + .02, 0, 1)) ** .5, .010, .10, 10)
    g.col[:, :3] = ramp([(0, N0), (.4, N2), (.85, N3), (1, PALE)], g.t)
    g.tint(SIL, smoothstep(np.abs(g.u), .84, .92)); g.tint(N0, (~g.top) * .4)
    return g.use('cloth')


for i, (R, w_, h0, h1, k) in enumerate(((1.12, .17, .55, 1.35, .6), (1.26, .12, .95, 1.75, 3.7))):
    n = fxb(f'fx_scarf{i}', (0, 0, 1.1))
    m.add(halo(None, R, w_, 1.35, h0, h1, k), n)
fxb('fx_ward', (0, 0, .035))
m.add(disc_ring(1.55, .20, 88, Q1, Q3, .95, 0).move(0, 0, .035), 'fx_ward')
m.add(disc_ring(1.18, .05, 80, Q0, Q2, .9, .1).move(0, 0, .045), 'fx_ward')


# ---------------------------------------------------------------- moves
def strike(lead, deep, wide, turn, lean, at, hand, tip, palm, left, pole=(-.8, .4, -.6), size=1.0, lpole=(.8, .5, -.6)):
    """A fighting pose carried to `at` (metres): sword hand and free hand are given from there."""
    o = A(at[0], at[1], 0)
    p = m.fight(lead, deep, wide, turn, lean, (at[0] / U, at[1] / U))
    m.hold(p, -1, o + A(*hand), tip, palm, pole)
    m.place(p, 'arm.L', o + A(*left), lpole)
    p['hips'] = dict(p['hips'], scale=size)
    return p


BREATH = ready(-18, 24, .02, 3); BREATH['chest'] = (BREATH['chest'][0] - 2, BREATH['chest'][1], BREATH['chest'][2] + 2)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 76), loop=True, step=3)

ATT, HIT = 66, 32
A1, A2 = (-.55, -2.05), (.62, -2.15)
COIL = lambda at, k: strike(1, .55, .95, 58, 14, at, (-.52, .34, 1.02), (-.25, .85, .30), (-.4, -.2, -.9), (.30, -.52, 1.30), (-.9, .5, .2), k)
RISE = lambda k: strike(-1, .55, 1.10, 38, 10, A1, (.34, -.50, 1.52), (.66, -.30, .70), (.3, -.8, .4), (.42, .30, 1.20), (-.7, -.2, -.6), k)
HIGH = lambda k: strike(1, .35, 1.0, 40, 4, A2, (.16, -.10, 1.98), (.55, .50, .62), (.2, -.9, -.3), (.45, -.45, 1.45), (-.9, -.3, .4), k)
FALL = lambda k: strike(1, .75, 1.20, 30, 18, A2, (-.42, -.62, .78), (-.72, -.55, -.12), (.2, -.5, -.8), (.55, .10, 1.35), (-.8, .3, .4), k)
B0 = strike(1, .55, .95, 58, 14, (0, .10), (-.52, .34, 1.02), (-.25, .85, .30), (-.4, -.2, -.9), (.30, -.52, 1.30), (-.9, .5, .2))
OUT = strike(1, .40, 1.0, 30, 6, (0, 0), (-.55, -.25, 1.10), (-.62, -.40, -.60), (.6, -.6, .1), (.35, -.45, 1.30), (-.9, .4, -.2), .02)
IN_ = strike(1, .40, 1.0, 30, 6, (0, 0), (-.55, -.25, 1.10), (-.62, -.40, -.60), (.6, -.6, .1), (.35, -.45, 1.30), (-.9, .4, -.2))
K = m.blink({}, 60)
show(K, 'fx_puff0', (9, .2, (0, .05, 0), (0, 0, 0)), (13, 1.1, (0, 0, 0), (0, 0, 120)), (18, 0, (0, -.5, 0), (0, 0, 220)))
show(K, 'fx_puff1', (14, .2, (A1[0], A1[1], 0), (0, 0, 0)), (17, .95, (A1[0], A1[1], 0), (0, 0, 90)), (21, .3, (A1[0], A1[1], 0), (0, 0, 180)), (23, 1.0, (A1[0], A1[1], 0), (0, 0, 240)), (28, 0, (A1[0] + .3, A1[1], 0), (0, 0, 330)))
show(K, 'fx_puff2', (25, .2, (A2[0], A2[1], 0), (0, 0, 0)), (28, .9, (A2[0], A2[1], 0), (0, 0, 90)), (33, 0, (A2[0], A2[1], 0), (0, 0, 180)))
show(K, 'fx_cut0', (18, (.35, .35, .35), (-.5, .7, -.2), (0, 0, 0)), (21, 1.0, (0, 0, 0), (0, 0, 0)), (HIT, 1.04), (HIT + 6, 1.22), (HIT + 12, 0))
show(K, 'fx_cut1', (HIT - 3, (.35, .35, .35), (.5, .7, .3), (0, 0, 0)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.24), (HIT + 12, 0))
show(K, 'fx_star', (HIT, .2), (HIT + 3, 1.2), (HIT + 9, 0))
show(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.5), (HIT + 10, 1.75), (HIT + 12, 0))
show(K, 'fx_ring2', (HIT + 1, .3), (HIT + 8, 1.6), (HIT + 12, 1.8), (HIT + 14, 0))
for i, d in enumerate(MOTE):
    show(K, f'fx_mote{i}', (HIT + 1, .3, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.4, tuple(d * .75), (0, 160, 0)), (HIT + 15, 1.0, tuple(d * 1.15), (0, 300, 0)), (HIT + 21, 0, tuple(d * 1.25 - A(0, 0, .3)), (0, 420, 0)))
m.play('attack', ATT, {9: B0, 12: strike(1, .60, .95, 62, 16, (0, .10), (-.52, .36, 1.00), (-.25, .85, .30), (-.4, -.2, -.9), (.28, -.50, 1.28), (-.9, .5, .2)), 14: COIL((0, -.1), .02), 15: COIL(A1, .02), 17: COIL(A1, 1.0),
                       20: RISE(1.0), 23: RISE(1.0), 25: RISE(.02), 26: HIGH(.02), 28: HIGH(1.0), HIT: FALL(1.0), 45: FALL(1.0), 48: FALL(.02), 49: OUT, 52: IN_}, K, hit=HIT)

DEF, GA, GB = 68, 15, 47
GUARD = strike(1, .38, 1.05, 34, 5, (0, .08), (-.10, -.50, 1.30), (.05, -.10, 1), (.2, -.9, 0), (.06, -.62, 1.62), (-.9, .2, -.5))
SINK = strike(1, .58, 1.10, 36, 9, (0, .20), (-.10, -.46, 1.16), (.10, -.06, 1), (.2, -.9, 0), (.06, -.58, 1.48), (-.9, .2, -.5))
for k, q in enumerate(shadow(GUARD)):
    for n, a_ in GHOST:
        g = q.copy()
        t = smoothstep(g.v[:, 2], .20, 1.9)
        if k:                                                            # crown, blade and eyes are light
            g.paint(Q0, .95)
        else:
            li = np.clip(.42 * t + .42 * smoothstep(g.normals() @ unit(A(-.4, -.3, .85)), -.1, .9), 0, 1)
            g.col = np.concatenate([ramp([(0, '#120f36'), (.5, '#3a3488'), (1, '#9a97e2')], li), (.06 + .56 * t)[:, None]], 1)
        m.add(g.use('fx'), n)
K = m.blink({}, 30, 60, shut=.35)
for i, (n, a_) in enumerate(GHOST):
    P_ = lambda r, t=0.0: (r * cos(a_ + t), r * sin(a_ + t) * .9, 0)
    show(K, n, (GA - 3 + i, .92, P_(.1)), (GA + 5 + i, 1.0, P_(1.25)), (26, 1.0, P_(1.32, .10)), (30, 1.04, P_(1.42, .14)), (GB - 2, 1.0, P_(1.28, .22)), (GB + 6, .9, P_(.1, .3)))
for i in range(2):
    s_ = 1 if i == 0 else -1
    show(K, f'fx_scarf{i}', (GA - 6, (.3, .3, .5), (0, 0, 0), (0, 0, 0)), (GA + 1, (1.05, 1.05, 1), (0, 0, 0), (0, 0, 110 * s_)), (26, 1, (0, 0, .05), (0, 0, 230 * s_)), (30, 1.08, (0, 0, .05), (0, 0, 270 * s_)), (GB, 1, (0, 0, 0), (0, 0, 420 * s_)), (GB + 8, (.2, .2, .4), (0, 0, 0), (0, 0, 520 * s_)))
show(K, 'fx_ward', (GA - 4, .2), (GA + 4, 1.05), (26, .95), (31, 1.15), (GB, 1.0), (GB + 7, 0))
m.play('defend', DEF, {12: GUARD, 25: GUARD, 29: SINK, 36: GUARD, GB: GUARD}, K, guard=(GA, GB))

# Summon: she kneels in the ring of her own scarf, blade at the hip, eyes closed. One cut opens the dark, then she stands.
SUM, DRAW_ = 60, 26
KNEEL = lambda d: strike(1, .98 - d, .92, 42, 20, (0, .10), (.20, -.34, .86 + .5 * d), (.42, .88, -.20), (.8, -.2, .5), (.34, -.16, .84 + .5 * d), (-.5, -.7, -.1), 1.0, (.8, .7, .1))
SLASH = strike(-1, .62, 1.12, 30, 8, (0, -.05), (-.62, -.52, 1.30), (-.80, -.42, .38), (.3, -.8, .3), (.42, .16, 1.18), (-.6, .2, -.8))
SLOW = strike(-1, .54, 1.10, 26, 6, (0, -.05), (-.66, -.46, 1.28), (-.86, -.25, .30), (.4, -.7, .2), (.44, .12, 1.16), (-.6, .2, -.8))
KNEEL_, LOW = KNEEL(0), KNEEL(.06)
for p in (KNEEL_, LOW):
    p['head'] = (26, 0, p['head'][2]); p['neck'] = (14, 0, p['neck'][2])
K = {}
for f_, v in ((1, .06), (20, .06), (24, 1.25), (34, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_scarf0', (2, .5, (0, 0, -.45), (0, 0, 0)), (12, 1.0, (0, 0, -.35), (0, 0, 160)), (22, .9, (0, 0, -.2), (0, 0, 330)), (29, 0, (0, 0, .3), (0, 0, 480)))
show(K, 'fx_scarf1', (2, .4, (0, 0, -.5), (0, 0, 0)), (12, .9, (0, 0, -.45), (0, 0, -150)), (22, .8, (0, 0, -.3), (0, 0, -320)), (28, 0, (0, 0, .2), (0, 0, -470)))
show(K, 'fx_ward', (3, .2), (12, .85), (22, .7), (DRAW_ + 4, 1.25), (DRAW_ + 11, 0))
show(K, 'fx_cut0', (DRAW_ - 3, (.3, .3, .3), (0, 2.3, 0), (0, 0, 40)), (DRAW_ + 1, .92, (0, 1.95, 0), (0, 0, 0)), (DRAW_ + 8, .98, (0, 1.85, .03), (0, 0, -8)), (DRAW_ + 14, 0, (0, 1.75, .05), (0, 0, -14)))
for i, d in enumerate(MOTE):
    o_ = A(0, 1.75, 0)
    show(K, f'fx_mote{i}', (DRAW_ + 1, .3, tuple(o_), (0, 0, 0)), (DRAW_ + 8, 1.2, tuple(o_ + d * .7), (0, 160, 0)), (DRAW_ + 18, 0, tuple(o_ + d * 1.0 + A(0, 0, .25)), (0, 340, 0)))
m.play('summon', SUM, {0: KNEEL_, 12: KNEEL_, 21: LOW, DRAW_: SLASH, 38: SLOW, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 24, 4), ('body', 165, 10), ('head', 24, 0), ('chest', 20, 4), ('hand.L', 60, 10), ('hand.R', -10, 10), ('hand.R', -100, 10), ('head', 40, 58))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 480)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-4, zoom=1.15), ao_tint='#2a2850', ao=0 if '--draft' in sys.argv else .5)

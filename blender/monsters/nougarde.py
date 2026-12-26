"""Nougarde, Vault Sentinel: a broad guard in few, heavy plates of chocolate under pink glaze, white nougat between them. A great helm with one slit
for two amber lights and a pleated crest of gold foil, a tower shield wrapped like a caramel, a mace of sugar crystal, the wheel of a vault on his back.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _h

m = Human('nougarde', 'Nougarde, Vault Sentinel', H=1.60, build=dict(BUILD['big'], wide=1.27, legs=1.0), skin='#ffe3d2', deck='Candy', role='small', attribute='EARTH', type='Warrior',
          level=3, atk=1000, defense=2000, accent='#ffc879', range='melee', reach=2.4,
          lore='One last sweet lies in the vault behind him, and three sieges have failed to learn its flavour. '
               'He is broken every night, and stands there again each morning.')
U = m.U
m.budget = 120000
P0, P1, P2, P3 = '#b83a72', '#ff86b9', '#ffb0d2', '#ffdbea'            # pink glaze
K0, K1, K2 = '#451a26', '#6e2c3c', '#9c4a58'                            # chocolate
N0, N1, N2 = '#d9c9d2', '#f6eef0', '#ffffff'                            # nougat
F0, F1, F2 = '#b06a14', '#f0b53c', '#ffe9a0'                            # foil
AMB = '#ffc04a'
glz = lambda t: ramp([(0, P0), (.42, P1), (1, P2)], t)


def lighter(n0, share):
    """Thin the parts added since n0; each hangs evenly on its bones, so the weights stay true."""
    for g in m.parts[n0:]:
        w = {k: float(np.mean(v)) for k, v in g.w[1].items()} if g.w[0] == 'map' else None
        g.decimate(int(sum(len(q) - 2 for q in g.f) * share))
        if w:
            g.w = ('map', {k: np.full(len(g.v), v) for k, v in w.items()}, 0)


def dome(R, flat, cols=(P0, P2), rim=K1, r=.060, seg=40, open_=1.35, line=True):
    """A heavy round plate looking along +Z with a rolled lip of chocolate and one fine line of gold. -> [parts]"""
    k = np.linspace(0, open_, 11)
    pf = [(R * sin(v), R * flat * cos(v)) for v in k] + [((R - .06 * U) * sin(v), (R - .06 * U) * flat * cos(v)) for v in k[::-1][:6]]
    g = lathe(pf, seg, 1, 180)
    g.col[:, :3] = ramp([(0, cols[0]), (.55, mix(cols[0], cols[1], .65)), (1, cols[1])], smoothstep(g.v[:, 2], R * flat * cos(open_), R * flat))
    out = [g.use('gem')]
    t = np.linspace(0, 2 * pi, seg, endpoint=False)
    for v, w, c, mt in ((open_, r, rim, 'gem'),) + (((open_ - .26, .014, GOLD, 'metal'),) if line else ()):
        P = np.stack([R * sin(v) * cos(t), R * sin(v) * sin(t), np.full(seg, R * flat * cos(v))], 1)
        out.append(cord(P, np.stack([cos(t), sin(t), 0 * t + .3], 1), w * U, 1, True, None, c, 8 if w > .03 else 6, mt))
    return out


def keyhole(R, n=14):
    """Outline of a keyhole of height about 2.6 R, its round head at the origin."""
    a = np.linspace(-.35 * pi, 1.35 * pi, n)
    return np.vstack([np.stack([R * cos(a), R * sin(a)], 1), [(-.42 * R, -1.0 * R), (-.70 * R, -1.75 * R), (-.45 * R, -1.95 * R), (.45 * R, -1.95 * R), (.70 * R, -1.75 * R), (.42 * R, -1.0 * R)]])


def wheel(R, spokes=5, r=.040):
    """The hand wheel of a vault, looking along +Z."""
    t = np.linspace(0, 2 * pi, 40, endpoint=False)
    out = [cord(np.stack([R * cos(t), R * sin(t), 0 * t + .13 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), r * U, 1, True, None, GOLD, 10)]
    for i in range(spokes):
        a = 2 * pi * i / spokes + pi / 2
        e = A(cos(a), sin(a), 0)
        out.append(tube([A(0, 0, .13 * U), e * R * .55 + A(0, 0, .14 * U), e * R + A(0, 0, .13 * U)], [r * U * 1.15, r * U * .8, r * U * .9], 10, 3, sharp=180).paint(GOLD).use('metal'))
        out.append(ball(r * U * 1.75, 12, 8).move(*(e * (R + .055 * U) + A(0, 0, .13 * U))).paint(P1).use('gem'))
    out.append(lathe([(0, 0), (.13 * U, 0), (.14 * U, .10 * U), (.10 * U, .19 * U), (0, .22 * U)], 28, 2, 180).paint(GOLD).use('metal'))
    return out


# ---------------------------------------------------------------- the man under the plates: chocolate at the joints, rolls of white nougat at neck and waist
m.hands(left=215, right=232)
for i in (1, -1):
    _g, _a, _p = m.grip[i]
    m.grip[i] = (_g + (np.cross(_a, _p) * .155 * U if i < 0 else np.cross(_p, _a) * .155 * U) - _p * .205 * U, _a, _p)
m.suit('#74303f', lines=False)

# ---- the great helm
helm_ = _h._helm_shape(m, keel=.045, muzzle=.035, wide=1.10, brow=.015, top=.60, jaw=.05)
F = Form(m, helm_, 104, 60)
zs = lambda c: 151.0 + .34 * c.ax - .9
slot = lambda c: lo(1.02 + .10 * c.ax - np.abs(c.z - zs(c)), (.98 - c.aa) * 9)
stem = lambda c: lo(.62 + .10 * np.maximum(147 - c.z, 0) - c.ax, 150.5 - c.z, c.z - 141.5, -c.y)
gap = lambda c: hi(slot(c), stem(c))                                    # a keyhole: the slit and the way down from it
F.shell(lambda c: lo(-gap(c), c.z - 137.2 + .16 * c.ax * (c.y < 0)), .060, lambda c: glz(np.clip((c.z - 137) / 30, 0, 1)), K1, mat='gem', trim_r=.026, trim_mat='gem', relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 20)], True)
m.add(g.paint('#2a0f18').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes(AMB, z=(151.6 - 153.08) / 22.16, slant=.34, w=.120, h=.046, lift=.034, F=F)
for q_ in (1, -1):                                                       # a band of nougat over the brow, bolted in pairs
    for x in (3.2, 5.0):
        a_ = F.spot(q_ * x, 155.0 + .30 * x)
        m.add(ball((.030 * U, .030 * U, .020 * U), 12, 8).aim(a_[0] + a_[1] * .125 * U, a_[1], UP).paint(GOLD).use('metal'), 'head')
F.shell(lambda c: lo(c.z - 153.1 - .30 * c.ax, 157.0 + .30 * c.ax - c.z), .100, lambda c: ramp([(0, N0), (.5, N1), (1, N2)], (c.z - 152) / 7), None, mat='bone', relax=3)
for q_ in (1, -1):
    o, d = m.HC + A(q_ * .52, .02, -.02) * U, unit(A(q_, .0, .04))
    m.add(lathe([(0, -.06 * U), (.19 * U, -.06 * U), (.225 * U, .0), (.19 * U, .05 * U), (.10 * U, .06 * U), (.08 * U, .10 * U), (0, .11 * U)], 32, 2, 180).aim(o, d, UP).paint(GOLD).use('metal'), 'head')


def pleats(fn, nu, nv, th, cols=(F0, F1, F2), wave=None):
    """A folded sheet of foil: fn(u, v) -> point, u across 0..1, v from the root 0 to the rim 1. wave(u) = -1..1 colours the folds."""
    u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    P = np.array([[fn(x, y) for x in u] for y in v])
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    edge = np.ones((nv, nu, 1)); edge[0] = edge[-1] = .35; edge[:, 0] = edge[:, -1] = .35
    V = np.concatenate([(P + n * th * edge / 2).reshape(-1, 3), (P - n * th * edge / 2).reshape(-1, 3)])
    k = nu * nv; ix = np.arange(k).reshape(nv, nu)
    f = [(ix[i, j], ix[i, j + 1], ix[i + 1, j + 1], ix[i + 1, j]) for i in range(nv - 1) for j in range(nu - 1)]
    f += [tuple(x + k for x in q[::-1]) for q in f]
    rim = [*ix[0], *ix[1:, -1], *ix[-1, ::-1][1:], *ix[::-1, 0][1:-1]]
    f += [(rim[i - 1] + k, rim[i] + k, rim[i], rim[i - 1])[::-1] for i in range(len(rim))]
    g = Geo(V, f, sharp=180)
    w = np.tile(np.tile(np.array([wave(x) for x in u]) if wave else 0 * u, nv), 2)
    t = np.tile(np.repeat(v, nu), 2)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.clip(.42 + .34 * w + .22 * t, 0, 1))
    g.t = t
    return g.use('metal')


NP = 8                                                                   # the crest: one twist of gold foil spread over the crown from ear to ear
cw = lambda u: cos(2 * pi * NP * u)


def crest(u, v):
    a = math.radians(-74 + 148 * u)
    r = .56 + (.50 + .10 * cos(a) + .030 * cw(u)) * v ** .9
    y = .045 + .16 * v ** 1.8 + .055 * cw(u) * (.25 + .75 * v)
    return m.HC + A(r * sin(a) * .92, y, r * cos(a) + .02) * U


m.add(pleats(crest, NP * 8 + 1, 8, .030 * U, (F0, F1, F2), cw), 'head')
a = np.radians(np.linspace(-78, 78, 30))
P = m.HC + np.stack([.605 * sin(a) * .92, 0 * a + .045, .605 * cos(a) + .02], 1) * U
m.add(cord(P, np.stack([sin(a), 0 * a, cos(a)], 1), .070 * U, .9, False, None, N1, 10, 'bone'), 'head')

# ---- collar: a roll of nougat, a broad glazed gorget
b_ = np.linspace(0, 2 * pi, 44, endpoint=False)
for z, r, w, c in ((1.415, .30, .090, N2),):
    m.fit(cord(m.P['neck'] * [0, 1, 0] + A(0, .0, m.M(A(0, 0, z))[2]) + np.stack([1.10 * r * sin(b_), -r * cos(b_), 0 * b_], 1) * U, np.stack([sin(b_), -cos(b_), 0 * b_], 1), w * U, .9, True, None, c, 14, 'bone'))
m.shell(lambda c: lo(139.4 - c.z, c.z - 125.5 - .42 * c.ax - 5.5 * smoothstep(c.y, -3, 6), hi(c.trunk, c.neck) + 1), .150, lambda c: ramp([(0, K1), (1, K2)], (c.z - 125) / 13), GOLD, mat='gem', trim_r=.024, relax=16, lift=lambda c: .055 * np.exp(-((c.z - 124) / 8) ** 2))

# ---- the cuirass: one great bowl of glazed chocolate, an open wheel on the back
bust = lambda c: lo(137.0 - c.z, 16.0 - c.ax + .10 * np.maximum(118 - c.z, 0))
swell = lambda c: .085 * np.exp(-((c.z - 119) / 10) ** 2) + .02
m.shell(lambda c: lo(c.z - 105.5, bust(c), c.trunk + 1), .085, lambda c: glz(np.clip((c.z - 105) / 25, 0, 1)), None, mat='gem', lift=swell, relax=14)
m.shell(lambda c: lo(c.z - 88, 112 - c.z, hi(c.trunk, 96 - c.z)), .050, lambda c: ramp([(0, N0), (1, N2)], .5 + .5 * cos((c.z - 88) * 2 * pi / 4.6)), None, mat='bone', lift=lambda c: .030 * (.5 + .5 * cos((c.z - 88) * 2 * pi / 4.6)), relax=1)
b_ = np.linspace(0, 2 * pi, 44, endpoint=False)
P = m.torso(b_, 105.6, .115 * U); N = np.stack([sin(b_), -cos(b_), 0 * b_], 1)
for _ in range(3):
    P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
m.fit(cord(P, N, .046 * U, 1, True, None, K1, 8, 'gem'))                 # the lower lip of the bowl
o, nn, w = m.spot(0, 120.0)
o = o + nn * .175 * U
m.stick(lathe([(0, -.08 * U), (.33 * U, -.08 * U), (.37 * U, .0), (.33 * U, .045 * U), (0, .06 * U)], 40, 2, 180).paint(K1).use('gem'), (o, nn, w))
t = np.linspace(0, 2 * pi, 40, endpoint=False)
m.stick(cord(np.stack([.345 * U * cos(t), .345 * U * sin(t), 0 * t + .035 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), .030 * U, 1, True, None, GOLD, 8), (o, nn, w))
g = extrude(keyhole(.095 * U), .035 * U, 0, 1, sharp=180).rot(-90, 0, 0).rot(0, 0, 180)
m.stick(g.move(0, -.05 * U, .075 * U).paint(AMB).use('glow:' + AMB), (o, nn, w))
o, nn, w = m.spot(0, 119.5, True)                                        # the back: the door of the vault
nn = unit(nn * [0, 1, .4]); o = o + nn * .15 * U
m.stick(lathe([(0, -.10 * U), (.68 * U, -.10 * U), (.73 * U, .0), (.68 * U, .06 * U), (.5 * U, .08 * U), (0, .09 * U)], 48, 2, 180).grad(P0, P2, 'y').use('gem'), (o, nn, w))
m.stick(cord(np.stack([.70 * U * cos(b_), .70 * U * sin(b_), 0 * b_ + .03 * U], 1), np.stack([cos(b_), sin(b_), 0 * b_], 1), .050 * U, 1, True, None, K1, 8, 'gem'), (o, nn, w))
n0 = len(m.parts)
for g in wheel(.42 * U):
    m.stick(g.move(0, 0, .07 * U), (o, nn, w))
lighter(n0, .7)
for i in range(10):
    x = 2 * pi * (i + .5) / 10
    m.stick(ball((.036 * U, .036 * U, .024 * U), 10, 6).move(.59 * U * cos(x), .59 * U * sin(x), .085 * U).paint(GOLD).use('metal'), (o, nn, w))

for k in range(9):                                                       # almonds and pistachios in the nougat
    b = 2 * pi * (k + .3) / 9
    P = m.torso(np.array([b]), 94.0, np.array([.075 * U]))[0]
    r_ = A(sin(b), -cos(b), 0)
    m.fit(ball((.060 * U, .034 * U, .026 * U), 12, 6).rot(0, 0, 25 * (-1) ** k).aim(P, r_, UP).paint('#d39a58' if k % 3 else '#a9c46c').use('bone'))

# ---- belt and the six hanging plates: squares of chocolate
m.belt(100.5, .17, .100, K1, trim=GOLD, tilt=0, thick=.045)
o = m.torso(np.zeros(1), 100.5, np.array([.165 * U]))[0]
m.add(block((.40 * U, .30 * U, .07 * U), .88, .035 * U, 3, sharp=180).aim(o, FRONT, UP).paint(GOLD).use('metal'), 'hips')
m.add(extrude(keyhole(.055 * U), .03 * U, 0, 1, sharp=180).move(0, -.045 * U, .025 * U).move(*o).paint(K0).use('gem'), 'hips')


def square(o, d, nrm, w, h, th=.10):
    """One square of a chocolate bar: a soft raised field in a broad rim, hanging from o along d. -> [parts]"""
    x = np.linspace(0, 2 * pi, 28, endpoint=False)
    s4 = lambda v: np.sign(v) * np.abs(v) ** .42
    O = np.stack([s4(cos(x)) * w / 2 * (1 + .10 * (-sin(x))), s4(sin(x)) * h / 2 - h / 2], 1)
    c = O.mean(0)
    bow = lambda q: -.34 * q[:, 0] ** 2 / U
    lay = lambda k, y: (lambda q: np.column_stack([q[:, 0], q[:, 1], np.full(len(q), y * U) + bow(q)]))(c + (O - c) * k)
    a = rings([lay(.5, -.02), lay(.96, -.02), lay(1, .01), lay(1, th * .62), lay(.955, th * .86), lay(.80, th * .86), lay(.745, th * .62), lay(.70, th * .66), lay(.62, th * 1.05), lay(.40, th * 1.16), lay(.16, th * 1.19)], True)
    k = np.concatenate([np.repeat([0, 0, 0, .15, .8, .8, .1, .2, .75, .9, 1], 28), [0, 1]])
    a.col[:, :3] = ramp([(0, P0), (.5, P1), (1, P2)], k)
    a.tint(K1, np.concatenate([np.repeat([1, 1, 1, .5, 0, 0, .35, .1, 0, 0, 0], 28), [1, 0]]))
    return [a.use('gem').aim(o, nrm, unit(d))]


NB = 12
for i in range(NB):                                                      # the bones that let the plates give way to the legs
    b = 2 * pi * i / NB
    p = m.torso(b, 100, .12 * U); r_ = A(sin(b), -cos(b), 0)
    e = lambda q: p + (r_ * .34 * q - UP * 1.15 * q) * U
    m.bone(f'sk{i}', e(0), e(.6), 'hips'); m.bone(f'sk{i}b', e(.6), e(1), f'sk{i}')
m._sk.append(('sk', [2 * pi * i / NB for i in range(NB)], 12))
for k, (i, w_, h_) in enumerate(((1, .74, .92), (11, .74, .92), (3, .80, .98), (9, .80, .98), (5, .78, .92), (7, .78, .92))):
    b = 2 * pi * i / NB
    r_ = A(sin(b), -cos(b), 0)
    o = m.torso(b, 98.5, .13 * U)
    for g in square(o, unit(-UP + r_ * .32), unit(r_ + UP * .32), w_ * U, h_ * U):
        m.add(g, f'sk{i}')

# ---- limbs: a barrel on every bone, a round cop on every joint
m.shell(lambda c: lo((c.up - .46) * 29, (.90 - c.up) * 29, c.arm + 1.5), .060, lambda c: glz(1 - c.up), K1, mat='gem', trim_r=.030, trim_mat='gem', relax=6)
m.shell(lambda c: lo((c.fo - .16) * 24, (1.0 - c.fo) * 24, c.arm), .070, lambda c: glz(1.1 - c.fo), K1, mat='gem', trim_r=.036, trim_mat='gem', relax=6, lift=lambda c: .070 * np.exp(-((c.fo - .30) / .25) ** 2))
m.shell(lambda c: lo((c.th - .20) * 40, (.80 - c.th) * 40, c.leg + 3), .060, lambda c: glz(1 - c.th), None, mat='gem', relax=6)
m.shoes(P0, K0, shaft=None, trim=GOLD)
lighter(len(m.parts) - 6, .6)
m.shell(lambda c: lo((c.sh - .14) * 37, (1.0 - c.sh) * 37, c.leg), .075, lambda c: glz(1.05 - c.sh), None, mat='gem', relax=6, lift=lambda c: .055 * smoothstep(c.sh, .55, .95) + .02)


def lip(name, t, off, r, col=K1, mat='gem'):
    """A rolled lip round a leg at the height t."""
    q = 1 if name[-1] == 'L' else -1
    x, y = [m.J[k] * [q, 1, 1] for k in m.LIMB[name[:-2]]]
    d = unit(y - x); f_ = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, f_) * q
    P, N, W_ = [], [], []
    for b in np.linspace(0, 2 * pi, 32, endpoint=False):
        r_ = f_ * cos(b) + sd * sin(b)
        p_, n_, w_ = m._ray(x + (y - x) * t, r_, 'leg')
        P.append(p_ + r_ * off * U); N.append(r_); W_.append(w_)
    P, N, W_ = np.array(P), np.array(N), np.array(W_)
    for _ in range(4):
        P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    g = cord(P, N, r * U, 1, True, W_, col, 8, mat)
    m._put(g, g.cordw)


for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    for a_ in (('thigh' + n_, .20, .060, .036), ('thigh' + n_, .80, .058, .036), ('shin' + n_, .14, .095, .036), ('shin' + n_, .99, .125, .046)):
        lip(*a_)
    n0 = len(m.parts)
    o = m.limb('shin' + n_, np.array([-.02]), np.array([0.]), np.array([.0]))[0]
    for g in dome(.27 * U, .72, r=.036, seg=32):
        m.add(g.aim(o + A(0, .06, 0) * U, unit(FRONT + UP * .06), UP), 'shin' + n_)
    o = m.P['elbow'] * [q_, 1, 1]
    d = unit(A(q_ * .45, 1, .0))
    for g in dome(.24 * U, .80, r=.034, seg=32, line=False):
        m.add(g.aim(o + d * .02 * U, d, UP), 'fore' + n_)
    lighter(n0, .6)
    # shoulders: two heavy domes, the lower one half hidden, nougat between them
    n0 = len(m.parts)
    c = m.P['shoulder'] * [q_, 1, 1]
    for R, fl, e, off in ((.50, .86, A(q_ * .98, 0, .30), A(q_ * .20, 0, -.26)), (.67, .80, A(q_ * .60, 0, .84), A(q_ * .08, 0, -.10))):
        for g in dome(R * U, fl, r=.056, seg=34):
            m.add(g.aim(c + off * U, unit(e), FRONT), 'upper' + n_)
    for g in m.parts[n0:]:                                               # light falls from above, not in rings
        if g.mat == 'gem' and len(g.v) > 500:
            z = (g.v[:, 2] - c[2]) / U
            g.tint(P0, .55 * smoothstep(z, .10, -.45)); g.tint(P2, .6 * smoothstep(z, .05, .35))
    e = unit(A(q_ * .60, 0, .84)); f_ = unit(np.cross(e, FRONT))
    x = np.linspace(-1.22, 1.22, 22)                                     # a strap of nougat over each shoulder, front to back, held by bolts in pairs
    D = np.outer(sin(x) * 1.0, FRONT) + np.outer(cos(x) * .80, e)
    P = c + A(q_ * .08, 0, -.10) * U + D * .67 * U
    N = np.outer(sin(x) * .80, FRONT) + np.outer(cos(x), e); N /= np.linalg.norm(N, axis=1, keepdims=True)
    m.add(sweep(P, N, .135 * U, .035 * U, 0, 14, 0, True, .6).grad(N0, N2).use('bone'), 'upper' + n_)
    for k in (3, -4):
        for s_ in (1, -1):
            m.add(ball((.034 * U, .034 * U, .024 * U), 10, 6).aim(P[k] + N[k] * .036 * U + np.cross(N[k], np.gradient(P, axis=0)[k] / np.linalg.norm(np.gradient(P, axis=0)[k])) * s_ * .065 * U, N[k], UP).paint(GOLD).use('metal'), 'upper' + n_)
    lighter(n0, .55)
    for g in m.parts[n0:]:
        g.w = ('map', {'chest': np.full(len(g.v), .52), 'upper' + n_: np.full(len(g.v), .48)}, 0)

# ---------------------------------------------------------------- the mace: sugar grown round the end of a rod
g_, ax, pn = m.grip[-1]
sd_ = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd_ * x * U + pn * y * U + ax * z * U
m.bone('mace', B(0, 0, .2), B(0, 0, 2.6), 'hand.R')
HEAD = 2.55
m.add(tube([B(0, 0, -.85), B(0, 0, .4), B(0, 0, 1.4), B(0, 0, HEAD - .25)], [.050 * U, .050 * U, .055 * U, .070 * U], 14, 3, sharp=180).paint(K1).use('gem'), 'mace')
t = np.linspace(0, 2 * pi, 28, endpoint=False)
for zz, rr, w in ((-.85, .055, .050), (.42, .062, .034), (1.25, .064, .026), (1.40, .064, .026), (HEAD - .46, .090, .050)):
    m.add(cord(np.array([B(rr * cos(x), rr * sin(x), zz) for x in t]), np.array([sd_ * cos(x) + pn * sin(x) for x in t]), w * U, 1, True, None, GOLD, 8), 'mace')
m.add(ball(.095 * U, 18, 12).move(*B(0, 0, -.95)).paint(P1).use('gem'), 'mace')


def sugar(o, d, L, r, c0=P1, c1='#fff4f8', turn=0.0):
    """One crystal of rock sugar: a six-sided prism with a pointed roof, every edge melted a little."""
    a = np.arange(18) * 2 * pi / 18
    k = .55 + .45 * cos(pi / 6) / cos((a + pi / 6) % (pi / 3) - pi / 6)
    T = unit(d); S = unit(np.cross(T, A(.31, .87, .39))); N = np.cross(T, S)
    S, N = S * cos(turn) + N * sin(turn), N * cos(turn) - S * sin(turn)
    R = [(0, .72), (.05, .80), (.62, 1.0), (.70, .97), (.76, .84), (.93, .28), (.98, .12)]
    g = rings([o + T * z * L + np.outer(cos(a) * k * q * r, S) + np.outer(sin(a) * k * q * r, N) for z, q in R], True)
    h = np.concatenate([np.repeat([z for z, _ in R], 18), [0, 1]])
    g.col[:, :3] = ramp([(0, c0), (.55, mix(c0, c1, .5)), (1, c1)], h)
    return g.use('gem')


O_ = B(0, 0, HEAD)
m.add(tube([B(0, 0, HEAD - .42), B(0, 0, HEAD), B(0, 0, HEAD + .42)], [.13 * U, .20 * U, .13 * U], 14, 3, sharp=180).paint(P0).use('gem'), 'mace')
rnd = np.random.default_rng(4)
for j, (z0, n, up, L, r) in enumerate(((-.36, 5, -.15, .34, .120), (-.12, 6, .15, .50, .150), (.14, 6, .42, .54, .155), (.36, 5, .95, .52, .135), (.42, 1, 9, .66, .165))):
    for i in range(n):                                                   # grown in tiers round the rod, large beside small, like sugar on a string
        x = 2 * pi * (i + .5 * (j % 2)) / n + .5 * j + rnd.uniform(-.16, .16)
        d = unit((sd_ * cos(x) + pn * sin(x)) + ax * (up + rnd.uniform(-.12, .12)))
        q = rnd.uniform(.80, 1.16)
        c0, c1 = ((P0, '#ffc0dc'), ('#ff7db2', '#ffe3ef'), ('#ffb6d3', '#ffffff'))[(i + 2 * j) % 3]
        m.add(sugar(B(0, 0, HEAD + z0) + (d - ax * (d @ ax)) * .05 * U, d, L * q * U, r * (.88 + .24 * rnd.random()) * U, c0, c1, turn=i), 'mace')

# ---------------------------------------------------------------- the shield: a caramel in gold foil, twisted above and below
SC = A(.52, -.52, .585)                                                   # its middle at rest; it looks straight ahead
SW, SHH = 1.16, 1.72                                                     # half width, half height of the caramel in heads
m.bone('shield', SC, SC + FRONT * .2, 'root')
bow_ = lambda x: -.30 * x ** 2
place_ = lambda x, y, h: SC + np.stack([np.asarray(x, float), -(np.asarray(h) + bow_(np.asarray(x, float))), np.asarray(y, float)], -1) * U


def box_(w, h, n=60, p=.36):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    s4 = lambda v: np.sign(v) * np.abs(v) ** p
    return np.stack([s4(sin(a)) * w, s4(cos(a)) * h], 1)


def slab(O, prof):
    return rings([place_(O[:, 0] * k, O[:, 1] * k, np.full(len(O), h)) for k, h in prof], True)


O = box_(SW, SHH)
g = slab(O, [(.02, -.08), (.5, -.08), (.93, -.08), (.985, -.04), (1.0, .03), (.985, .10), (.93, .155), (.84, .19), (.5, .215), (.16, .22)])
g.col[:, :3] = ramp([(0, F0), (.5, F1), (1, F2)], np.clip(.55 + .30 * (g.v[:, 2] - SC[2]) / (SHH * U) + .15 * cos((g.v[:, 0] - SC[0]) / U * 9), 0, 1))
m.add(g.use('metal'), 'shield')
O = box_(SW * .80, SHH * .80)
m.add(slab(O, [(.02, .10), (.98, .16), (1.0, .20), (.985, .245), (.94, .265), (.88, .25), (.84, .262), (.6, .295), (.3, .310), (.12, .315)]).grad(P0, P2, 'z').use('gem'), 'shield')
for k, h, w, c, mt in ((.80, .225, .050, K1, 'gem'), (.665, .290, .014, GOLD, 'metal')):
    Q = box_(SW * k, SHH * k)
    P = place_(Q[:, 0], Q[:, 1], np.full(60, h))
    m.add(cord(P, np.tile(FRONT, (60, 1)), w * U, 1, True, None, c, 8, mt), 'shield')
c = place_(np.array(0.), np.array(.10), np.array(.30))                   # the lock
for g in ([lathe([(0, -.05 * U), (.46 * U, -.05 * U), (.50 * U, .0), (.46 * U, .06 * U), (0, .085 * U)], 48, 2, 180).paint(K1).use('gem'),
           cord(np.stack([.475 * U * cos(b_), .475 * U * sin(b_), 0 * b_ + .035 * U], 1), np.stack([cos(b_), sin(b_), 0 * b_], 1), .038 * U, 1, True, None, GOLD, 8),
           extrude(keyhole(.125 * U, 20), .04 * U, 0, 1, sharp=180).rot(-90, 0, 0).rot(0, 0, 180).move(0, -.055 * U, .10 * U).paint(AMB).use('glow:' + AMB)]
          + [ball((.034 * U, .034 * U, .024 * U), 10, 6).move(.375 * U * cos(x), .375 * U * sin(x), .080 * U).paint(GOLD).use('metal') for x in np.arange(8) * pi / 4]):
    m.add(g.aim(c, FRONT, UP), 'shield')
NF = 7
fold = lambda u: cos(2 * pi * NF * u)
for s_ in (1, -1):
    def fan(u, v, s_=s_):
        """The twist: foil gathered at the neck, then spread in even folds with a round rim."""
        x = 2 * u - 1
        wd = np.interp(v, [0, .16, .32, .50, .75, 1], [.90, .66, .44, .56, .82, 1.02])
        y = SHH - .14 + (.96 + .035 * fold(u) - .10 * x * x) * v
        am = np.interp(v, [0, .16, .32, .6, 1], [.02, .07, .085, .085, .105])
        h = .03 + am * fold(u) + .10 * smoothstep(v, .35, 1)
        return place_(np.array(x * wd * SW), np.array(s_ * y), np.array(h) + .30 * (x * wd * SW) ** 2 * .4)
    m.add(pleats(fan, NF * 8 + 1, 12, .040 * U, (F0, F1, F2), fold), 'shield')
    a = np.linspace(0, 2 * pi, 40, endpoint=False)                       # tied off with a cord of pink sugar
    for dy, w in ((0, .062), (.095, .046)):
        P = np.stack([SC[0] + .475 * SW * U * cos(a), SC[1] - (.02 + .150 * sin(a)) * U, SC[2] + s_ * (SHH - .14 + .30 + dy) * U + 0 * a], 1)
        m.add(cord(P, np.stack([cos(a), -sin(a), 0 * a], 1), w * U, 1, True, None, P1 if dy == 0 else N2, 8, 'gem'), 'shield')
HG = A(0, 0, .27)                                                        # the grip sits high, so that the arm carries the weight from the shoulder
m.add(tube([SC + HG + A(0, .10, -.30) * U, SC + HG + A(0, .30, -.22) * U, SC + HG + A(0, .33, .0) * U, SC + HG + A(0, .30, .22) * U, SC + HG + A(0, .10, .30) * U], .045 * U, 12, 4, sharp=180).paint(K1).use('skin'), 'shield')


# ---------------------------------------------------------------- posture
def shield(p, at, yaw=0.0, tilt=0.0, roll=0.0, grip=True):
    """The shield with its middle at `at`, turned by yaw to his left, its top tilted back; the left hand holds it from behind."""
    p['shield'] = dict(rot=(tilt, roll, yaw), loc=tuple(A(*at) - SC))
    M_ = np.array(quat((tilt, roll, yaw)).to_matrix())
    if grip:
        m.hold(p, 1, A(*at) + M_ @ (A(0, .33 * U, 0) + HG), M_ @ UP, M_ @ A(-1, 0, 0), (.9, .5, -.7))
    return p


def pose(p, mace, tip, palm, sh, yaw=0.0, tilt=0.0, roll=0.0, pole=(-.8, .5, -.7)):
    m.hold(p, -1, mace, tip, palm, pole)
    return shield(p, sh, yaw, tilt, roll)


def guard(d=0.0):
    p = pose(m.stand(-1, 8, 1.35, -4), (-.47, -.26, .86 + d), (-.34, -.42, .86), (.9, -.2, 0), (.36, -.42, .585), 14, 3)
    p['hips']['loc'] = tuple(A(*p['hips']['loc']) - A(0, 0, .02 + d * .2))
    return p


READY, BREATH = guard(), guard(.012)
BREATH['chest'] = tuple(A(*BREATH['chest']) + A(-2, 0, 0))
m.stance(READY)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def head_of(p, z=HEAD):
    """Where a point of the mace is in a pose."""
    return np.array(m._D(p, 'mace') @ Vector(B(0, 0, z)))


Y1, Y2 = -3.6 * U, -5.4 * U                                              # how far the two steps carry him
fg = lambda lead, deep, wide, turn, lean, y=0.0: m.fight(lead, deep, wide, turn, lean, (0, y / U))
WIND = pose(fg(1, .75, .95, 30, 6, .10), (-.56, .10, 1.08), (-.45, .50, .74), (.8, .5, 0), (.12, -.34, .74), 6, 4)
BASH = pose(fg(1, .85, 1.45, 36, 16, Y1), (-.60, Y1 + .22, .98), (-.55, .62, .55), (.7, .6, 0), (.06, Y1 - .74, .84), -4, 12)
BASH2 = pose(fg(1, .85, 1.45, 38, 14, Y1 - .04), (-.60, Y1 + .24, 1.00), (-.55, .62, .55), (.7, .6, 0), (.06, Y1 - .78, .85), -4, 14)
LIFT = pose(fg(-1, .30, .95, 26, -6, Y2 + .30), (-.30, Y2 + .22, 1.66), (.10, .62, .78), (.3, -.7, .6), (.50, Y2 + .02, .66), 38, 0, 0, (-1, .1, .1))
SMASH = pose(fg(-1, .95, 1.40, 40, 24, Y2), (-.12, Y2 - .52, .84), (.05, -.93, -.36), (.4, -.3, -.85), (.58, Y2 + .02, .62), 52, 0, 0, (-1, .2, .2))
SMASH2 = pose(fg(-1, 1.0, 1.40, 41, 26, Y2), (-.12, Y2 - .52, .80), (.05, -.92, -.40), (.4, -.3, -.85), (.58, Y2 + .03, .61), 53, 0, 0, (-1, .2, .2))
BACK = pose(fg(-1, .25, .90, 18, 3, -.35), (-.48, -.66, .92), (-.36, -.60, .72), (.9, -.2, 0), (.44, -.70, .60), 22, 2)
for q in (SMASH, SMASH2):
    q['head'] = tuple(A(*q['head']) + A(4, 0, 0))
E1 = A(.05, Y1 - 1.02, .90)
E2 = head_of(SMASH); E2 = A(E2[0], E2[1] - .05, .10)
print('  blows', np.round(E1, 2), np.round(E2, 2), np.round(head_of(SMASH), 2))

fxb('fx_bash', E1)                                                       # the shield strikes: a square wave of gold, as wide as the shield
for w0, w1, c0, c1, al in ((1.0, .80, '#ffffff', '#ffd06a', 1.0), (1.25, 1.17, '#ffd06a', '#ff9fc8', .9)):
    Oa, Ob = box_(SW * .62 * w0, SHH * .55 * w0, 48, .5), box_(SW * .62 * w1, SHH * .55 * w1, 48, .5)
    v = np.vstack([np.stack([q[:, 0], 0 * q[:, 0], q[:, 1]], 1) * U for q in (Oa, Ob)]) + E1
    col = np.vstack([np.tile([*rgb(c0), al], (48, 1)), np.tile([*rgb(c1), 0], (48, 1))])
    m.add(Geo(v, [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)], col, mat='fx', sharp=180), 'fx_bash')
fxb('fx_star', E1)
m.add(star(.85, 6, .13, '#ffffff', '#ffd68a').aim(E1, (0, .8, .6), UP).move(0, .05, .05), 'fx_star')
AC = A(-.16, Y2 + .06, 1.22)
fxb('fx_arc', AC)                                                        # the path of the mace
m.add(crescent(1.16, -62, 78, .34, ('#ffffff', '#ffc2dd', '#ff7fb4'), 40, 1.0).rot(0, 0, 180).rot(0, 90, 0).move(*AC), 'fx_arc')
fxb('fx_ring', E2 * [1, 1, 0] + A(0, 0, .05))
m.add(disc_ring(.95, .17, 60, '#ffffff', '#ff8fc0', 1, 0).move(*(E2 * [1, 1, 0] + A(0, 0, .05))), 'fx_ring')
fxb('fx_ring2', E2 * [1, 1, 0] + A(0, 0, .07))
m.add(disc_ring(.62, .08, 60, '#ffe9b0', '#ffc65a', 1, 0).move(*(E2 * [1, 1, 0] + A(0, 0, .07))), 'fx_ring2')
SPK = []
for i in range(9):                                                       # rock sugar that breaks out of the ground
    a_ = 2 * pi * i / 9 + .2
    r_ = .20 + .17 * (i % 3)
    o = E2 * [1, 1, 0] + A(r_ * cos(a_), r_ * sin(a_), -.03)
    d = unit(A(cos(a_) * (.35 + .2 * (i % 3)), sin(a_) * (.35 + .2 * (i % 3)), 1))
    n = fxb(f'fx_spike{i}', o, d, .4)
    m.add(sugar(o, d, (.62, .46, .34)[i % 3], (.085, .072, .060)[i % 3], P0 if i % 2 else P1, '#fff2f8', i), n)
    SPK.append(n)
CHIP = []
for i in range(8):
    a_ = 2 * pi * i / 8
    n = fxb(f'fx_chip{i}', E2)
    CHIP.append(A(cos(a_) * (.6 + .15 * (i % 3)), sin(a_) * .55, .75 + .22 * (i % 3)))
    z = .085 if i % 2 else .065
    m.add(block((z, z, z * 1.1), .92, z * .22, 2, sharp=180).rot(30, 40, 25 * i).move(*E2).grad(*((P1, '#ffe0ee') if i % 2 else ('#ffe6f0', '#ffffff'))).use('gem'), n)
FOIL = []                                                                # the wrapper: seven folded sheets of gold that close round him
for i in range(7):
    b = math.radians(60 + 240 * i / 6)
    r_, sd = A(sin(b), -cos(b), 0), A(cos(b), sin(b), 0)
    o = r_ * .64 + A(0, .06, .02)
    ph = lambda u: cos(2 * pi * 4 * u)

    def sheet(u, v, o=o, r_=r_, sd=sd, ph=ph):
        x = (2 * u - 1) * np.interp(v, [0, .25, .62, .80, 1], [.30, .40, .36, .27, .33])
        out = .13 * sin(pi * min(v / .8, 1)) - .20 * smoothstep(v, .45, .82) + .17 * smoothstep(v, .82, 1)
        return o + sd * x + r_ * (out - .75 * x * x + (.012 + .022 * v) * ph(u)) + UP * (1.34 - .10 * (2 * u - 1) ** 2) * v
    n = fxb(f'fx_foil{i}', o, UP, .5)
    m.add(pleats(sheet, 25, 8, .014, (F0, F1, F2), ph), n)
    FOIL.append((n, b))
KS = A(0, -1.12, .86)
fxb('fx_key', KS)                                                        # the lock lights up before the shield
m.add(disc_ring(.40, .06, 56, '#ffffff', '#ffc65a', 1, .15).aim(KS, FRONT, UP), 'fx_key')
m.add(disc_ring(.52, .025, 56, '#ffe9b0', '#ffc65a', .95, .4).aim(KS, FRONT, UP), 'fx_key')
for i in range(8):
    a_ = 2 * pi * i / 8
    m.add(ball(.022, 8, 5).move(*(KS + A(.46 * cos(a_), 0, .46 * sin(a_)))).paint('#ffe2a0').use('glow:#ffe2a0'), 'fx_key')
fxb('fx_floor', (0, 0, .05))
m.add(disc_ring(1.08, .15, 72, '#ffffff', '#ffc65a', .95, 0).move(0, 0, .05), 'fx_floor')

# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 76), loop=True, step=3)


def foil(K, i, *k):
    """Keys of one sheet: (frame, scale, degrees it leans out)."""
    n, b = FOIL[i]
    show(K, n, *[(f, sc, (0, 0, 0), tuple(v * x for x in (cos(b), sin(b), 0))) for f, sc, v in k])


ATT, H1, HIT = 74, 16, 35
K = m.blink({}, 60)
show(K, 'fx_bash', (H1 - 1, .8), (H1 + 1, 1.6), (H1 + 5, 2.3), (H1 + 8, 0))
show(K, 'fx_star', (H1 - 1, .4), (H1, 1.1), (H1 + 4, .6), (H1 + 6, 0))
show(K, 'fx_arc', (HIT - 4, (.8, .8, .8), (0, 0, 0), (-75, 0, 0)), (HIT - 1, 1.0, (0, 0, 0), (-10, 0, 0)), (HIT + 2, 1.03, (0, 0, 0), (6, 0, 0)), (HIT + 6, (.9, 1.05, .9), (0, 0, 0), (12, 0, 0)), (HIT + 8, 0, (0, 0, 0), (14, 0, 0)))
show(K, 'fx_ring', (HIT, .25), (HIT + 6, 1.3), (HIT + 10, 1.55), (HIT + 12, 0))
show(K, 'fx_ring2', (HIT, .3), (HIT + 4, 1.0), (HIT + 9, 1.35), (HIT + 11, 0))
for i, n in enumerate(SPK):
    f = HIT + i % 3
    show(K, n, (f, (.5, .1, .5)), (f + 3, (1.05, 1.15, 1.05)), (f + 6, 1.0), (HIT + 22 + i % 4, 1.0), (HIT + 28 + i % 4, (.6, .03, .6)))
for i, d in enumerate(CHIP):
    show(K, f'fx_chip{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.2, tuple(d * [1, 1, .95]), (90, 50 * i, 40)), (HIT + 13, 1.0, tuple(d * [1.5, 1.5, .55]), (170, 80 * i, 90)), (HIT + 19, 0, tuple(d * [1.8, 1.8, 0]), (240, 100 * i, 120)))
m.play('attack', ATT, {9: WIND, 11: WIND, H1: BASH, H1 + 4: BASH2, 27: LIFT, 29: LIFT, HIT: SMASH, HIT + 11: SMASH2, 60: BACK}, K, hit=HIT)

DEF, GA, GB = 68, 16, 49
WALL = pose(fg(1, 1.05, .95, 26, 10, .10), (-.56, -.10, .92), (-.40, .10, .90), (.9, -.2, 0), (.02, -.56, .64), 0, 5)
PUSH = pose(fg(1, 1.2, 1.0, 28, 14, .18), (-.56, -.04, .88), (-.40, .16, .90), (.9, -.2, 0), (.02, -.48, .64), 0, 10)
K = m.blink({}, 29, 58, shut=.4)
for i in range(7):
    f = 5 + abs(i - 3)                                                   # from the back round to the front
    foil(K, i, (f, (.4, .06, .4), 82), (f + 4, (1.0, .75, 1.0), 52), (GA, (1.0, 1.04, 1.0), -6), (GA + 4, 1.0, 0), (28, 1.0, 0), (31, (1.0, .98, 1.0), -5), (36, 1.0, 0), (GB, 1.0, 0), (GB + 6 + i % 2, (1.0, .85, 1.0), 50), (GB + 11 + i % 2, (.5, .06, .5), 84))
show(K, 'fx_key', (GA - 2, .1), (GA + 3, 1.1), (GA + 7, 1.0), (28, .97), (31, 1.35), (37, 1.0), (GB, 1.0), (GB + 5, 0))
show(K, 'fx_floor', (8, .3), (GA, 1.05), (28, 1.0), (32, 1.28), (38, 1.02), (GB, 1.0), (GB + 7, 0))
m.play('defend', DEF, {12: WALL, 27: WALL, 31: PUSH, 37: WALL, GB: WALL}, K, guard=(GA, GB))

# summon: he comes wrapped. The foil opens like a flower, he rises behind his shield, plants it and shoulders the mace
SUM = 62
KNEEL = pose(fg(1, 1.75, .75, 6, 20, .10), (-.36, -.30, .60), (-.12, -.10, .98), (.9, -.2, 0), (.06, -.50, .62), 0, 4)
KNEEL['head'] = (22, 0, 0); KNEEL['neck'] = (12, 0, 0)
RISE = pose(fg(1, .45, .85, 14, 2, .05), (-.52, -.34, .98), (-.40, -.20, .90), (.9, -.2, 0), (.22, -.58, .90), 6, -6)
SLAM = pose(fg(1, .60, .95, 10, 8, .02), (-.56, -.28, .92), (-.42, -.34, .84), (.9, -.2, 0), (.30, -.50, .585), 10, 2)
K = {}
for f_, v in ((0, .06), (16, .06), (24, 1.3), (36, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
for i in range(7):
    f = 12 + abs(i - 3)
    foil(K, i, (1, 1.0, -8), (9, (1.0, 1.0, 1.0), -8), (f, (1.0, 1.04, 1.0), -14), (f + 9, 1.0, 46), (f + 15, (1.0, .9, 1.0), 74), (f + 21, (.6, .05, .6), 86))
o_ = A(.30, -.80, .62) - E1
show(K, 'fx_bash', (40, .5, tuple(o_)), (43, 1.1, tuple(o_)), (47, 1.55, tuple(o_)), (50, 0, tuple(o_)))
show(K, 'fx_floor', (39, .25), (45, 1.25), (50, 1.6), (52, 0))
for i, d in enumerate(CHIP):
    o_ = A(.25, -.5, .1) - E2
    show(K, f'fx_chip{i}', (40, .3, tuple(o_), (0, 0, 0)), (45, .9, tuple(o_ + d * [.9, .9, .5]), (90, 50 * i, 40)), (50, .8, tuple(o_ + d * [1.3, 1.3, .3]), (170, 80 * i, 90)), (55, 0, tuple(o_ + d * [1.5, 1.5, 0]), (240, 100 * i, 120)))
m.play('summon', SUM, {0: KNEEL, 14: KNEEL, 30: RISE, 35: RISE, 40: SLAM, 46: SLAM, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 6), ('body', 155, 8), ('head', 25, 3), ('chest', 20, 4))
        if os.environ.get('VIEWS'):                                      # close looks: x,y,z,width,yaw,pitch;...
            v = [((q[:3], q[3]), q[4], q[5]) for q in (tuple(map(float, x.split(','))) for x in os.environ['VIEWS'].split(';'))]
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=28, yaw=24, pitch=-4, zoom=1.07, shift=(-.02, -.018)), ao_tint='#7a2a4a', ao=0 if '--draft' in sys.argv else .5, soft=1)

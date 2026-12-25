"""Shizuren, Blade of the New Moon: a court swordswoman, tall and still. Wide layered trousers of pale silk, a long stiff coat of deep indigo lined with
silver white, a round black lacquer hat with a white veil down to the shoulders and two lights behind it. The dark new moon stands behind her head, only its
rim shines; at her hip a very long sword in a white scabbard. When she draws it the rim goes out.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

_ring0 = ring


def torus(*a, **k):
    g = _ring0(*a, **k); g.sharp = 180
    return g


m = Human('shizuren', 'Shizuren, Blade of the New Moon', H=1.93, build='f', attribute='DARK', type='Warrior', level=5, atk=2200, defense=1500,
          range='melee', reach=4.1, deck='Shadow', role='medium', accent='#a9c8ff',
          lore='On nights without a moon the watchmen count their lanterns twice, for she carries the missing light at her side. '
               'Nobody has seen her draw it; they have only seen the sky grow dark, and then the house.')
m.budget = 120000
_add = m.add


def add(g, *a, **k):
    if g.mat not in ('metal', 'gem') and g.sharp < 180:
        g = g.copy(); g.sharp = 180
    return _add(g, *a, **k)


m.add = add
U = m.U
N0, N1, N2, N3 = '#1c1a49', '#312e74', '#5450a8', '#a3a2ea'             # midnight indigo, dark to light
S0, S1, S2, S3 = '#8f97c4', '#c3c9e8', '#e6e9fa', '#ffffff'             # moon silk, shade to light
INK, BLK, RED, RED2 = '#262452', '#12111f', '#d8392f', '#8c1d1d'
W0, W1, W2, W3 = '#ffffff', '#dcebff', '#9fbcff', '#3c3f9c'

m.hands(left=205, right=205)
for q in (1, -1):
    g_, ax, pn = m.grip[q]
    m.grip[q] = (g_ - q * np.cross(ax, pn) * .150 * U - pn * .19 * U, ax, pn)
m.suit(INK, lines=False)
_sl = Human._smooth_line
Human._smooth_line = lambda s, P, N, W, closed, n=10, step=None: _sl(s, P, N, W, closed, n, step or .085 * U)
HP = lambda x, y, z: m.HC + A(x, y, z) * U
neckz = m.M(A(0, 0, 1.375))[2]


def phase(o, nr, y_, R, ph, col=S2):
    """The bright part of a moon as a flat inlay; ph 1 = full, 0 = a hair-thin crescent."""
    nr = unit(nr); y_ = unit(y_ - nr * np.dot(y_, nr)); x_ = np.cross(y_, nr)
    t = np.linspace(-1.42, 1.42, 15)
    k = 1 - 2 * (1 - ph) * .90 - .06 if ph < .97 else -1.0
    q = np.vstack([np.stack([cos(t), sin(t)], 1), np.stack([(-k if ph >= .97 else k) * cos(t) * (1 if ph < .97 else -1), sin(t)], 1)]) * R
    g = Geo(o + np.outer(q[:, 0], x_) + np.outer(q[:, 1], y_) + nr * .005 * U, [(j, j + 1, j + 16, j + 15) for j in range(14)], sharp=180)
    if (g.normals() @ nr).mean() < 0:
        g.f = [f[::-1] for f in g.f]
    return g.paint(col).use('cloth')


def tassel(o, L, side_, parent, nm, col=RED):
    p1, p2 = o + A(side_ * .05, -.01, -.5) * L, o + A(side_ * .07, -.01, -1) * L
    ch = m.chain(nm, [o, p1, p2 - UP * .30 * U], parent)
    m.soft.append(dict(bones=ch, w=.6, gain=.6, amp=3, phase=side_ * 2 + len(nm), most=26))
    m.add(rod([o, p1, p2], .018 * U, 8, 5).paint(col).use('cloth'), bones=ch)
    m.add(ball(.036 * U, 14, 9).move(*p2).paint(S2).use('metal'), ch[1])
    m.add(lathe([(.014 * U, 0), (.040 * U, -.03 * U), (.054 * U, -.18 * U), (.046 * U, -.34 * U), (0, -.33 * U)], 16, 3, 180).move(*(p2 - UP * .02 * U)).grad(RED2 if col == RED else S0, col, 'z').use('cloth'), ch[1])


# ---------------------------------------------------------------- head: shadow, veil, two lights, the lacquer hat
m.add(ball((.475 * U, .475 * U, .54 * U), 30, 18).move(*(m.HC + UP * .02 * U)).paint('#0d0c22').use('cloth'), 'head')
NV = 84
av = np.linspace(0, 2 * pi, NV, endpoint=False)
VZ0, VZ1 = .335, -1.16                                                    # the veil hangs from under the hat to the shoulders


def veil_at(a, t, off=0.0):
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    f = cos(a * 17 + .9 * sin(a * 3))
    r = .625 + .175 * t ** 1.5 + (.010 + .030 * t) * f * smoothstep(t, .02, .3) + off
    return m.HC + np.stack([r * 1.02 * sin(a), -r * cos(a), VZ0 + (VZ1 - VZ0) * t], -1) * U


VB = {}
for nm, a in (('veF', 0), ('veL', pi / 2), ('veB', pi), ('veR', -pi / 2)):
    p = [veil_at(np.array(a), x) for x in (.10, .55, 1.0)]
    VB[nm] = m.chain(nm, p, 'head')
    m.soft.append(dict(bones=VB[nm], w=.5, gain=.55, amp=1.6, phase=a, most=16, axis=(cos(a), sin(a), 0)))


def veil_w(a, t):
    w = {'head': 1 - smoothstep(t, .08, .35)}
    for i, nm in enumerate(('veF', 'veL', 'veB', 'veR')):
        d = np.abs((a - i * pi / 2 + pi) % (2 * pi) - pi) / (pi / 2)
        h = np.maximum(1 - d, 0)
        w[VB[nm][0]] = smoothstep(t, .08, .35) * (1 - smoothstep(t, .45, .75)) * h
        w[VB[nm][1]] = smoothstep(t, .45, .75) * h
    return ('map', w, 0)


gap = lambda t: .70 - .36 * smoothstep(t, 0, 1.0)                         # how far the curtain stands open
NT, NA = 11, 128
tv, sv = np.linspace(0, 1, NT), np.linspace(0, 1, NA)
aa = np.concatenate([gap(t) + sv * (2 * pi - 2 * gap(t)) for t in tv]); tt = np.repeat(tv, NA)
grid = lambda na, nt: [(i * na + j, i * na + j + 1, (i + 1) * na + j + 1, (i + 1) * na + j) for i in range(nt - 1) for j in range(na - 1)]
for s_ in (1, -1):                                                       # two skins, each light on its own side
    g = Geo(veil_at(aa, tt, 0 if s_ > 0 else -.020), grid(NA, NT), sharp=180)
    if ((g.normals() * (g.v - m.HC) * [1, 1, 0]).sum() > 0) != (s_ > 0):
        g.f = [q[::-1] for q in g.f]
    f = .5 + .5 * cos(aa * 17 + .9 * sin(aa * 3))
    if s_ > 0:
        g.col[:, :3] = ramp([(0, S0), (.40, S2), (1, S3)], .22 + .78 * f)
        g.tint('#8f97cc', smoothstep(tt, .30, 0) * .55)
    else:
        g.paint(S1)
    g.w = veil_w(aa, tt)
    m.add(g.use('cloth'))
for t_, w_, cc in ((1.0, .017, N2), (.93, .007, N2)):
    a_ = gap(t_) + sv * (2 * pi - 2 * gap(t_))
    P = veil_at(a_, t_, -.008 if t_ == 1 else .006)
    g = cord(P, P - m.HC, w_ * U, 1, False, None, cc, 6, 'cloth'); g.w = veil_w(np.concatenate([np.repeat(a_, 6), a_[[0, -1]]]), np.full(NA * 6 + 2, t_)); m.add(g)
for q in (1, -1):                                                        # its two front edges are bound in silver
    t_ = np.linspace(0, 1, 20)
    P = veil_at(q * gap(t_), t_, -.008)
    g = cord(P, P - m.HC, .015 * U, 1, False, None, S2, 6, 'metal'); g.w = veil_w(np.concatenate([np.repeat(q * gap(t_), 6), [q * gap(0), q * gap(1)]]), np.concatenate([np.repeat(t_, 6), [0, 1]])); m.add(g)
FZ = lambda t: -.235 - .705 * t                                            # the cloth before the mouth
fa, ft = np.meshgrid(np.linspace(-1.15, 1.15, 41), np.linspace(0, 1, 9)); fa, ft = fa.ravel(), ft.ravel()
fr_ = lambda a, t, o=0.0: m.HC + np.stack([(.535 + .06 * t + .024 * t ** .7 * cos(a * 13) + o) * sin(a), -(.535 + .06 * t + .024 * t ** .7 * cos(a * 13) + o) * cos(a), FZ(t) - .035 * np.maximum(cos(a), 0) ** 3 * (1 - t) - .16 * t * np.maximum(cos(a * 1.35), 0) ** 2], -1) * U
g = Geo(fr_(fa, ft), grid(41, 9), sharp=180)
if (g.normals() * (g.v - m.HC) * [1, 1, 0]).sum() < 0:
    g.f = [q[::-1] for q in g.f]
g.col[:, :3] = ramp([(0, S1), (.5, S2), (1, S3)], np.clip(.35 + .4 * ft + .40 * cos(fa * 13) * ft ** .7, 0, 1))
g.w = veil_w(fa * .5, ft * .8); m.add(g.use('cloth'))
x = np.linspace(-1.15, 1.15, 34)
P = fr_(x, np.zeros(34), .004)
m.add(cord(P, P - m.HC, .016 * U, 1, False, None, N2, 6, 'cloth'), 'head')
for t_, w_ in ((.90, .007), (1.0, .013)):
    P = fr_(x, np.full(34, t_), .004)
    g = cord(P, P - m.HC, w_ * U, 1, False, None, N2, 6, 'cloth'); g.w = veil_w(np.concatenate([np.repeat(x * .5, 6), [0, 0]]), np.full(34 * 6 + 2, t_ * .8)); m.add(g)
for q, n_ in ((1, '.L'), (-1, '.R')):                                    # the lights behind it
    e_ = unit(A(q * .40, -.92, .0))
    c = m.HC + e_ * .487 * U - UP * .075 * U
    m.bone('eye' + n_, c, c + UP * .12 * U, 'head')
    nr = unit((c - m.HC) * [1, 1, 0])
    for (rx, rz), cc, mt, o in (((.125, .040), '#6f9cff', 'glow:#6f9cff', 0), ((.092, .022), '#e8f4ff', 'glow:#d8ecff', .010)):
        g = ball((rx * U, .012 * U, rz * U), 20, 10)
        g.v[:, 2] += q * g.v[:, 0] * .34
        m.add(g.aim(c + nr * o * U, UP, nr).paint(cc).use(mt), 'eye' + n_)
for b in ('mouth', 'shout'):
    m.bone(b, m.on_face(0, -.3), m.on_face(0, -.3) + A(0, 0, .08 * U), 'head')
TILT = np.array(Euler((math.radians(-6), 0, 0)).to_matrix())              # tipped back a little, so that the eyes are seen
hat = lambda pr, seg=72: lathe(pr, seg, 4, 180)
g = hat([(0, .66), (.12, .655), (.23, .62), (.31, .55), (.40, .485), (.62, .435), (.88, .375), (1.03, .335), (1.06, .315), (1.03, .300), (.88, .325), (.60, .375), (.30, .42), (0, .43)])
g.v *= U
k = np.linalg.norm(g.v[:, :2], axis=1) / U; topside = g.normals()[:, 2] > 0
g.col[:, :3] = ramp([(0, '#33315e'), (.35, '#1b1a33'), (.8, BLK), (1, '#24223f')], np.clip(k / 1.06, 0, 1))
g.tint('#c7cdeb', (~topside) * (k < 1.0) * .9)
g.v = g.v @ TILT.T + m.HC
m.add(g.use('bone'), 'head')
hz = lambda r: float(np.interp(r, [.23, .31, .40, .62, .88, 1.03], [.62, .55, .485, .435, .375, .335]))
for r, w, c, mt in ((1.055, .018, S2, 'metal'), (.90, .008, S1, 'metal'), (.345, .022, RED, 'cloth')):
    zc = .316 if r > 1 else hz(r) + .006
    m.add(torus(r * U, w * U, 72 if r > .5 else 36, 8).move(0, 0, zc * U).warp(lambda v: v @ TILT.T + m.HC).paint(c).use(mt), 'head')
m.add(ball((.055 * U, .055 * U, .045 * U), 16, 10).move(0, 0, .675 * U).warp(lambda v: v @ TILT.T + m.HC).paint(S2).use('metal'), 'head')
for i in range(8):                                                       # the phases of the moon, inlaid in silver round the hat
    b = 2 * pi * i / 8 + pi / 8
    r = .66
    o = A(r * sin(b), -r * cos(b), hz(r) + .012) * U
    nr = unit(A(sin(b) * .235, -cos(b) * .235, 1)); y_ = unit(A(-sin(b), cos(b), .2)); x_ = np.cross(y_, nr)
    g = phase(o, nr, y_, .062 * U, abs(((i + .5) / 8) * 2 - 1))           # full in front, new behind
    g.v = g.v @ TILT.T + m.HC
    m.add(g, 'head')
for q in (1, -1):
    b = q * 1.02
    o = (A(.80 * sin(b), -.80 * cos(b), .300) * U) @ TILT.T + m.HC
    tassel(o, .62 * U, q, 'head', 'hatL' if q > 0 else 'hatR')

# ---------------------------------------------------------------- robes: many pale collars, a silver sash, wide silk trousers
m.shell(lambda c: lo(c.trunk + 3, c.z - 94, 136.4 - c.z + .10 * c.ax), .030, lambda c: ramp([(0, S0), (1, S2)], (c.z - 95) / 38), None, mat='cloth', relax=6)
lap = lambda c, s_: s_ * c.x - 4.6 + (136 - c.z) * .30
for j, (d, off, cc) in enumerate(((0, .048, (S1, S3)), (3.4, .070, (N2, N3)))):       # collar over collar
    for s_ in (-1, 1):
        m.shell(lambda c, s_=s_, d=d: lo(1.85 - np.abs(lap(c, s_) - d), hi(-c.y + 3.0, 0 * c.y - 9), 137.5 - c.z, c.z - 99, (c.z - 122) if s_ < 0 else 9), off + .006 * (s_ > 0), lambda c, cc=cc: ramp([(0, cc[0]), (1, cc[1])], (c.z - 100) / 34), None, mat='cloth', relax=4)
m.belt(100.5, .74, .072, S2, N1, thick=.050, mat='cloth')
a = np.linspace(-pi, pi, 44, endpoint=False)
P = m.torso(a, 100.6, .140 * U)
m.fit(cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), .034 * U, 1, True, None, RED, 8, 'cloth'))
f_ = m.torso(np.zeros(1), 100.6, np.array([.165 * U]))[0]
m.add(torus(.105 * U, .024 * U, 32, 10).aim(f_, FRONT, UP).paint(S2).use('metal'), 'hips')                       # the clasp: a small new moon
m.add(ball((.092 * U, .092 * U, .030 * U), 22, 10).aim(f_, FRONT, UP).paint(N0).use('gem').surface('smooth'), 'hips')
for q in (1, -1):
    tassel(f_ + A(q * .07, -.02, -.09) * U, .85 * U, q, 'hips', 'knotL' if q > 0 else 'knotR')
hem_ = lambda a, q: float(q > .88)
k0_ = len(m.parts)
m.skirt(98.0, 3.90, .92, gap=0, pleats=17, col=(S1, S3), inside=S0, trim=N1, off=.09, deep=.085, nb=10, seg=136, line=False, pattern=hem_, prefix='sk')
g = m.parts[k0_]; nn_ = 136; G = g.v[:27 * nn_].reshape(27, nn_, 3)        # rows 0..12 run down outside, 14..26 up inside
G[10], G[11] = G[10] + (G[11] - G[10]) * .62, G[11] - (G[11] - G[10]) * .28
m.shoes(BLK, BLK, trim=S1)

# ---------------------------------------------------------------- the coat: stiff, long, open; night outside, moon inside
m.shell(lambda c: lo(c.trunk + 3, c.z - 100, 134.5 - c.z + .05 * c.ax, hi(c.ax - 9.2 - .02 * (134 - c.z), c.y - 1.0)), .100, lambda c: ramp([(0, N0), (.6, N1), (1, N2)], (c.z - 100) / 34), S2, mat='cloth', trim_r=.016, relax=10)
m.skirt(101.0, 4.20, 1.50, gap=2.05, pleats=8, col=(N0, N1), inside=S2, trim=S2, off=.17, deep=.060, nb=10, seg=70, line=True, prefix='co', hem=lambda a: .93 + .10 * float(smoothstep(abs(a), 1.2, 2.9)))
m.panel(pi, 101.0, 3.95, 1.24, (S2, S3), N2, off=.24, flare=1.58, tip=.20, prefix='train', inside=S0)          # a pale breadth of silk down the back, with the moon on it
r_ = A(0, 1, 0)
o = m.torso(np.array([pi]), 101.0, np.array([.24 * U]))[0]


def disc(at, n, up, R, ph, bone, dark=N0, light=S2):
    """A phase of the moon as a flat inlay: ph 0 new .. 1 full; a dark disc in a silver rim with its bright part."""
    n = unit(n); y = unit(np.asarray(up, float) - n * np.dot(up, n)); x = np.cross(y, n)
    b = np.linspace(0, 2 * pi, 36, endpoint=False)
    V_ = np.vstack([[at + n * .006 * U]] + [at + np.outer(R * k * cos(b), x) + np.outer(R * k * sin(b), y) + n * h * U for k, h in ((.94, .006), (1.0, 0))])
    g = Geo(V_, [(0, 1 + i, 1 + (i + 1) % 36) for i in range(36)] + [(1 + i, 37 + i, 37 + (i + 1) % 36, 1 + (i + 1) % 36) for i in range(36)], sharp=180)
    m.add(g.paint(dark).use('cloth'), bone)
    if ph > .02:
        t = np.linspace(-pi / 2, pi / 2, 19)
        q_ = np.vstack([np.stack([cos(t), sin(t)], 1), np.stack([(1 - 2 * ph) * cos(t), sin(t)], 1)]) * R * .93
        m.add(Geo(at + np.outer(q_[:, 0], x) + np.outer(q_[:, 1], y) + n * .011 * U, [(j, j + 1, j + 20, j + 19) for j in range(18)], sharp=180).paint(light).use('cloth'), bone)
    m.add(torus(R, .014 * U, 36, 8).aim(at + n * .004 * U, n, y).paint(S2 if dark == N0 else N1).use('metal'), bone)


for q_, R, ph, b in ((.20, .19, .0, 'train0'), (.43, .25, .30, 'train0b'), (.69, .32, .0, 'train0b')):
    L_, fl = 3.95, 1.58
    disc(o - UP * q_ * L_ * U + r_ * (fl * (1 - (1 - q_) ** 1.7) + .062) * U, r_ + UP * fl * 1.7 * (1 - q_) ** .7 / L_, UP, R * U, ph, b)
# shoulders: two stiff wings of cloth, wide as a door
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    for k, (z_, L, W, cc) in enumerate(((-.03, 1.60, 1.26, (S1, S2, S3)), (.055, 1.46, 1.06, (N0, N1, N2)))):
        o_ = A(q * .26 * U, m.P['neck'][1] + .02 * U, neckz + (-.13 + z_) * U)
        sq = (np.linspace(0, 1, 15), np.array([.52, .60, .68, .76, .83, .89, .94, .97, 1.0, 1.0, 1.0, 1.0, 1.0, .98, .93]))
        n0 = len(m.parts)
        g = petal(o_, A(q, .03, -.04), A(q * .04, 0, 1), L * U, W * U, 24, sq, .045 * U, -.20, 20, -10)
        G = g.v[:15 * 20].reshape(15, 20, 3)
        tone(g, [(0, cc[0]), (.5, cc[1]), (1, cc[2])], S1)
        sw = lambda v: smoothstep(np.abs(v[:, 0]), .60 * U, 1.40 * U) * .80
        g.w = ('map', {'chest': 1 - sw(g.v), 'upper' + n_: sw(g.v)}, 0)
        m.add(g.use('cloth'))
        rim_ = np.vstack([G[:, 0], G[-1, 1:10], G[::-1, 10]])
        c = cord(rim_, UP, (.017 if k else .012) * U, 1, False, None, S2 if k else N2, 6, 'metal' if k else 'cloth')
        c.w = ('map', {'chest': 1 - sw(c.v), 'upper' + n_: sw(c.v)}, 0); m.add(c)

# ---------------------------------------------------------------- arms: close white sleeves, over them the wide hanging ones
m.shell(lambda c: lo((c.up - .05) * 29, (1.06 - c.up) * 29, c.arm + 1), .050, lambda c: ramp([(0, N2), (1, N0)], c.up), None, lift=lambda c: .16 * smoothstep(c.up, .1, .95))
m.shell(lambda c: lo((c.fo + .05) * 24, (.80 - c.fo) * 24, c.arm + 1), .185, lambda c: ramp([(0, N1), (1, N0)], c.fo), None, mat='cloth', lift=lambda c: .060 * smoothstep(c.fo, 0, .8))
m.shell(lambda c: lo((c.fo - .55) * 24, (.985 - c.fo) * 24, c.arm), .070, lambda c: ramp([(0, S1), (1, S3)], (c.fo - .55) / .4), N2, mat='cloth', trim_r=.014, lift=lambda c: .05 * smoothstep(c.fo, .6, .98))
SLV = {}
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    E, Wr = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    f0 = unit(Wr - E); d0 = unit(-UP - f0 * (-UP @ f0)); s0 = np.cross(f0, d0)
    c0 = E + (Wr - E) * .36
    ch = m.chain('slv' + n_[1], [c0, c0 + d0 * .85 * U, c0 + d0 * 1.80 * U], 'fore' + n_)
    SLV[q] = (f0, d0, s0, ch)
    m.soft.append(dict(bones=[ch[1]], w=.5, gain=.6, amp=2.0, phase=q, most=22))
    t = np.array([0, .08, .2, .35, .5, .65, .78, .885, .892, .925, .932, .965, 1.0])
    for k, (W_, L_, th, cc, dx) in enumerate(((1.42, 1.86, .125, (N0, N1), 0), (1.24, 1.76, .085, (S1, S3), .20), (1.10, 1.68, .050, (N2, N3), .34))):      # sleeve in sleeve: the inner ones look out at the wrist
        P = c0 + f0 * dx * U + np.outer((-.05 + L_ * t) * U, d0)
        g = sweep(P, s0, W_ / 2 * U * (.86 + .14 * smoothstep(t, 0, .4)) * np.where(t > .96, .96, 1), th * U * (1 - .35 * t), 0, 20, 0, True, .45)
        g.col[:, :3] = ramp([(0, cc[1]), (.5, cc[0]), (1, cc[1])], g.t)
        if k == 0:
            g.tint(S2, (g.t > .888) * (g.t < .928))
            g.tint(S2, smoothstep(np.abs(g.u), .93, .97) * .9)
        w1 = smoothstep(g.t, .30, .75)
        w0 = 1 - smoothstep(g.t, 0, .10)
        g.w = ('map', {'fore' + n_: w0, ch[0]: (1 - w0) * (1 - w1), ch[1]: (1 - w0) * w1}, 0)
        m.add(g.use('cloth'))
    for s_ in (1, -1):                                                   # a moon on each side of the sleeve
        at = c0 + d0 * 1.20 * U + s0 * s_ * .098 * U
        disc(at, s0 * s_, -d0, .30 * U, .0 if q > 0 else 1.0, ch[1], N0 if q > 0 else N0)

# ---------------------------------------------------------------- the new moon behind her head
MC, MR = HP(0, 1.16, .46), 1.55 * U
m.bone('moon', MC, MC + UP * .3, 'root'); m.bone('rim', MC, MC + UP * .3, 'moon'); m.bone('mdisc', MC, MC + UP * .3, 'moon')
b = np.linspace(0, 2 * pi, 72, endpoint=False)
rows = [MC + A(0, -.075 * U, 0)[None]] + [MC + np.stack([MR * k * cos(b), np.full(72, -.075 * U * (1 - k ** 2) ** .5), MR * k * sin(b)], 1) for k in (.35, .65, .85, .95, 1.0)]
rows += [MC + np.stack([MR * k * cos(b), np.full(72, .075 * U * (1 - k ** 2) ** .5), MR * k * sin(b)], 1) for k in (.95, .85, .65, .35)] + [MC + A(0, .075 * U, 0)[None]]
g = rings(rows, True)
k = np.linalg.norm((g.v - MC)[:, [0, 2]], axis=1) / MR
g.col[:, :3] = ramp([(0, '#121031'), (.6, '#15133a'), (.88, '#292660'), (1, '#5d59b4')], k)
th = np.arctan2((g.v - MC)[:, 2], (g.v - MC)[:, 0])
for (x, z_, r) in ((-.30, .25, .20), (.32, -.10, .26), (-.12, -.42, .17), (.18, .48, .13)):                      # its seas, just to be seen
    d_ = np.hypot((g.v - MC)[:, 0] / MR - x, (g.v - MC)[:, 2] / MR - z_)
    g.tint('#1f1c4c', smoothstep(d_, r, r * .6) * .8)
m.add(g.use('cloth'), 'mdisc')
for i in range(8):                                                       # on its back, for those who stand behind her, the whole month in silver
    b_ = 2 * pi * i / 8
    d_ = A(sin(b_), 0, cos(b_)); k_ = .70
    m.add(phase(MC + d_ * MR * k_ + A(0, .075 * U * (1 - k_ ** 2) ** .5 + .004 * U, 0), A(0, 1, 0), d_, .120 * U, abs(i / 4 - 1)), 'mdisc')
P = MC + np.stack([MR * .50 * cos(b), np.full(72, .075 * U * .866 + .006 * U), MR * .50 * sin(b)], 1)
m.add(cord(P, A(0, 1, 0), .010 * U, .6, True, None, S1, 6, 'cloth'), 'mdisc')
wr = .026 + .030 * (.5 + .5 * cos(b - math.radians(215))) ** 2           # the rim is brightest low on one side, as in the sky
P = MC + np.stack([(MR + .012 * U) * cos(b), 0 * b, (MR + .012 * U) * sin(b)], 1)
m.add(cord(P, P - MC, wr * U, 1.0, True, None, '#eef6ff', 8, 'glow:#cfe4ff'), 'rim')
P2 = MC + np.stack([(MR + .085 * U) * cos(b), 0 * b, (MR + .085 * U) * sin(b)], 1)
m.add(torus(MR + .105 * U, .012 * U, 72, 8).aim(MC, FRONT, UP).paint(S1).use('metal'), 'moon')
for i in range(12):                                                      # small beads of silver, one for each month
    b_ = 2 * pi * i / 12
    m.add(ball(.030 * U, 12, 8).move(*(MC + A(cos(b_), 0, sin(b_)) * (MR + .105 * U))).paint(S2).use('metal'), 'moon')

# ---------------------------------------------------------------- the sword, built upright on places of its own: `sheath` is where the left fist holds it, up is the mouth
PS = A(0, 0, 4.6)
SL = 1.38
m.bone('sheath', PS, PS + UP * .2, 'root')
t = np.linspace(0, 1, 30)
P = PS + np.stack([-.105 * t ** 2, 0 * t, .075 - SL * t], 1)
g = sweep(P, A(0, 1, 0), .0265 - .006 * t, .0185 - .004 * t, 0, 18, 0, True, .85)
g.col[:, :3] = ramp([(0, S3), (.7, S3), (1, S1)], g.t)
m.add(g.use('bone'), 'sheath')
for t0, w, cc, mt in ((.004, .030, N1, 'bone'), (.12, .0285, S1, 'metal'), (.985, .0225, N1, 'bone')):
    i = int(t0 * 29); c = P[i] + UP * (.0 if i else .004)
    T_ = unit(P[min(i + 1, 29)] - P[max(i - 1, 0)])
    m.add(sweep(np.array([c - T_ * .020, c - T_ * .017, c + T_ * .017, c + T_ * .020]), A(0, 1, 0), w * A(.9, 1, 1, .9), w * .72 * A(.9, 1, 1, .9), 0, 18, 0, True, .85).paint(cc).use(mt), 'sheath')
for i in range(5):                                                       # moon phases along the white lacquer
    t0 = .34 + .125 * i; j = int(t0 * 29)
    for s_ in (1, -1):
        disc(P[j] + A(0, s_ * (.0185 - .004 * t0), 0), A(0, s_, 0), UP, .0125, (0, .25, .5, .75, 1)[i], 'sheath', N0, S3)
Q = np.array([PS + UP * (.045 - .035 * k) + A(cos(k * 2 * pi) * .031, sin(k * 2 * pi) * .024, 0) for k in np.linspace(0, 3, 34)])
m.add(cord(Q, (Q - PS) * [1, 1, 0], .0055, 1, False, None, RED, 6, 'cloth'), 'sheath')
o_ = PS + A(.030, 0, -.02)
m.bone('sg1', o_, o_ + UP * .10, 'sheath'); m.bone('sg2', o_ + UP * .10, o_ + UP * .26, 'sg1')               # a tassel that follows the pull of the earth by itself (see live)
m.add(rod([o_, o_ + UP * .05, o_ + UP * .10], .0042, 8, 3).paint(RED).use('cloth'), 'sg1')
m.add(lathe([(.004, 0), (.012, .010), (.016, .060), (.013, .125), (0, .122)], 14, 3, 180).move(*(o_ + UP * .10)).grad(RED, RED2, 'z').use('cloth'), 'sg2')
PH = A(1.5, 0, 4.6)                                                      # the middle of the hilt; the blade points up
m.bone('sword', PH, PH + UP * .2, 'root'); m.bone('blade', PH + UP * .150, PH + UP * .5, 'sword')
s_ = lambda x, y=0, w=0: PH + A(w, y, x)
g = sweep(np.array([s_(x) for x in (-.145, -.07, 0, .07, .135)]), A(0, 1, 0), [.0185, .0165, .0160, .0170, .0195], [.0145, .013, .0125, .013, .015], 0, 16)
m.add(g.paint(S2).use('skin'), 'sword')
u = np.linspace(0, 1, 30)
for sg in (1, -1):
    b_ = sg * u * 17
    Q = np.array([s_(-.135 + .255 * k) + A(cos(x) * .0185, sin(x) * .0145, 0) for k, x in zip(u, b_)])
    m.add(cord(Q, (Q - PH) * [1, 1, 0], .0048, .8, False, None, N1, 6, 'cloth'), 'sword')
m.add(ball((.0215, .017, .013), 18, 10).move(*s_(-.150)).paint(S1).use('metal'), 'sword')
g = torus(.034, .0060, 32, 8).move(*s_(.146)); m.add(g.paint(S2).use('metal'), 'sword')                      # the guard: a ring with a dark moon in it
m.add(lathe([(0, .142), (.031, .142), (.031, .150), (0, .150)], 28, 1, 180).move(*PH).paint(N0).use('bone'), 'sword')
BLL = 1.26
z = np.linspace(0, 1, 34)
P = np.stack([PH[0] - .105 * z ** 2, 0 * z, PH[2] + .150 + BLL * z], 1)
g = sweep(P, A(0, 1, 0), np.maximum(.0185 * (1 - .30 * z) * (1 - z ** 14), .002), np.maximum(.0055 * (1 - z ** 10), .001), 0, 12, 0, True, .8)
g.col[:, :3] = ramp([(0, S1), (.2, S2), (1, '#ffffff')], g.t); g.tint('#7f9fe8', smoothstep(g.u, -.05, -.6) * .5)
m.add(g.use('metal'), 'blade')
EDG = P + A(1, 0, 0) * np.maximum(.0185 * (1 - .30 * z) * (1 - z ** 14), .002)[:, None] * .95
m.add(sweep(EDG, A(0, 1, 0), .0042, .0030, 0, 6).paint('#ffffff').use('glow:#dcebff'), 'blade')


def slim(g, keep):
    w = g.w
    if w[0] == 'map':
        side = sum((np.asarray(x) * (1 if b.endswith('.L') else -1) for b, x in w[1].items() if b[-2:] in ('.L', '.R')), np.zeros(len(g.v)))
        g.p0 = g.v + np.outer(side, [2.0, 0, 0]); old = g.p0.copy()
    g.decimate(int(sum(len(f) - 2 for f in g.f) * keep))
    if w[0] == 'map':
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        ix, iw = [], []
        for v in g.p0:
            n = kd.find_n(v, 4)
            ix.append([x[1] for x in n]); iw.append([1 / (x[2] ** 2 + 1e-8) for x in n])
        ix, iw = np.array(ix), np.array(iw); iw /= iw.sum(1, keepdims=True)
        g.w = ('map', {b: (np.asarray(x)[ix] * iw).sum(1) for b, x in w[1].items()}, 0)
        g.p0 = g.v.copy()


_dress = m._dress


def dress():
    if not m._wear:
        return _dress()
    k0 = len(m.parts)
    _dress()
    for g in m.parts[k0:]:
        n = sum(len(f) - 2 for f in g.f)
        if n > 900 and g.mat in ('skin', 'cloth', 'bone'):
            slim(g, .30 if g.mat == 'skin' else .60)


m._dress = dress


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


DARK = []
PROF = np.array([(0, 2.50), (.30, 2.42), (.46, 2.20), (.48, 1.95), (.46, 1.70), (.47, 1.42), (.48, 1.15), (.56, .85), (.68, .50), (.78, .22), (.80, .02), (.80, .015)])      # moon, hat, shoulders, coat
for i in range(3):                                                       # the dark that falls on her: many thin veils close to her own outline
    n = fxb(f'fx_dark{i}', (0, 0, 1.05)); DARK.append(n)
    for k in range(3):
        o_ = .012 + .030 * (3 * i + k) ** 1.18 * .62
        q = PROF + np.stack([np.full(12, o_), np.linspace(o_, .0, 12)], 1); q[0, 0] = 0
        g = lathe(q, 26, 2, 180); g.v = g.v * [1, 1.10, 1] + A(0, -.08, 0)
        al = (.17, .12, .085, .060, .046, .036, .028, .021, .015)[3 * i + k]
        g.col = np.concatenate([np.tile(rgb('#05041a'), (len(g.v), 1)), (al * (.55 + .45 * smoothstep(g.v[:, 2], 0, .5)))[:, None]], 1)
        m.add(g.use('fx'), n)
fxb('fx_floor', (0, 0, .02))
m.add(disc_ring(2.10, 2.08, 72, '#0b0a26', '#0b0a26', 0, .82).move(0, 0, .02), 'fx_floor')
fxb('fx_corona', (0, 0, .03))
m.add(disc_ring(2.12, .10, 88, W0, W2, .95, 0).move(0, 0, .03), 'fx_corona')
END = A(0, -4.25, 1.25)
LD = unit(A(1, 0, .16))
LN = unit(np.cross(LD, A(0, 1, 0)))
fxb('fx_line', END); fxb('fx_line2', END)
for n, (L, w, c, y) in (('fx_line', (3.3, .020, W0, -.02)), ('fx_line2', (3.1, .085, W2, 0))):               # one single white line, and its breath
    x = np.linspace(-1, 1, 25)
    v = [END + A(0, y, 0) + LD * L * k + LN * s * w * (1 - k * k) ** .6 for s in (1, 0, -1) for k in x]
    al = np.concatenate([np.zeros(25) if n[-1] == '2' else np.ones(25) * (1 - x ** 8), 1 - x ** 8, np.zeros(25) if n[-1] == '2' else np.ones(25) * (1 - x ** 8)])
    f = [(j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i) for j in range(2) for i in range(24)]
    m.add(Geo(np.array(v), f, np.concatenate([np.tile(rgb(c), (75, 1)), (al * (1 if n[-1] != '2' else .75))[:, None]], 1), mat='fx', sharp=180), n)
fxb('fx_sweep', A(0, -1.0, 1.25))                                        # the way the blade went, seen when the light returns
for j, (R, wd, c, al) in enumerate(((3.25, .60, (W0, W2, W3), .80), (3.28, .07, (W0, W0, W1), 1.0))):
    g = crescent(R, -72, 72, wd, c, 48, al)
    g.v = g.v * [1, -1, 1]
    m.add(g.aim(A(0, -1.0, 1.25 + .02 * j), unit(A(-.16, 0, 1)), A(0, -1, 0)).use('fx'), 'fx_sweep')
fxb('fx_moon', END)                                                      # the light returns over the place that was cut: a thin moon opens there
m.add(disc_ring(1.02, .16, 80, W0, W2, 1, 0).aim(END, unit(A(0, 1, .25)), UP), 'fx_moon')
m.add(disc_ring(1.10, .08, 80, W2, W2, 0, .5).aim(END, unit(A(0, 1, .25)), UP), 'fx_moon')
SLIV = []
for i in range(10):                                                      # slivers of moonlight fall apart along the line
    k = (i + .5) / 10 * 2 - 1
    c = END + LD * k * 1.7
    n = fxb(f'fx_sliver{i}', c); SLIV.append((n, k))
    b = np.radians(np.linspace(-70, 70, 13)); w = sin(pi * np.linspace(0, 1, 13)) ** .8
    P = c + np.stack([(cos(b) - .7) * .12, 0 * b, sin(b) * .12], 1)
    g = sweep(P, FRONT, .020 * w + .001, .008 * w + .001, 0, 6)
    g.col = np.concatenate([np.tile(rgb(W0 if i % 2 else W1), (len(g.v), 1)), np.ones((len(g.v), 1))], 1)
    m.add(g.use('fx'), n)
SHC = A(0, -1.02, 1.22)
fxb('fx_shine', SHC)
m.add(disc_ring(1.16, .10, 88, W0, W2, 1, 0).aim(SHC, FRONT, UP), 'fx_shine')
m.add(disc_ring(1.28, .12, 88, W2, W2, 0, .5).aim(SHC, FRONT, UP), 'fx_shine')
fxb('fx_ward', (0, 0, .03))
m.add(disc_ring(1.25, .12, 80, W1, W2, .9, 0).move(0, 0, .03), 'fx_ward')

# ---------------------------------------------------------------- moon, sheath and blade live by a few numbers a frame
DIR0 = tuple(unit(A(-.30, -.80, .36)))
VS = dict(dir=DIR0, drawn=0.0, front=0.0, msize=1.0, disc=1.0, rim=1.0, myaw=0.0, mz=0.0, free=0.0, mpos=(0, 0, 1.4))


def night(tr, L):
    tab = {}
    for k, b in VS.items():
        v = np.size(b) > 1
        ks = dict(tr.get(k, {})); ks.setdefault(0, b); ks.setdefault(L, b)
        x = sorted(ks)
        tab[k] = np.stack([pchip(x, [ks[i][c] for i in x], np.arange(L + 1)) for c in range(3)], 1) if v else pchip(x, [ks[i] for i in x], np.arange(L + 1))

    def live(a, f):
        p = {k: (v[f] if v.ndim > 1 else float(v[f])) for k, v in tab.items()}
        sc = max(a.d('hips').to_scale()[0], 1e-4)
        HL, HR_ = a.d('hand.L'), a.d('hand.R')
        d = Vector(unit(p['dir'])); up_ = Vector((0, 0, 1)); X = -(up_ - d * up_.dot(d)).normalized()          # worn with the edge up, as it should be
        Q = Matrix((X, d.cross(X), d)).transposed().to_quaternion()
        a.put('sheath', HL @ Vector(m.grip[1][0]), Q, sc)
        a.turn('sg1', quat((178, 0, 0)))
        q0 = Matrix((X, (-d).cross(X), -d)).transposed().to_quaternion()                                      # in the sheath the blade points down into it
        p0 = a.at('sheath', PS + UP * .235)
        ax1 = (HR_.to_3x3() @ Vector(m.grip[-1][1])).normalized(); pn1 = (HR_.to_3x3() @ Vector(m.grip[-1][2])).normalized()
        X1 = ax1.cross(pn1).normalized()
        k = p['drawn']
        a.put('sword', p0.lerp(HR_ @ Vector(m.grip[-1][0]), min(k * 4, 1)), q0.slerp(Matrix((X1, ax1.cross(X1), ax1)).transposed().to_quaternion(), min(k * 4, 1)), sc)
        a._set('blade', None, None, (1, max(min((k - .15) * 1.3, 1), .004), 1) if k > .15 else (.004, .004, .004))
        for q, n_ in ((1, '.L'), (-1, '.R')):                             # the wide sleeves hang from the arm
            f0, d0, s0, ch = SLV[q]
            f1 = (a.d('fore' + n_).to_3x3() @ Vector(f0)).normalized()
            dn = Vector((0, 0, -1)); d1 = dn - f1 * dn.dot(f1)
            d1 = d1.normalized() if d1.length > .05 else (a.d('fore' + n_).to_3x3() @ Vector(d0)).normalized()
            W = Matrix((f1, d1, f1.cross(d1))).transposed() @ Matrix((Vector(f0), Vector(d0), Vector(f0).cross(Vector(d0))))
            a.turn(ch[0], W.to_quaternion())
        C = a.d('chest')
        home = C @ Vector(MC) if sc > .5 else Vector(p['mpos'])
        k = p['front']
        side = math.sin(math.pi * k)
        pos = home.lerp(Vector(SHC + A(0, p['mz'], 0)), k) + Vector((1.05 * side, 0, 0))                       # it slides round her left side to the front
        pos = pos.lerp(Vector(p['mpos']), p['free'])
        yaw = quat((-6 * (1 - k) * (1 - p['free']), 0, p['myaw'] - 80 * side))
        a.put('moon', pos, yaw, max(p['msize'], .001))
        a._set('rim', None, None, max(p['rim'], .001))
        a._set('mdisc', None, None, max(p['disc'], .001))                 # the dark body can be missing while the rim is there
    return live


def both_hands(p, right, rdir, rpalm, left, ldir, lpalm, rpole=(-.9, .4, -.6), lpole=(.9, .4, -.7)):
    m.hold(p, -1, right, rdir, rpalm, rpole)
    m.hold(p, 1, left, ldir, lpalm, lpole)
    return p


LH = A(.27, -.20, 1.13)
hilt = lambda left=LH, d=DIR0, x=.235: tuple(np.asarray(left) + unit(d) * x)


def ready(b=0.0):
    """Tall and still: the sheath in the left hand, the right lies before the sash, hidden in its sleeve."""
    p = m.stand(1, -10, .85, 8, .4)
    p['head'] = (3 + .8 * b, -1, p['head'][2]); p['chest'] = (p['chest'][0] - 1 - 1.3 * b, *p['chest'][1:])
    return both_hands(p, A(-.07, -.315, 1.150 + .006 * b), (.92, -.10, .22), (.10, .95, -.2), LH + A(0, 0, .006 * b), DIR0, (-.9, .2, -.3), (-.9, .1, -.5), (.9, .5, -.5))


READY = ready()
m.stance(READY)
m.play('idle', 96, {0: READY, 48: ready(1.0)}, m.blink({}, 30, 76), night(dict(msize={48: 1.02}), 96), loop=True, step=3)


def pose(lead, deep, wide, turn, lean, at, *h, **kw):
    p = m.fight(lead, deep, wide, turn, lean, (at[0] / U, at[1] / U))
    o = A(at[0], at[1], 0)
    return both_hands(p, o + A(*h[0]), h[1], h[2], o + A(*h[3]), h[4], h[5], **kw)


ATT, HIT = 80, 30
SD = tuple(unit(A(-.26, -.90, .16)))
GRIP = lambda d, y, turn=26: pose(-1, d, .80, turn, 6 + 5 * d, (0, y), hilt(A(.25, -.20, 1.05), SD), tuple(-np.array(SD)), (-.3, .35, -.9), (.25, -.20, 1.05), SD, (-.9, .1, -.3), rpole=(-.8, -.2, -.5), lpole=(.8, .7, -.3))
OUT = lambda y, d=.42: pose(-1, d, 1.05, 4, 7, (0, y), (-.58, -.42, 1.36), (-.93, -.36, .10), (.05, -.1, -1), (.27, -.08, 1.05), SD, (-.9, .1, -.3), rpole=(-.6, .6, -.5), lpole=(.8, .7, -.3))
NOTO = pose(-1, .16, .80, 18, 2, (0, -.35), (-.30, -.66, 1.34), (.42, .74, -.40), (-.5, -.1, -.8), (.26, -.20, 1.08), SD, (-.9, .1, -.3), rpole=(-.9, .2, -.3), lpole=(.8, .7, -.3))
CLICK = GRIP(.05, -.10, 18)
K = {}
for f_, v in ((0, 1), (12, 1), (16, .04), (34, .04), (38, 1.6), (46, 1.1), (ATT, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, max(v, .04), 1)), 'eye.R': dict(scale=(1, max(v, .04), 1))})
for i, n in enumerate(DARK):
    show(K, n, (11 + 2 * i, .98, (0, 0, 0)), (17 + i, 1.0, (0, 0, 0)), (HIT - 2, 1.0, (0, -.10, 0)), (HIT + 3, 1.0, (0, -.75, 0)), (HIT + 7 + i, (1.05, 1.08, 1.05), (0, -.85, 0)), (HIT + 9 + i, 0, (0, -.85, 0)))
show(K, 'fx_floor', (10, .15, (0, 0, 0)), (18, 1.0, (0, -.2, 0)), (HIT + 3, 1.15, (0, -.8, 0)), (HIT + 10, .3, (0, -.8, 0)), (HIT + 12, 0, (0, -.8, 0)))
show(K, 'fx_line', (HIT - 1, (.04, .04, 1)), (HIT, (1, 1, 1)), (HIT + 6, (1.04, 1, .8)), (HIT + 11, .02))
show(K, 'fx_line2', (HIT, .8), (HIT + 4, 1.0), (HIT + 12, 1.02), (HIT + 13, 0))
show(K, 'fx_sweep', (HIT + 5, .92), (HIT + 8, 1.0), (HIT + 14, 1.02), (HIT + 18, 0))
show(K, 'fx_moon', (HIT + 6, .15), (HIT + 11, 1.0), (HIT + 16, 1.12), (HIT + 19, 0))
show(K, 'fx_corona', (HIT + 5, .2, (0, -.8, 0)), (HIT + 11, .85, (0, -.8, 0)), (HIT + 16, 1.05, (0, -.8, 0)), (HIT + 18, 0, (0, -.8, 0)))
for i, (n, k) in enumerate(SLIV):
    show(K, n, (HIT + 6, .3, (0, 0, 0), (0, 0, 0)), (HIT + 11, .95, (.25 * k, .15, .22 + .08 * (i % 3)), (0, 40 * i, 30)), (HIT + 22, .8, (.45 * k, .2, -.15), (0, 40 * i + 90, 60)), (HIT + 29, 0, (.55 * k, .2, -.75), (0, 40 * i + 150, 80)))
m.play('attack', ATT, {9: GRIP(.12, .04), 20: GRIP(.30, .06), HIT - 2: GRIP(.34, -.10), HIT + 1: OUT(-.82), 51: OUT(-.88, .36), 59: NOTO, 67: CLICK}, K,
       night(dict(dir={9: SD, 67: SD}, drawn={HIT - 3: 0, HIT + 1: 1, 58: 1, 65: .12, 66: 0}, rim={9: 1, 15: 0, HIT + 4: 0, HIT + 9: 1.06, HIT + 14: 1}, msize={20: .96, HIT + 9: 1.12, HIT + 20: 1.16, 60: 1}), ATT), hit=HIT)

DEF, GA, GB = 68, 13, 47
STILL = lambda y=0.0, b=0.0: pose(-1, .10 + b, .80, 14, 1 + 6 * b, (0, .05 + y), hilt(LH, DIR0), tuple(-np.array(DIR0)), (-.3, .35, -.9), tuple(LH), DIR0, (-.9, .1, -.3), rpole=(-.8, -.1, -.5), lpole=(.8, .7, -.3))
K = m.blink({}, 58)
show(K, 'fx_shine', (GA - 1, .55), (GA + 4, 1.0), (27, 1.0), (31, 1.14, (0, .12, 0)), (37, 1.0, (0, 0, 0)), (GB, 1.0), (GB + 5, 0))
show(K, 'fx_ward', (GA - 3, .2), (GA + 4, 1.0), (27, .96), (31, 1.12), (37, 1.0), (GB, 1.0), (GB + 6, 0))
m.play('defend', DEF, {11: STILL(), 27: STILL(), 31: STILL(.08, .10), 37: STILL(), GB: STILL()}, K,
       night(dict(front={3: 0, 12: 1, GB: 1, GB + 12: 0}, msize={3: 1, 13: 2.32, 27: 2.28, 31: 2.40, 37: 2.28, GB: 2.28, GB + 12: 1}, mz={27: 0, 31: .12, 37: 0}, myaw={GA: 0, GB: 0}), DEF), guard=(GA, GB))

# Summon: a thin bright rim stands in the dark, turns once round itself, and she steps out of it.
SUM, STEP = 64, 26
hid = lambda p: (p.__setitem__('hips', dict(p['hips'], scale=.001)), p)[1]
walk = lambda y, d=.12: pose(1, d, .95, 10, 0, (0, y), (-.10, -.30, 1.15), (.92, -.10, .22), (.10, .95, -.2), tuple(LH), DIR0, (-.9, .2, -.3), rpole=(-.9, .1, -.5), lpole=(.9, .5, -.5))
K = {}
for f_, v in ((0, .04), (30, .04), (35, 1.7), (46, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_corona', (4, .15), (14, .55), (24, .50), (33, .95), (39, 0))
show(K, 'fx_floor', (3, .1), (14, .60), (28, .62), (38, 0))
for i, (n, k) in enumerate(SLIV):
    o_ = A(-1.7 * k, 4.25, 0) * 1.0
    b_ = 2 * pi * i / 10
    show(K, n, (24, .3, tuple(o_ + A(.8 * cos(b_), .1, .8 * sin(b_)))), (31, 1.3, tuple(o_ + A(1.15 * cos(b_), -.1, 1.1 * sin(b_)))), (43, 0, tuple(o_ + A(1.3 * cos(b_), -.1, 1.25 * sin(b_) - .4))))
MP = (0, .18, 1.28)
m.play('summon', SUM, {0: hid(walk(.25)), STEP - 4: hid(walk(.25)), STEP + 3: walk(.12), 42: walk(-.16, .16), SUM: READY}, K,
       night(dict(free={0: 1, 30: 1, 46: 0}, mpos={0: MP, 30: MP, 46: MP}, msize={0: .30, 9: 1.9, 24: 2.05, 32: 2.15, 46: 1.05}, myaw={0: -90, 4: -90, 24: 360, SUM: 360}, rim={0: .9, 5: 1}, disc={0: 0, 24: 0, 34: 1}), SUM))

if '--parts' in sys.argv:
    import re
    sys.argv.remove('--parts')
    m._dress()
    G_ = {}
    for p_ in m.parts:
        k = (re.sub(r'\d.*|\..*', '', list(p_.w[1])[0]), p_.mat[:5]); G_[k] = G_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(G_.items(), key=lambda x: -x[1])[:30]:
        print(v, k)
    print('total', sum(G_.values()))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=51, yaw=14, pitch=-6, zoom=1.22, shift=(-.06, .02)), ao_tint='#2a2850', ao=0 if '--draft' in sys.argv else .5, soft=1)

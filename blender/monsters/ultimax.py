"""Duarchon, the Last Throne: Glitchara and Hiscorion in one body, the last boss of the game as its hero. Dark armour under a long coat of cyan light panels,
a crown of golden blocks over a black visor with two eyes of pixels, a golden halo broken in two, and six floating cubes: wings, then a cannon, then a blade.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape

m = Human('ultimax', 'Duarchon, the Last Throne', H=3.15, build='m', deck='Arcade', role='fusion', attribute='THUNDER', type='Warrior', level=8,
          atk=3000, defense=2300, accent='#35d0f2', range='ranged',
          lore='The heroine reached the last room and found the throne empty, and the king of that room found her sword. '
               'What rose from the seat had two hearts and one name, and the game has not ended since.')
m.budget = 120000
_ring = ring
ring = lambda *a, **k: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(*a, **k))
U = m.U
C0, C1, C2, C3 = '#0b5f88', '#1fb0dc', '#3fd6f6', '#c4f7ff'              # cyan, dark to light
INK, NAVY, SLATE = '#0f1730', '#1b2954', '#35508c'
WHITE, SIL = '#f4fbff', '#cfe3ee'
GO0, GO1, GO2 = '#b8741a', '#ffc23a', '#ffe9a0'
MAG, YEL = '#ff2f7e', '#ffdf4a'
GC, GB_, GY, GM = 'glow:#7fe9ff', 'glow:#3fd6f6', 'glow:' + YEL, 'glow:' + MAG
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U
seen = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)


def cube(s, col, mat='bone', b=.24):
    """A block with softly rounded edges."""
    s = (s,) * 3 if np.isscalar(s) else s
    return block(s, bevel=min(s) * b, seg=3, sharp=180).paint(col).use(mat)


def disc(r, h, seg=36, soft=.35):
    e = min(h, r) * soft
    return lathe([(0, 0), (r, 0), (r, h - e), (r - .3 * e, h - .3 * e), (r - e, h), (0, h)], seg, 1, 180)


m.hands(left=70, right=95)
m.suit(INK, lines=False)

# ---------------------------------------------------------------- helmet: dark glass over the whole face, two eyes drawn in pixels, a crown of blocks
shape = _helm_shape(m, keel=.050, muzzle=.050, wide=.97, brow=.015, top=.54, jaw=.27)
F = Form(m, shape, 128, 72)
lowg = lambda c: 145.6 + .30 * c.ax
upg = lambda c: 155.4 + .16 * c.ax - .008 * c.ax ** 2
F.shell(lambda c: lo(hi(c.z - upg(c), (c.aa - 1.26) * 9), c.z - 140.8 - 1.5 * cos(c.az * 2)), .042, lambda c: ramp([(0, C0), (.45, C1), (1, C2)], (c.z - 143) / 20), WHITE, mat='bone', trim_r=.010, trim_mat='bone')
F.shell(lambda c: lo(c.z - lowg(c) + .5, upg(c) + .6 - c.z, (1.33 - c.aa) * 9), .022, lambda c: ramp([(0, '#0b1430'), (.6, '#080d20'), (1, '#1d4580')], (c.z - 145) / 11), None, mat='gem', relax=5)
F.shell(lambda c: lo(lowg(c) - c.z, (1.22 - c.aa) * 9 - .30 * np.maximum(147 - c.z, 0), c.z - 139.6 + .24 * c.ax), .060, lambda c: ramp([(0, NAVY), (1, SLATE)], (c.z - 139) / 9), WHITE, mat='bone', trim_r=.010, trim_mat='bone')
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(g.paint(INK).use('cloth').surface('smooth', 0, 0), 'head')


def on_form(xs, zs, off):
    """Points and normals on the helmet at x, z in cm."""
    S = [F.spot(x, z) for x, z in zip(xs, zs)]
    return np.array([s[0] + s[1] * off * U for s in S]), np.array([s[1] for s in S])


PX = 1.52                                                                # one pixel, in centimetres
EYE = [(0, 0), (1, 0), (2, 0), (1, 1), (2, 1), (3, 1), (3, 2), (4, 2), (4, 1)]   # a hard wedge that climbs outwards in steps
for q, n in SIDES:
    c = m.on_face(q * .20, -.05)
    m.bone('eye' + n, c, c + UP * .12 * U, 'head')
    for i, j in EYE:
        xc, zc = q * (1.35 + i * PX), 148.6 + j * PX * 1.12
        k = np.linspace(-.46, .46, 4)
        P, N = on_form(xc + k * PX, np.full(4, zc), .040)
        hot = (i, j) in ((2, 1),)
        m.add(sweep(P, N, .53 * PX / 22.16 * U, .010 * U, 0, 12, 0, True, .4).paint('#fffbe0' if hot else YEL).use('glow:#ffffff' if hot else GY), 'eye' + n)
for n in ('mouth', 'shout'):
    m.bone(n, m.on_face(0, -.3), m.on_face(0, -.3) + UP * .08 * U, 'head')
# the crown: a golden band and seven blocks on it that climb towards the brow in clear steps
az = np.linspace(-pi, pi, 80, endpoint=False)
elv = lambda a: .46 + .10 * cos(a)
rows = []
for dz, o in ((-.075, .040), (-.080, .085), (-.055, .100), (.055, .100), (.080, .085), (.075, .040)):
    q = shape(az, elv(az) + dz); n_ = q - m.HC; n_ /= np.linalg.norm(n_, axis=1, keepdims=True); rows.append(q + n_ * o * U)
g = rings(rows); g.col[:, :3] = ramp([(0, GO0), (1, GO1)], np.repeat([0, .4, .8, 1, .8, .2], 80))
m.add(g.use('metal'), 'head')
for i in range(-3, 4):
    a_ = i * .46
    p = shape(np.array([a_]), np.array([elv(a_)]))[0]
    r_ = unit((p - m.HC) * [1, 1, 0]); h = (.36, .31, .25, .18)[abs(i)]
    up_ = unit(UP + r_ * .22)
    w_ = (.27, .215, .20, .18)[abs(i)]
    m.add(block((w_ * U, .15 * U, h * U), bevel=.040 * U, seg=3, sharp=180).aim(p + r_ * .10 * U + up_ * (h / 2 + .02) * U, up_, r_).grad(GO0, GO2, tuple(up_)).use('metal'), 'head')
    if abs(i) < 3:
        m.add(cube((.085 * U, .035 * U, .085 * U), (MAG, C2, C2)[abs(i)], (GM, GB_, GB_)[abs(i)], .3).aim(p + r_ * .178 * U + up_ * (h * .62) * U, up_, r_), 'head')
for sx, L, H_ in ((0, 1.75, .30), (.55, 1.05, .15), (-.55, 1.05, .15)):    # three shells drawn back over the crown of the head
    phi = np.linspace(.85, 1.80, 18)
    d = np.stack([np.full(18, sin(sx)), -cos(phi) * cos(sx), sin(phi) * cos(sx)], 1)
    on = shape(np.arctan2(d[:, 0], -d[:, 1]), np.arcsin(np.clip(d[:, 2], -1, 1)))
    n_ = on - m.HC; n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    P = on + n_ * .045 * U; T = unit(P[-1] - P[-3]); more = np.linspace(0, 1, 12)[1:, None]
    Q = np.vstack([P, P[-1] + (T * more + unit(A(sx * .2, .9, .35)) * more ** 2 * .35) * L * .45 * U])
    NN = np.vstack([n_, np.tile(unit(A(sx * .5, -.35, 1)), (11, 1))]); k = np.linspace(0, 1, len(Q))
    hg = H_ * U * sin(pi * np.clip(k * .8 + .04, 0, 1)) ** .9 * np.maximum(1 - k ** 5, .15)
    g = sweep(Q + NN * (hg * .25)[:, None], NN, (.21 if sx == 0 else .13) * U * np.maximum(np.minimum(1, k * 5 + .2) * (1 - k ** 4.5) ** .6, .12), np.maximum(hg * .62, .015 * U), 0, 18, 0, True, .8)
    g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], g.t); g.tint(C3, smoothstep(np.abs(g.u), .16, .08) * g.top * (sx == 0))
    m.add(g.use('bone'), 'head')
for q, n in SIDES:                                                       # a square cover over each ear, a lit pixel in it
    o, e = m.HC + V(q * .40, .08, -.08), unit(A(q, .02, .08))
    m.add(block((.36 * U, .16 * U, .40 * U), bevel=.06 * U, seg=3, sharp=180).aim(o, UP, e).grad(NAVY, SLATE).use('bone'), 'head')
    m.add(cube((.15 * U, .04 * U, .15 * U), C2, GB_, .3).aim(o + e * .085 * U, UP, e), 'head')

# ---------------------------------------------------------------- trunk: two dark shells, the heart, the open coat with a high collar
bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
vee = lambda c: np.maximum(10 - c.ax, 0) * (c.y < 2)
m.shell(lambda c: lo(c.z - 96, 117.5 - c.z, c.trunk + 1), .022, lambda c: ramp([(0, INK), (1, NAVY)], (c.z - 96) / 22), None, mat='bone', relax=14,
        lift=lambda c: .018 * np.abs(sin((c.z - 97 + .22 * vee(c)) * pi / 6.6)) ** .7)
m.shell(lambda c: lo(c.z - 112.0 + .46 * vee(c), bust(c), 13.0 - c.ax, c.trunk + 1), .056, lambda c: ramp([(0, NAVY), (1, '#4a69a8')], (c.z - 108) / 24), GO1, mat='bone', trim_r=.014, relax=16)
for k in range(2):
    m.draw([(x_, 114.2 - 3.6 * k + 5.8 * (x_ / 9) ** 1.3) for x_ in (.5, 1.6, 3, 4.6, 6.2, 7.6)], off=.068, r=.012 - .003 * k, col=(C2, C3)[k], mirror=True, mat=GB_)
m.draw([(2.6, 126.6), (6, 127.4), (9.4, 126.0)], off=.060, r=.008, col=INK, mirror=True, mat='bone')
m.gorget((NAVY, SLATE), 2, trim=GO1, high=140.0, point=2.0)
s0 = m.spot(0, 121.5)                                                    # the heart: a cube on its corner in a golden frame
hn = unit(s0[1] * [0, 1, .5]); hb = s0[0] + hn * .10 * U; hu = unit(UP - hn * hn[2]); hx = unit(np.cross(hu, hn))
dm = lambda r_, h_, b_, c_, mt: m.add(block((r_ * U, h_ * U, r_ * U), bevel=b_ * U, seg=3, sharp=180).rot(y=45).aim(hb, hu, hn).paint(c_).use(mt), 'chest')
dm(.42, .10, .045, GO1, 'metal'); dm(.32, .16, .05, INK, 'bone'); dm(.24, .24, .07, MAG, GM); dm(.11, .30, .04, '#ffd0e2', 'glow:#ffffff')

opening = lambda c: c.ax - 6.2 - .06 * np.maximum(c.z - 104, 0) - .010 * np.maximum(c.z - 124, 0) ** 2 + 60 * (c.y > 0)
m.shell(lambda c: lo(136.8 - c.z, c.z - 97.5, opening(c), c.trunk + 2.2), .104, lambda c: ramp([(0, C0), (.45, C1), (1, C2)], (c.z - 96) / 40), None, mat='cloth', relax=14)
m.shell(lambda c: lo(132.5 - c.z, c.z - 97.0, opening(c) + 1.3, 4.6 - opening(c) + .07 * (c.z - 104), c.trunk + 2.2), .128, lambda c: ramp([(0, INK), (1, SLATE)], (c.z - 98) / 36), WHITE, mat='bone', trim_r=.018, trim_mat='bone', relax=3)
m.shell(lambda c: lo((.95 - c.up) * 29, c.arm + 2.0), .062, lambda c: ramp([(0, C2), (1, C0)], c.up), None, mat='cloth', relax=6, lift=lambda c: .035 * smoothstep(c.up, .0, .7))
a = np.linspace(-pi * .76, pi * .76, 61) + pi                            # the collar rises like the back of a throne
nk = m.P['neck']
R = []
for r0, z0 in ((.52, -.40), (.57, -.10), (.65, .24), (.75, .58), (.80, .70), (.785, .64), (.65, .20), (.53, -.10), (.46, -.36)):
    up1 = .42 + .58 * np.maximum(-cos(a), 0) ** .7
    R.append(np.stack([nk[0] + r0 * 1.12 * sin(a) * U, nk[1] + .06 * U - r0 * .94 * cos(a) * U, nk[2] + (z0 * (up1 if z0 > 0 else 1) - (.12 * np.maximum(cos(a), 0) if z0 < 0 else 0)) * U], 1))
G = np.array(R); k_, n_ = G.shape[:2]
f = [(i * k_ + j, i * k_ + (j + 1) % k_, (i + 1) * k_ + (j + 1) % k_, (i + 1) * k_ + j) for i in range(n_ - 1) for j in range(k_)] + [tuple(range(k_))[::-1], tuple((n_ - 1) * k_ + j for j in range(k_))]
g = Geo(G.transpose(1, 0, 2).reshape(-1, 3), f, mat='cloth', sharp=180)
kk = np.tile(np.arange(k_), n_)
g.col[:, :3] = ramp([(0, C1), (1, C2)], np.clip(kk / 3.5, 0, 1)); g.tint(NAVY, (kk >= 5) * 1.0)
if (g.normals()[kk == 1] * (g.v[kk == 1] - nk)).sum() < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g, 'chest')
rim_ = np.vstack([G[:5, 0], G[4], G[4::-1, -1]])
m.add(cord(rim_, np.tile(UP, (len(rim_), 1)), .018 * U, 1, False, None, WHITE, 8, 'bone'), 'chest')
# his back: a square of light panels round a golden block, the sign of the last stage
s0 = m.spot(0, 118.5, True)
bn = unit(s0[1] * [0, 1, .3]); bo = s0[0] + bn * .15 * U; bu = unit(UP - bn * bn[2]); bx = unit(np.cross(bu, bn))
for x, z, c_, mt, r_, h_ in [(i * .30, j * .30, C2 if abs(i) + abs(j) == 1 else C3, GB_ if abs(i) + abs(j) == 1 else GC, .25, .09) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j] + [(0, 0, GO1, 'metal', .29, .20)]:
    m.add(block((r_ * U, h_ * U, r_ * U), bevel=.05 * U, seg=3, sharp=180).aim(bo + (bx * x + bu * z) * U + bn * .04 * U, bu, bn).paint(c_).use(mt), 'chest')
m.add(block((1.04 * U, .10 * U, 1.04 * U), bevel=.045 * U, seg=3, sharp=180).aim(bo, bu, bn).paint(NAVY).use('bone'), 'chest')

# ---------------------------------------------------------------- shoulders: three great blocks in steps; those on his left have slipped, with bright cut edges
for q, n in SIDES:
    S = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n, S, S + V(q * .5, 0, 0), 'chest')
    e = unit(A(q * .42, .02, .90)); s_ = unit(A(q, 0, 0) - e * (A(q, 0, 0) @ e))
    for k, (dx, dz, sx, sy, sz) in enumerate(((.34, -.16, .74, 1.02, .36), (.24, .16, .74, .84, .32), (.12, .43, .56, .60, .28))):
        slip = (0, .15, -.13)[k] if q > 0 else 0
        c = S + s_ * dx * U + e * dz * U + A(0, slip, 0) * U
        g = block((sx * U, sy * U, sz * U), bevel=.105 * U, seg=3, sharp=180).aim(c, e, FRONT)
        g.grad((C0, C1, C1)[k], (C1, C2, C3)[k], tuple(e))
        m.add(g.use('bone'), pad)
        if q > 0 and k:                                                  # the cut: a line of magenta and one of yellow
            for y_, c_, mt in ((-sy / 2 - .012, MAG, GM), (sy / 2 + .012, YEL, GY)):
                m.add(block((sx * .80 * U, .035 * U, sz * .20 * U), bevel=.015 * U, seg=2, sharp=180).aim(c + FRONT * -y_ * U, e, FRONT).paint(c_).use(mt), pad)
        if q < 0:
            m.add(block((sx * .58 * U, .035 * U, .055 * U), bevel=.015 * U, seg=2, sharp=180).aim(c + FRONT * (sy / 2 + .006) * U, e, FRONT).paint(C3).use(GC), pad)
    c = S + s_ * .34 * U - e * .355 * U
    m.add(block((.78 * U, 1.06 * U, .07 * U), bevel=.030 * U, seg=3, sharp=180).aim(c, e, FRONT).paint(GO1).use('metal'), pad)

# ---------------------------------------------------------------- arms: dark sleeves, long vambraces with a stepped edge
for q, n in SIDES:
    a = np.linspace(0, 2 * pi, 40, endpoint=False)
    E, Wr = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    fd = unit(Wr - E); g_, ax, pn = m.grip[q]; kd = unit(-pn - fd * (-pn @ fd)); sd = np.cross(fd, kd); L = np.linalg.norm(Wr - E) / U
    sq = lambda r, p=.62: np.outer(np.sign(cos(a)) * np.abs(cos(a)) ** p * r, sd) * U + np.outer(np.sign(sin(a)) * np.abs(sin(a)) ** p * r, kd) * U
    R = [E + fd * t_ * L * U + sq(r) for t_, r in ((.10, .20), (.05, .29), (.09, .335), (.35, .325), (.75, .285), (1.00, .270), (1.05, .235), (1.02, .17))]
    g = rings(R); g.col[:, :3] = ramp([(0, C2), (.5, C1), (1, C0)], np.repeat(np.linspace(0, 1, 8), 40))
    m.add(g.use('bone'), 'fore' + n)
    m.add(cord(R[2], R[2] - R[2].mean(0), .026 * U, 1, True, None, GO1, 8), 'fore' + n)
    m.add(cord(R[5], R[5] - R[5].mean(0), .018 * U, 1, True, None, WHITE, 8, 'bone'), 'fore' + n)
    for k, (t_, w_, h_) in enumerate(((.26, .38, .30), (.50, .31, .27), (.72, .25, .24))):                 # three blocks on the back of it, falling in steps
        m.add(block((w_ * U, (.18 - .03 * k) * U, .235 * L * U), bevel=.045 * U, seg=3, sharp=180).aim(E + fd * t_ * L * U + kd * (.335 - .02 * k) * U, fd, kd).grad(NAVY, SLATE, tuple(kd)).use('bone'), 'fore' + n)
        m.add(block((w_ * .55 * U, .04 * U, .06 * U), bevel=.015 * U, seg=2, sharp=180).aim(E + fd * t_ * L * U + kd * (.43 - .035 * k) * U, fd, kd).paint(C2).use(GB_), 'fore' + n)
    c0 = Wr + fd * .20 * U
    m.add(block((.36 * U, .10 * U, .34 * U), bevel=.045 * U, seg=3, sharp=180).aim(c0 + kd * .13 * U + fd * .05 * U, fd, kd).grad(C1, C2, tuple(kd)).use('bone'), 'hand' + n)

# ---------------------------------------------------------------- legs
m.shell(lambda c: lo((c.th - .10) * 40, (.86 - c.th) * 40, c.leg + 4), .050, lambda c: ramp([(0, SLATE), (.6, NAVY), (1, NAVY)], c.th), None, mat='bone', relax=14)
m.shoes(C1, INK, shaft=None, trim=GO1)
m.shell(lambda c: lo((c.sh - .10) * 37 + 4 * cos(seen(c)), (.98 - c.sh) * 37, c.leg), .064, lambda c: ramp([(0, C2), (.5, C1), (1, C0)], c.sh), GO1, mat='bone', trim_r=.017, relax=10, lift=lambda c: .035 * smoothstep(c.sh, .5, .1))
for q, n in SIDES:
    o, e = (m.limb('thigh' + n, np.array([k]), np.array([.35]), np.array([w_ * U]))[0] for k, w_ in ((.24, .10), (.86, .11)))
    g = petal(o, e - o, FRONT + A(q * .35, 0, 0), np.linalg.norm(e - o), .60 * U, 4, bud(14, .20, .70, .50), .055 * U, -.30, 18, 4)
    m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], NAVY, GO1, .07).use('bone'), 'thigh' + n)
    Kn = m.limb('shin' + n, np.array([.05]), np.array([0.]), np.array([.07 * U]))[0]
    for k, (w_, h_, dz, y_) in enumerate(((.40, .34, .02, .02), (.28, .24, .16, .10))):                   # the knee: two blocks in steps
        m.add(block((w_ * U, .20 * U, h_ * U), bevel=.060 * U, seg=3, sharp=180).move(*(Kn + V(0, -y_, dz))).grad((C1, GO1)[k], (C2, GO2)[k]).use(('bone', 'metal')[k]), 'shin' + n)
    lo_, hi_ = (m.limb('shin' + n, np.array([k]), np.array([0.]), np.array([o_ * U]))[0] for k, o_ in ((.86, .080), (.24, .098)))
    m.add(sweep(np.array([lo_ + (hi_ - lo_) * k for k in np.linspace(0, 1, 10)]), FRONT, U * np.linspace(.060, .115, 10), .030 * U, 0, 12, 0, True, .5).grad(NAVY, SLATE).use('bone'), 'shin' + n)
    m.add(sweep(np.array([lo_ + (hi_ - lo_) * k + FRONT * .034 * U for k in np.linspace(.12, .90, 8)]), FRONT, .022 * U, .012 * U, 0, 8).paint(C3).use(GC), 'shin' + n)

# ---------------------------------------------------------------- the long coat: a dark lining, over it broad panels of light that end in steps
m.skirt(99.5, 3.55, .95, gap=2.0, pleats=4, col=(INK, NAVY), inside='#0c1228', trim=None, off=.10, deep=.04, nb=12, seg=72, hem=lambda b: .80 + .10 * float(smoothstep(abs(b), 1.2, 2.8)), thick=.03)


def light_panel(aa, L, W, c0=C1, c1=C2):
    """One long panel of the coat: a curved plate that hangs on the skirt's bones, a bright rim, a second plate and lit pixels at its foot."""
    r_ = A(sin(aa), -cos(aa), 0)
    o = m.torso(np.array([aa]), 100.0, np.array([.155 * U]))[0]
    q = np.concatenate([np.linspace(0, .9, 15), [.95, .98, 1.0]])
    P = o + np.outer(-q * L * U, UP) + np.outer(1.12 * U * (1 - (1 - np.clip(q * L / 3.55, 0, 1.2) / 1.25) ** 1.7), r_)
    w = W / 2 * U * (.60 + .40 * smoothstep(q, 0, .6)) * np.interp(q, [0, .95, .98, 1], [1, 1, .97, .88])
    fa = (aa % (2 * pi)) / (2 * pi) * 12; j0, fr = int(fa) % 12, fa % 1

    def wt(t):
        k = t * L / 3.55
        u, u2 = smoothstep(k, .02, .40), smoothstep(k, .40, .72)
        d = {'hips': 1 - u}
        for j, h in ((j0, 1 - fr), ((j0 + 1) % 12, fr)):
            d[f'sk{j}'] = u * (1 - u2) * h; d[f'sk{j}b'] = u * u2 * h
        return d

    def lay(g, t):
        g.w = ('map', wt(t), 0); m.add(g)
    g = sweep(P, r_, w, .024 * U, -.12, 22, 0, True, .7)
    g.col[:, :3] = ramp([(0, C0), (.35, c0), (1, c1)], g.t)
    lay(g.use('bone'), g.t)
    T, Sd, N = frame_along(P, r_)
    e = 18
    ed = lambda s_, k: P + Sd * (w * k * s_)[:, None] + N * (.026 * U - .12 * w * (k * k - .5))[:, None]
    Q = np.vstack([ed(1, .96)[:e], ed(-1, .96)[:e][::-1]]); t_ = np.concatenate([q[:e], q[:e][::-1]])
    lay(cord(Q, r_, .020 * U, 1, False, None, WHITE, 6, 'bone'), np.concatenate([np.repeat(t_, 6), [0, 0]]))
    i0, i1 = 6, 15                                                       # an inlaid pane of light in the lower half
    g = sweep(P[i0:i1] + N[i0:i1] * .070 * U, r_, w[i0:i1] * .42, .030 * U, -.05, 12, 0, True, .45)
    g.col[:, :3] = ramp([(0, C2), (1, C3)], g.t)
    lay(g.use(GC), q[i0] + g.t * (q[i1 - 1] - q[i0]))
    foot, fr_ = P[-1], (Sd[-1], N[-1], T[-1])                             # pixels that come loose under the hem
    for x, dz, s_, c_ in ((-.26, .16, .17, c1), (.20, .22, .21, c0), (-.04, .46, .13, C3)):
        g = block((s_ * U,) * 3, bevel=.045 * U, seg=2, sharp=180).aim(foot + fr_[0] * x * W * U + fr_[2] * dz * U, UP, r_).paint(c_).use('bone')
        lay(g, np.ones(len(g.v)))


for aa, L, W in ((1.22, 2.75, .92), (1.98, 3.25, 1.05), (2.74, 3.60, 1.02)):
    light_panel(aa, L, W); light_panel(-aa, L, W)
m.panel(0, 99.0, 2.25, .62, (INK, NAVY), GO1, off=.15, tip=.35, inside=INK, prefix='tab')
for k, (b_, c_, mt) in enumerate((('tab0', C2, GB_), ('tab0b', YEL, GY), ('tab0b', C2, GB_))):       # three lit squares down the tabard
    h_, t_ = m.bones['tab0'][0], m.bones['tab0b'][1]
    p = h_ + (t_ - h_) * (.30, .56, .78)[k]
    m.add(block((.15 * U, .05 * U, .15 * U), bevel=.02 * U, seg=2, sharp=180).rot(y=45).move(*(p + FRONT * (.075, .095, .075)[k] * U)).paint(c_).use(mt), b_)
m.belt(100.2, .19, .12, INK, GO1, thick=.050)
f0 = m.torso(np.zeros(1), 100.2, np.array([.205 * U]))[0]
m.add(block((.62 * U, .13 * U, .36 * U), bevel=.055 * U, seg=3, sharp=180).move(*f0).grad(GO0, GO2).use('metal'), 'hips')
for i in (-1, 0, 1):
    m.add(cube((.115 * U, .05 * U, .16 * U), (C2, YEL, C2)[i + 1], (GB_, GY, GB_)[i + 1], .28).move(*(f0 + V(i * .165, -.070, 0))), 'hips')

# ---------------------------------------------------------------- the halo behind him: a golden ring broken into two halves that no longer meet
HC_, HR = A(0, m.P['neck'][1] + .95 * U, m.HC[2] - .20 * U), 1.98 * U
for q, n in SIDES:
    m.bone('halo' + n, HC_, HC_ + UP * .4 * U, 'chest')
    t = np.linspace(math.radians(11), math.radians(169), 46)
    P = HC_ + np.stack([q * HR * sin(t), 0 * t, HR * cos(t)], 1) + A(q * .06, 0, q * .10) * U
    k = np.linspace(0, 1, 46)
    out_ = P - P.mean(0) * 0 - HC_; out_ /= np.linalg.norm(out_, axis=1, keepdims=True)
    g = sweep(P, FRONT, .125 * U, .055 * U, 0, 14, 0, True, .55); g.paint(GO1); g.tint(GO2, smoothstep(g.u * (1 if q > 0 else -1), -.2, .9)); m.add(g.use('metal'), 'halo' + n)
    for s_ in (1, -1):
        m.add(sweep(P[3:-3] + FRONT * .062 * U * s_, FRONT, .035 * U, .012 * U, 0, 8).paint('#fff3b0').use(GY), 'halo' + n)
    for i, s in ((0, .30), (-1, .30), (23, .36)):                        # blocks at the broken ends and in the middle
        m.add(block((s * U, .20 * U, s * U), bevel=.05 * U, seg=3, sharp=180).aim(P[i], out_[i], FRONT).grad(GO0, GO2).use('metal'), 'halo' + n)
        m.add(cube((s * .42 * U, .06 * U, s * .42 * U), C2, GB_, .3).aim(P[i] + FRONT * .095 * U, out_[i], FRONT), 'halo' + n)

# ---------------------------------------------------------------- six cubes, each with a folding blade of light
CS = .40
WING = []
for q, n in SIDES:
    for k, (p, d, L) in enumerate((((1.02, .82, 2.92), (.76, .18, .58), 1.08), ((1.14, .80, 2.32), (.97, .24, .10), 1.10), ((1.00, .72, 1.74), (.86, .24, -.42), .92))):
        p, d = A(*p) * [q, 1, 1], unit(A(*d) * [q, 1, 1])
        fr_ = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, fr_)
        i = len(WING)
        b = m.bone(f'cube{i}', p, p + d * .3, 'root'); fb = m.bone(f'fin{i}', p + d * CS * .3, p + d * CS * .3 + d * .5, b)
        WING.append((p, np.array([sd, -fr_, d]).T, q, k))
        put = lambda g: g.aim(p, d, fr_)
        g = block((CS,) * 3, bevel=.062, seg=3, sharp=180).aim(p, d, fr_); g.grad(C0, C2, tuple(unit(d * .3 + UP))); m.add(g.use('bone'), b)
        for ax_, s_ in ((0, 1), (0, -1), (1, 1), (1, -1), (2, -1), (2, 1)):   # a dark inset with a lit square in every face
            e = [sd, fr_, d][ax_] * s_; u_ = [d, d, fr_][ax_]
            m.add(block((CS * .62, .030, CS * .62), bevel=.012, seg=1, sharp=180).aim(p + e * (CS / 2 + .001), u_, e).paint(INK).use('bone'), b)
            c_, mt = ((GO1, 'metal') if ax_ == 1 else (C2, GB_))
            m.add(block((CS * .36, .036, CS * .36), bevel=.014, seg=2, sharp=180).aim(p + e * (CS / 2 + .012), u_, e).paint(c_).use(mt), b)
        o = p + d * CS * .30                                             # the blade: a long smooth plate with a rim of light
        t = np.linspace(0, 1, 20)                                            # it starts as broad as the cube and sweeps up like a sickle
        up_ = unit(UP - d * d[2])
        P = o + np.outer(t * (L + .1), d) + np.outer(.30 * L * t ** 2.2, up_) + np.outer(.10 * t ** 2, -fr_)
        w = .165 * np.interp(t, [0, .25, .5, .8, .93, 1], [.95, 1.12, 1.0, .58, .30, .10])
        P = P - up_ * (w * .35)[:, None]
        g = sweep(P, fr_, w, .026 * (1 - .5 * t), 0, 20, .014, True, .8)
        m.add(tone(g, [(0, C0), (.35, C1), (.8, C2), (1, C3)], None, WHITE, .12).use('bone'), fb)
        T_, Sd, N_ = frame_along(P, fr_)
        for k_, z_ in ((.42, .030), (-.10, .030), (.42, -.026), (-.10, -.026)):
            m.add(sweep((P + Sd * (w * k_)[:, None] + N_ * z_)[4:17], fr_, .014, .010, 0, 8).paint(C3).use(GC), fb)

def fists(p, L, R, lp=(.7, .5, -.9), rp=(-.7, .5, -.9), Ld=(0, -1, .15), Rd=(0, -1, .15), Lk=(1, 0, .4), Rk=(-1, 0, .4)):
    """Wrists at L and R (in heads); d = where the forearm-line of the fist points, k = where the back of the hand looks."""
    for q, n, at, d, k, po in ((1, '.L', L, Ld, Lk, lp), (-1, '.R', R, Rd, Rk, rp)):
        g_, ax, pn = m.grip[q]
        w0 = m.P['wrist'] * [q, 1, 1]
        fd = unit(w0 - m.P['elbow'] * [q, 1, 1]); kd = unit(-pn - fd * (-pn @ fd))
        d = unit(d); k = unit(np.asarray(k, float) - d * (np.asarray(k, float) @ d))
        W = Matrix([list(d), list(k), list(np.cross(d, k))]).transposed() @ Matrix([list(fd), list(kd), list(np.cross(fd, kd))])
        m.place(p, 'arm' + n, A(*at) * U, po, W.to_quaternion())
    return p



READY = fists(m.stand(-1, 4, 1.75, -4), (1.30, -1.65, 5.00), (-1.45, -.35, 4.15), Ld=(.25, -.95, .15), Rd=(-.20, -.50, -.80), lp=(.9, .7, -.7), rp=(-.9, .7, -.5), Lk=(.25, .1, -1), Rk=(-1, -.2, .1))
READY['chest'] = (-4, *READY['chest'][1:])
m.stance(READY)
m._dress()
for f_ in m._forms:
    f_._dress()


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


for g in m.parts:
    if g.mat == 'skin' and g.w[0] == 'skin':
        g.decimate(1700)
    if g.mat in ('skin', 'bone', 'metal', 'cloth') and g.w[0] == 'map' and sum(len(q) - 2 for q in g.f) > 900:
        lighten(g, dict(skin=.26, bone=.50, metal=.50, cloth=.80)[g.mat])

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def frame4(R, w, c, mat, th=.5):
    """A square frame with round corners in the XY plane."""
    a = np.linspace(0, 2 * pi, 48, endpoint=False)
    e = lambda r: np.stack([np.sign(cos(a)) * np.abs(cos(a)) ** .35 * r, np.sign(sin(a)) * np.abs(sin(a)) ** .35 * r, 0 * a], 1)
    return rings([np.vstack([e(r) + UP * h]) for r, h in ((R - w, -w * th), (R, -w * th), (R, w * th), (R - w, w * th), (R - w, -w * th))]).paint(c).use(mat)


HIT, ATT = 48, 86
GX, GY_, GZ = -.05, -1.02, 1.72                                          # the back end of the cannon
MUZ = A(GX, -2.52, GZ)
END = A(0, -6.4, 1.50)
AX = unit(END - MUZ); BL = np.linalg.norm(END - MUZ)


def beam(R0, R1, c0, c1, al, n=40):
    """An open sleeve of light along the shot, bright at the cannon and at its far end."""
    t = np.linspace(0, 1, 14)
    ex, ey = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX)); a = np.linspace(0, 2 * pi, n, endpoint=False)
    r = np.interp(t, [0, .06, .9, 1], [R0 * .55, R0, R1, R1 * 1.15])
    v = [MUZ + AX * BL * x + (np.outer(cos(a), ex) + np.outer(sin(a), ey)) * q for x, q in zip(t, r)]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(13) for j in range(n)]
    c = np.concatenate([np.repeat(mix(c0, c1, t), n, 0), np.repeat(al * np.interp(t, [0, .1, .85, 1], [1, .85, .8, 0]), n)[:, None]], 1)
    return Geo(np.vstack(v), f, c, 'fx', 180)


fxb('fx_beam', MUZ, AX, 1.0)
m.add(rod(np.array([MUZ + AX * BL * k for k in (0, .02, .5, .97, 1.0)]), [.10, .19, .22, .24, .10], 24, 3).paint('#f4feff').use('glow:#ffffff'), 'fx_beam')
m.add(beam(.36, .42, '#dff9ff', C2, .75), 'fx_beam'); m.add(beam(.54, .62, C2, C1, .40), 'fx_beam')
for i in range(5):                                                       # square frames that run along the beam
    p_ = MUZ + AX * BL * (.12 + .19 * i)
    n = fxb(f'fx_fr{i}', p_, AX)
    m.add(frame4(.66 + .05 * i, .075, (YEL, C2, MAG, C2, YEL)[i], (GY, GB_, GM, GB_, GY)[i]).rot(z=18 * i).aim(p_, AX, UP), n)
fxb('fx_core', MUZ, AX); m.add(ball(.30, 24, 16).move(*(MUZ + A(0, .30, 0))).paint('#f4feff').use('glow:#ffffff'), 'fx_core')
m.add(star(1.25, 8, .16, '#ffffff', C2).aim(MUZ + A(0, .20, 0), (0, -.9, .43), UP), 'fx_core')
fxb('fx_star', END); m.add(star(2.6, 8, .13, '#ffffff', C2).aim(END, (0, -.62, .78), UP), 'fx_star'); m.add(star(1.7, 4, .16, '#ffffff', YEL).aim(END + A(0, .05, .05), (0, -.62, .78), UP), 'fx_star')
for i, (R_, w_, c_, mt) in enumerate(((1.0, .11, YEL, GY), (1.35, .08, C2, GB_))):
    n = fxb(f'fx_sq{i}', END); m.add(frame4(R_, w_, c_, mt).rot(z=45 * i).aim(END, unit(A(0, -.8, .6)), UP), n)
fxb('fx_ring', END * [1, 1, 0] + A(0, 0, .04)); m.add(disc_ring(1.6, .30, 72, '#ffffff', C2, .95, 0).move(END[0], END[1], .04), 'fx_ring')
BIT = []
for i in range(16):
    d = unit(A(cos(2.4 * i), .7 * sin(2.4 * i) - .1, .25 + .9 * ((i * 7) % 5) / 5))
    n = fxb(f'fx_bit{i}', END); s_ = (.24, .15, .19, .12)[i % 4]
    m.add(cube(s_, (C2, YEL, C1, MAG)[i % 4], ('bone', GY, 'bone', GM)[i % 4], .20).move(*END), n); BIT.append((n, d))
for i, (R_, w_, c_, mt) in enumerate(((1.25, .09, C2, GB_), (.95, .05, YEL, GY))):
    n = fxb(f'fx_floor{i}', A(0, 0, .03)); m.add(frame4(R_, w_, c_, mt, .15).rot(z=45 * i).move(0, 0, .03), n)
# the blade that the cubes draw: an edge of light round the row, a golden guard, a point
BX, BY = .0, -1.12
fxb('fx_blade', A(BX, BY, 1.62), UP, 1.0)
o_ = np.array([(-.29, 1.62), (.29, 1.62), (.34, 3.50), (.0, 4.20), (-.34, 3.50)])
for k_, th, c_, mt in ((1.0, .05, C2, GB_), (.80, .09, '#f4feff', 'glow:#ffffff')):
    m.add(extrude(np.array([(BX + x * k_, 1.62 + (z - 1.62) * (.5 + .5 * k_)) for x, z in o_]), th, .012, 1, 180).move(0, BY, 0).paint(c_).use(mt), 'fx_blade')
m.add(block((1.05, .20, .17), bevel=.06, seg=3, sharp=180).move(BX, BY, 1.55).grad(GO0, GO2).use('metal'), 'fx_blade')
m.add(rod(np.array([(BX, BY, 1.50), (BX, BY, 1.02)]), .055, 14, 1).paint(NAVY).use('bone'), 'fx_blade')
m.add(block((.17, .17, .17), bevel=.045, seg=3, sharp=180).move(BX, BY, .97).paint(GO1).use('metal'), 'fx_blade')
WALL = []                                                                # the wall: a field of light squares, wave after wave from the middle
for r_i in range(2):                                                    # two shields of light squares, one on each side of the blade
    n = fxb(f'fx_wall{r_i}', A(0, BY, 1.80), FRONT); WALL.append(n)
    for i in (1, 2):
        for j in range(-3 + i, 4 - i):
            m.add(block((.40, .055, .40), bevel=.055, seg=3, sharp=180).move((1 - 2 * r_i) * (.62 + .47 * (i - 1)), BY - .02, 1.80 + j * .47).paint((C2, C1)[i - 1]).use(GB_), n)
fxb('fx_wave', A(0, BY - .4, 1.75), FRONT); m.add(disc_ring(1.75, .30, 72, '#ffffff', C2, .95, 0).aim(A(0, BY - .4, 1.75), FRONT, UP), 'fx_wave')

# ---------------------------------------------------------------- the cubes: wings, cannon, blade, ring
E3 = np.eye(3)


def quat_of(M_):
    return Matrix(np.asarray(M_).tolist()).to_quaternion()


def place(name, i, a, f):
    """Where cube i belongs in a formation: point, true rotation, how far its blade is out."""
    p, B, q, k = WING[i]
    if name in ('wing', 'wide', 'fold'):
        c = np.array(a.at('chest', m.bones['chest'][0])); c0 = np.array(m.bones['chest'][0])
        W = quat(tuple(np.array(deg(a.d('chest').to_quaternion())) * [.35, .35, .55]))
        bob = .035 * sin(2 * pi * f / 45 - .9 * k - (0 if q > 0 else .5))
        turn = Quaternion((0, 1, 0), -q * (dict(wing=0, wide=.24, fold=-.62)[name] * (1.25 - .25 * k) + .03 * sin(2 * pi * f / 45 - .9 * k)))
        off = Vector(p - c0)
        if name == 'fold':
            off = Vector((off.x * .72, off.y + .10, off.z * .92))
        return Vector(c) + W @ (turn @ off) + Vector((0, 0, bob)), W @ turn, 1.0
    if name == 'gun':                                                    # two rows of three, a rail between them
        s_ = 1 if q > 0 else -1
        pos = Vector((GX, GY_ - .24 - .455 * k, GZ + s_ * .335))
        M_ = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).T              # blade side forward
        return pos, quat_of(M_ @ B.T), .02
    if name == 'open':                                                   # the rows part as the shot leaves
        pos, W, z = place('gun', i, a, f)
        return pos + Vector((0, .10, (1 if q > 0 else -1) * (.12 + .05 * k))), W, z
    if name == 'blade':
        j = k * 2 + (0 if q > 0 else 1)
        return Vector((BX, BY, 1.86 + .335 * j)), quat_of(E3 @ B.T), .02
    if name == 'ring':                                                   # a slow wheel round the kneeling figure
        w = 2 * pi * (k + (0 if q > 0 else 3)) / 6 + f * .085
        r_, u_ = A(sin(w), -cos(w), 0), A(cos(w), sin(w), 0)
        return Vector(r_ * 1.28 + A(0, .05, 1.05 + .16 * sin(w * 2))), quat_of(np.array([u_, r_, UP]).T @ E3), .02


def form(a, f, plan, swirl=.5):
    """Moves the cubes through the formations of a plan {frame: name}; each leaves a little after the one before it, on a bow."""
    t = sorted(plan)
    for i in range(6):
        k = WING[i][3]
        g_ = f - 1.1 * (k + (0 if WING[i][2] > 0 else .5))
        j = max([x for x in range(len(t)) if t[x] <= max(g_, t[0])])
        n0 = plan[t[j]]; n1 = plan[t[min(j + 1, len(t) - 1)]]
        p0, W0, z0 = place(n0, i, a, f)
        if n1 != n0:
            w = float(smoothstep(g_, t[j], t[min(j + 1, len(t) - 1)]))
            p1, W1, z1 = place(n1, i, a, f)
            if W0.dot(W1) < 0:
                W1 = -W1
            bow = Vector((WING[i][2] * swirl, 0, .25)) * math.sin(pi * w) if {n0, n1} - {'wing', 'wide', 'fold', 'gun', 'open'} or 'gun' in (n0, n1) and 'open' not in (n0, n1) else Vector((0, 0, 0))
            p0, W0, z0 = p0.lerp(p1, w) + bow, W0.slerp(W1, w), z0 + (z1 - z0) * float(smoothstep(w, 0, .55) if z1 < z0 else smoothstep(w, .45, 1))
        a.put(f'cube{i}', p0, W0, 1.0)
        a._set(f'fin{i}', sc=(max(.05, min(1, z0 * 2.5)), max(z0, .02), max(.05, min(1, z0 * 2.5))))


def halo(a, f, plan):
    """The two halves of the ring: {frame: (state, gap)}; 'back' behind the head, 'gun' round the mouth, 'floor' round the kneeling figure, 'blade' round the hands."""
    t = sorted(plan); j = max(x for x in range(len(t)) if t[x] <= max(f, t[0])); j1 = min(j + 1, len(t) - 1)
    w = float(smoothstep(f, t[j], t[j1])) if j1 > j else 0

    def st(v, q):
        name, gap = v
        if name == 'back':
            W = a.d('chest').to_quaternion()
            return a.at('chest', HC_) + W @ Vector((q * gap, 0, q * gap * .6)), W @ Quaternion((0, 1, 0), q * .03 * math.sin(2 * pi * f / 45)), 1.0
        if name == 'gun':
            return Vector(MUZ + A(0, .12, 0)) + Vector((q * gap, 0, 0)), Quaternion((0, 1, 0), f * .10), .92
        if name == 'floor':
            return Vector((q * gap, .05, .55)), Quaternion((0, 0, 1), f * .05) @ Quaternion((1, 0, 0), math.radians(-90)), 1.55
        if name == 'blade':
            return Vector((BX + q * gap, BY - .16, 1.75)), Quaternion((0, 1, 0), f * .045), 1.35
    for q, n in SIDES:
        (p0, W0, s0_), (p1, W1, s1_) = st(plan[t[j]], q), st(plan[t[j1]], q)
        if W0.dot(W1) < 0:
            W1 = -W1
        a.put('halo' + n, p0.lerp(p1, w), W0.slerp(W1, w), s0_ + (s1_ - s0_) * w)


def live(cubes, ring_, swirl=.5):
    def run(a, f):
        for n in ('.L', '.R'):                                           # the shoulder blocks turn a part of the way with the arms
            a.turn('pad' + n, a.d('chest').to_quaternion().slerp(a.d('upper' + n).to_quaternion(), .28))
        form(a, f, cubes, swirl); halo(a, f, ring_)
    return run


# ---------------------------------------------------------------- moves
BREATH = fists(m.stand(-1, 6, 1.75, -2), (1.33, -1.66, 5.09), (-1.47, -.36, 4.21), Ld=(.25, -.95, .20), Rd=(-.20, -.50, -.80), lp=(.9, .7, -.7), rp=(-.9, .7, -.5), Lk=(.25, .1, -1), Rk=(-1, -.2, .1))
BREATH['chest'] = (-6, *BREATH['chest'][1:])
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 27, 70), live({0: 'wing'}, {0: ('back', 0)}), loop=True, step=3)

GATHER = fists(m.fight(1, .30, 1.0, 26, -6, (0, .20)), (2.05, -.40, 6.75), (-2.05, -.10, 6.55), Ld=(.55, -.2, .8), Rd=(-.55, -.2, .8), lp=(.8, .8, -.6), rp=(-.8, .8, -.6), Lk=(.3, .9, 0), Rk=(-.3, .9, 0))
AIM = fists(m.fight(1, .45, 1.25, 14, 8, (0, .10)), (.85, -2.25, 4.75), (-1.00, -2.05, 4.45), Ld=(-.15, -1, .10), Rd=(.12, -1, .10), lp=(1, .4, -.7), rp=(-1, .4, -.7), Lk=(.9, 0, .35), Rk=(-.9, 0, .35))
LOAD = fists(m.fight(1, .58, 1.30, 18, 12, (0, .35)), (.86, -1.90, 4.62), (-1.00, -1.72, 4.32), Ld=(-.15, -1, .10), Rd=(.12, -1, .10), lp=(1, .4, -.7), rp=(-1, .4, -.7), Lk=(.9, 0, .35), Rk=(-.9, 0, .35))
FIRE = fists(m.fight(1, .66, 1.45, 8, 18, (0, -.10)), (.90, -2.70, 4.60), (-1.02, -2.55, 4.35), Ld=(-.10, -1, .12), Rd=(.10, -1, .12), lp=(1, .4, -.6), rp=(-1, .4, -.6), Lk=(.9, 0, .35), Rk=(-.9, 0, .35))
PUSH = fists(m.fight(1, .72, 1.45, 10, 10, (0, .30)), (.92, -2.25, 4.60), (-1.05, -2.10, 4.35), Ld=(-.10, -1, .12), Rd=(.10, -1, .12), lp=(1, .4, -.6), rp=(-1, .4, -.6), Lk=(.9, 0, .35), Rk=(-.9, 0, .35))
WIDE = fists(m.fight(1, .22, 1.15, 14, -4, (0, .10)), (2.10, -1.00, 5.10), (-2.05, -.80, 4.90), Ld=(.6, -.7, -.2), Rd=(-.6, -.7, -.2), lp=(.8, .8, -.6), rp=(-.8, .8, -.6), Lk=(.3, .2, 1), Rk=(-.3, .2, 1))
K = m.blink({}, 74)
for e in ('eye.L', 'eye.R'):
    for f, v in ((30, 1), (HIT - 2, 1.3), (HIT + 12, 1.2), (HIT + 20, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_floor0', (6, .3, (0, 0, 0), (0, 0, 0)), (14, 1.0, (0, 0, 0), (0, 0, 30)), (HIT - 2, 1.1, (0, 0, 0), (0, 0, 90)), (HIT + 4, 1.7, (0, 0, 0), (0, 0, 120)), (HIT + 9, 0, (0, 0, 0), (0, 0, 135)))
show(K, 'fx_floor1', (9, .3, (0, 0, 0), (0, 0, 0)), (17, 1.0, (0, 0, 0), (0, 0, -40)), (HIT - 2, 1.0, (0, 0, 0), (0, 0, -120)), (HIT + 3, .1, (0, 0, 0), (0, 0, -140)))
show(K, 'fx_core', (29, .08), (34, .40), (38, .34), (HIT - 5, .85), (HIT - 2, .60), (HIT, 1.35), (HIT + 6, 1.05), (HIT + 12, .9), (HIT + 17, 0))
show(K, 'fx_beam', (HIT - 3, (.25, .06, .25)), (HIT, (1.10, 1, 1.10)), (HIT + 3, (.92, 1, .92)), (HIT + 6, (1.08, 1, 1.08)), (HIT + 9, (.94, 1, .94)), (HIT + 12, (1.02, 1, 1.02)), (HIT + 17, (.04, 1, .04)))
for i in range(5):
    show(K, f'fx_fr{i}', (HIT - 1 + i // 2, .3, (0, 0, 0), (0, 0, 0)), (HIT + 3 + i // 2, 1.05, (0, -.25, 0), (0, 50, 0)), (HIT + 11 + i // 2, 1.15, (0, -.75, 0), (0, 140, 0)), (HIT + 15 + i // 2, 0, (0, -1.0, 0), (0, 180, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 6, .85), (HIT + 10, 1.0), (HIT + 17, 0))
for i in range(2):
    show(K, f'fx_sq{i}', (HIT + 2 * i, .2, (0, 0, 0), (0, 0, 0)), (HIT + 7 + 2 * i, 1.15, (0, 0, 0), (0, 60 - 120 * i, 0)), (HIT + 14 + 2 * i, 1.4, (0, 0, 0), (0, 90 - 180 * i, 0)), (HIT + 18 + 2 * i, 0, (0, 0, 0), (0, 100 - 200 * i, 0)))
show(K, 'fx_ring', (HIT, .2), (HIT + 8, 1.2), (HIT + 15, 1.7), (HIT + 19, 0))
for i, (n, d) in enumerate(BIT):
    q = d * (1.5 + .6 * (i % 3)); b0 = HIT + i % 3 * 2
    show(K, n, (b0, .2, (0, 0, 0), (0, 0, 0)), (b0 + 7, 1.2, tuple(q * .8), (70, 40 * i, 60)), (b0 + 16, 1, tuple(q * 1.1 - A(0, 0, .2)), (120, 40 * i, 120)), (b0 + 25, 0, tuple(q * 1.2 - A(0, 0, 1.2)), (200, 40 * i, 200)))
m.play('attack', ATT, {11: GATHER, 16: GATHER, 28: AIM, 33: AIM, HIT - 4: LOAD, HIT: FIRE, HIT + 12: PUSH, 71: WIDE, 74: WIDE}, K,
       live({0: 'wing', 4: 'wing', 11: 'wide', 15: 'wide', 27: 'gun', HIT - 2: 'gun', HIT + 1: 'open', HIT + 13: 'open', HIT + 17: 'gun', 72: 'wide', 75: 'wide', 82: 'wing'},
            {0: ('back', 0), 14: ('back', .12), 27: ('gun', .30), 32: ('gun', .02), HIT - 1: ('gun', .02), HIT + 2: ('gun', .34), HIT + 13: ('gun', .24), 72: ('back', .10), 80: ('back', 0)}), step=1, hit=HIT)

DEF, GA, GB = 70, 17, 50
def hilt(p, y=-2.55, z=3.30):
    return fists(p, (.45, y + .55, z + .20), (-.45, y + .55, z - .38), Ld=(-.62, -.75, .15), Rd=(.62, -.75, .10), lp=(1, .5, -.7), rp=(-1, .5, -.8), Lk=(.75, -.65, .1), Rk=(-.75, -.65, .1))
DRAWN = hilt(m.fight(1, .42, 1.2, 10, 6, (0, .20)))
HELD = hilt(m.fight(1, .56, 1.3, 10, 3, (0, .55)))
K = m.blink({}, 62)
show(K, 'fx_blade', (GA - 6, (1, .03, 1)), (GA, (1, 1.06, 1)), (GA + 3, 1.0), (32, 1.0), (35, (1.12, 1.02, 1.12)), (39, 1.0), (GB, 1.0), (GB + 6, (1, .03, 1)))
for i, n in enumerate(WALL):
    show(K, n, (GA - 2, .3), (GA + 2, 1.08), (GA + 5, 1.0), (32, 1.0, (0, 0, 0)), (34, 1.05, ((1 - 2 * i) * .10, .10, 0)), (39, 1.0, (0, 0, 0)), (GB, 1.0, (0, 0, 0)), (GB + 5, 0, (0, 0, 0)))
show(K, 'fx_wave', (GA - 1, .3), (GA + 5, 1.0), (GA + 9, 0), (32, 0), (33, .3), (38, 1.1), (42, 1.3), (45, 0))
m.play('defend', DEF, {GA - 3: DRAWN, 31: DRAWN, 34: HELD, 40: DRAWN, GB: DRAWN}, K,
       live({0: 'wing', 1: 'wing', GA - 2: 'blade', GB + 1: 'blade', GB + 15: 'wing'}, {0: ('back', 0), 3: ('back', .1), GA: ('blade', .05), 32: ('blade', .05), 34: ('blade', .22), 40: ('blade', .05), GB: ('blade', .05), GB + 13: ('back', 0)}), step=1, guard=(GA, GB))

# the entrance: he kneels, curled up inside the closed ring; the cubes circle him; the ring breaks, the wings burst open, he stands as the last boss
SUM, OPN = 64, 28


def kneel(up=0.0, bow=1.0):
    p = m.stand(1, -4, 1, 0, .4)
    p['hips'] = dict(rot=(10 * bow, 0, -6), loc=(0, .15 * U, -(2.05 - up) * U)); p['spine'] = (16 * bow, 0, 2); p['chest'] = (16 * bow, 0, 3)
    p['neck'] = (14 * bow, 0, 0); p['head'] = (18 * bow, 0, 2)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.55 * U, -1.15 * U, an), (.30, -1, .3), 8)
    m.place(p, 'leg.R', (-.45 * U, 1.75 * U, an + .45 * U), (-.20, -1, -.8), quat((56, 0, -6)))
    return p


CURL = fists(kneel(), (.35, -1.75, 3.05), (-.55, -1.60, 2.70), Ld=(-.75, -.35, -.2), Rd=(.75, -.35, -.2), lp=(1, .1, -.4), rp=(-1, .1, -.4), Lk=(.3, -1, .1), Rk=(-.3, -1, .1))
STIR = fists(kneel(.25, .75), (.55, -1.85, 3.50), (-.65, -1.70, 3.20), Ld=(-.6, -.5, .1), Rd=(.6, -.5, .1), lp=(1, .2, -.4), rp=(-1, .2, -.4), Lk=(.3, -1, .1), Rk=(-.3, -1, .1))
BURST = fists(m.fight(1, .16, 1.25, 8, -14, (0, .10)), (2.45, -.55, 6.35), (-2.45, -.45, 6.20), Ld=(.75, -.35, .45), Rd=(-.75, -.35, .45), lp=(.7, .9, -.6), rp=(-.7, .9, -.6), Lk=(.2, .95, .1), Rk=(-.2, .95, .1))
BURST['head'] = (-12, 0, BURST['head'][2])
K = {}
for e in ('eye.L', 'eye.R'):
    for f, v in ((0, .04), (OPN - 8, .04), (OPN - 3, 1.35), (OPN + 12, 1.2), (SUM, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_floor0', (2, .3, (0, 0, 0), (0, 0, -120)), (12, 1.35, (0, 0, 0), (0, 0, -30)), (OPN - 3, 1.25, (0, 0, 0), (0, 0, 0)), (OPN + 5, 2.3, (0, 0, 0), (0, 0, 30)), (OPN + 12, 0, (0, 0, 0), (0, 0, 45)))
show(K, 'fx_floor1', (5, .3, (0, 0, 0), (0, 0, 120)), (15, 1.3, (0, 0, 0), (0, 0, 30)), (OPN - 3, 1.1, (0, 0, 0), (0, 0, 0)), (OPN + 7, 2.6, (0, 0, 0), (0, 0, -40)), (OPN + 15, 0, (0, 0, 0), (0, 0, -60)))
at_ = tuple(A(0, .70, 2.35) - END)
show(K, 'fx_star', (OPN - 1, .2, at_), (OPN + 3, 1.15, at_), (OPN + 8, .7, at_), (OPN + 15, 0, at_))
for i in range(2):
    show(K, f'fx_sq{i}', (OPN + 2 * i, .2, at_, (0, 0, 0)), (OPN + 8 + 2 * i, 1.15 - .2 * i, at_, (0, 50 - 100 * i, 0)), (OPN + 15 + 2 * i, 1.35 - .25 * i, at_, (0, 75 - 150 * i, 0)), (OPN + 19 + 2 * i, 0, at_, (0, 85 - 170 * i, 0)))
for i, (n, d) in enumerate(BIT):
    o_ = A(0, .1, 1.4) - END; q = d * [1, 1, 1] * (1.5 + .5 * (i % 3))
    show(K, n, (OPN, .2, tuple(o_), (0, 0, 0)), (OPN + 8, 1.1, tuple(o_ + q * .8), (70, 40 * i, 60)), (OPN + 17, .9, tuple(o_ + q * 1.1 - A(0, 0, .2)), (120, 40 * i, 120)), (OPN + 25, 0, tuple(o_ + q * 1.2 - A(0, 0, 1.0)), (200, 40 * i, 200)))
m.play('summon', SUM, {0: CURL, 15: CURL, OPN - 5: STIR, OPN - 2: STIR, OPN + 6: BURST, OPN + 16: BURST, SUM: READY}, K,
       live({0: 'ring', OPN - 3: 'ring', OPN + 7: 'wide', OPN + 17: 'wide', SUM - 3: 'wing'}, {0: ('floor', 0), OPN - 6: ('floor', 0), OPN - 1: ('floor', .22), OPN + 8: ('back', .25), OPN + 17: ('back', .2), SUM - 4: ('back', 0)}, .2), step=1)

CARD = dict(clip='idle', frame=0, yaw=12, pitch=-9, zoom=1.36, shift=(.045, -.035))
if '--count' in sys.argv:
    t_ = sorted(((sum(len(f_) - 2 for f_ in g.f), g.mat, list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])
    print(sum(x[0] for x in t_), t_[:40]); sys.exit()
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 14, 4), ('body', 165, 8), ('head', 18, 3), ('chest', 14, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .38, soft=1)

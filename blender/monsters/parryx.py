"""Parryx, Versus Champion: the last fighter of a game that was never finished. A long cyan jacket stands open over dark armour, its hem breaking off
in soft steps; a closed visor with one bar of light, a headband whose tails are longer than he is, a champion's belt, and two heavy block gauntlets.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape

m = Human('parryx', 'Parryx, Versus Champion', H=1.95, build='m', deck='Arcade', role='small', attribute='LIGHT', type='Warrior', level=4,
          atk=1900, defense=900, accent='#35d0f2', range='melee', reach=2.3,
          lore='He has won every round that was ever begun against him, and he bows before each one. '
               'The third blow is said to be the brightest; those who could describe it were looking the other way.')
m.budget = 120000
_ring = ring
ring = lambda *a, **k: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(*a, **k))
U = m.U
C0, C1, C2, C3 = '#0b5f88', '#1fb0dc', '#3fd6f6', '#c4f7ff'              # cyan, dark to light
INK, NAVY, SLATE = '#121a33', '#1d2c56', '#35508c'
WHITE, SIL = '#f4fbff', '#cfe3ee'
MAG, MAG0, MAG2 = '#ff2f7e', '#a80f4c', '#ff86b2'
YEL = '#ffdf4a'
GC, GY = 'glow:#7fe9ff', 'glow:' + YEL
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


def rolled(P, r, col, mat='metal', closed=False, N=None, sides=8):
    P = np.asarray(P, float)
    return cord(P, N if N is not None else np.tile(FRONT, (len(P), 1)), r, 1, closed, None, col, sides, mat)


m.hands(left=205, right=205)
m.suit(INK, lines=False)

# ---------------------------------------------------------------- helmet: a long smooth dome, dark glass, one bar of light, the headband over it
F = Form(m, _helm_shape(m, keel=.060, muzzle=.055, wide=.98, brow=.02, top=.54, jaw=.26), 128, 72)
lowg = lambda c: 147.6 + .10 * c.ax
upg = lambda c: 153.0 + .34 * c.ax - .012 * c.ax ** 2                     # the brow comes down in the middle: a hard look
dome = lambda c: ramp([(0, C0), (.45, C1), (1, C2)], (c.z - 144) / 19)
F.shell(lambda c: lo(hi(c.z - upg(c), (c.aa - 1.30) * 9), c.z - 140.8 - 1.5 * cos(c.az * 2)), .040, dome, WHITE, mat='bone', trim_r=.010, trim_mat='bone')
F.shell(lambda c: lo(c.z - upg(c) - .1, 157.2 + .10 * c.ax - c.z, (1.22 - c.aa) * 9), .070, (SLATE, NAVY), WHITE, mat='bone', trim_r=.009, trim_mat='bone')
F.shell(lambda c: lo(c.z - lowg(c) + .5, upg(c) + .6 - c.z, (1.36 - c.aa) * 9), .020, lambda c: ramp([(0, '#0b1430'), (.6, '#0a1024'), (1, '#1d4580')], (c.z - 147) / 8), None, mat='gem', relax=5)
F.shell(lambda c: lo(lowg(c) - c.z, (1.24 - c.aa) * 9 - .30 * np.maximum(147 - c.z, 0), c.z - 139.6 + .24 * c.ax), .056, lambda c: ramp([(0, SIL), (1, WHITE)], (c.z - 139) / 9), C1, mat='bone', trim_r=.010, trim_mat='bone')
for k in range(3):                                                       # breathing slots beside it
    for q in (1, -1):
        S = [F.spot(q * (4.2 + .80 * k + .10 * j), 145.0 + .50 * k + j * .55) for j in np.linspace(-1, 1, 6)]
        P, N = np.array([a[0] for a in S]), np.array([a[1] for a in S])
        m.add(cord(P + N * .062 * U, N, np.array([.35, .9, 1, 1, .9, .35]) * .012 * U, .6, False, None, NAVY, 8, 'bone'), 'head')
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(g.paint(INK).use('cloth').surface('smooth', 0, 0), 'head')
def on_form(xs, zs, off):
    """Points and normals on the helmet at x, z in cm."""
    S = [F.spot(x, z) for x, z in zip(xs, zs)]
    return np.array([s[0] + s[1] * off * U for s in S]), np.array([s[1] for s in S])


for q, n in SIDES:                                                       # one bar of light: its lower edge level, the upper one falling to the middle
    c = m.on_face(q * .20, -.15)
    m.bone('eye' + n, c, c + UP * .12 * U, 'head')
    x = np.linspace(0, 8.3, 26)
    w = .011 + .046 * np.clip((x - 1.2) / 5.4, 0, 1) ** 1.25 * (1 - smoothstep(x, 6.3, 8.3)) - .006 * smoothstep(x, 6.8, 8.3)
    for k_, c_, o_, lift in ((1.0, '#e0a81c', 1.0, .034), (.74, YEL, .8, .044), (.36, '#fffbe0', .5, .052)):
        i = slice(None) if k_ > .9 else slice(0, 25) if k_ > .5 else slice(9, 22)
        P, N = on_form(q * x[i], 148.9 + w[i] * 22.16, lift)
        m.add(sweep(P, N, U * np.maximum(w[i] * k_, .004), U * .007, 0, 10).paint(c_).use(GY if k_ > .5 else 'glow:#ffffff'), 'eye' + n)
for n in ('mouth', 'shout'):
    m.bone(n, m.on_face(0, -.3), m.on_face(0, -.3) + UP * .08 * U, 'head')

# headband: a flat band of cloth low on the brow, a slim plate on it, knotted at the back
az = np.linspace(-pi, pi, 96, endpoint=False)
elv = lambda a: .400 + .075 * cos(a) - .03 * cos(2 * a)
shape = _helm_shape(m, keel=.060, muzzle=.055, wide=.98, brow=.02, top=.54, jaw=.26)
rows = []
for dz, o in ((-.090, .040), (-.096, .076), (-.070, .090), (-.025, .094), (.025, .094), (.070, .090), (.096, .076), (.090, .040)):
    q = shape(az, elv(az) + dz * (1 + .25 * cos(az)))
    n_ = q - m.HC; n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    rows.append(q + n_ * o * U)
g = rings(rows)
g.col[:, :3] = ramp([(0, MAG0), (.5, MAG), (1, '#ff4a90')], np.repeat([0, .3, .6, 1, 1, .8, .5, 0], 96))
m.add(g.use('cloth'), 'head')
for i, a_ in enumerate((-.21, 0, .21)):                                  # three lit marks: the three blows
    q = shape(np.array([a_ - .075, a_, a_ + .075]), np.full(3, elv(a_)))
    n_ = q - m.HC; n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    m.add(sweep(spline(q + n_ * .108 * U, 6), n_[1], .036 * U, .020 * U, 0, 14, 0, True, .45).paint(WHITE).use(GC), 'head')

# the crest: one long keel over the crown and two lower ones, drawn back like a wave
for sx, el0, L, W, H_, up1 in ((0, .72, 1.70, .150, .25, .06), (.62, .62, 1.36, .125, .17, -.06), (-.62, .62, 1.36, .125, .17, -.06)):
    phi = np.linspace(.62, 1.75, 22)                                     # over the top: front to back
    dirs = np.stack([np.full(22, sin(sx * .62)), -cos(phi) * cos(sx * .62), sin(phi) * cos(sx * .62)], 1)
    on = shape(np.arctan2(dirs[:, 0], -dirs[:, 1]), np.arcsin(np.clip(dirs[:, 2], -1, 1)))
    n_ = on - m.HC; n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    P = on + n_ * .045 * U
    e = P[-1]; T = unit(P[-1] - P[-3]); more = np.linspace(0, 1, 14)[1:, None]
    tail_ = e + (T * more + unit(A(sx * .15, .85, up1 + .45)) * more ** 2 * .30) * L * .40 * U
    Q = np.vstack([P, tail_]); NN = np.vstack([n_, np.tile(unit(A(sx * .5, -.35, 1)), (13, 1))])
    k = np.linspace(0, 1, len(Q))
    hgt = H_ * U * (sin(pi * np.clip(k * .80 + .02, 0, 1)) ** .9) * np.maximum(1 - k ** 5, .12)
    wdt = W * U * np.maximum(np.minimum(1, k * 5 + .15) * (1 - k ** 4.5) ** .6, .10)
    g = sweep(Q + NN * (hgt * .25)[:, None], NN, wdt, np.maximum(hgt * .62, .012 * U), 0, 20, 0, True, .9)
    g.col[:, :3] = ramp([(0, C1), (.45, C2), (1, C3)], g.t)
    g.tint(WHITE, smoothstep(np.abs(g.u), .30, .12) * g.top * .9)
    m.add(g.use('bone'), 'head')
for q, n in SIDES:                                                       # flush covers over the ears, each drawn out into a short fin
    o, e = m.HC + V(q * .385, .10, -.10), unit(A(q, .02, .10))
    m.add(ball((.215 * U, .175 * U, .105 * U), 32, 18).aim(o, e, UP).grad(NAVY, SLATE).use('bone'), 'head')
    m.add(sweep(np.array([o + e * (.108 - .10 * x * x * 4) * U + V(0, x, .10 * x) for x in np.linspace(-.13, .13, 14)]), e, .020 * U, .008 * U, 0, 10).paint(YEL).use(GY), 'head')

# the knot and two very long tails
KN = shape(np.array([pi]), np.array([elv(pi)]))[0] + V(0, .12, 0)
m.add(ball((.115 * U, .10 * U, .13 * U), 20, 14).move(*KN).paint(MAG).use('cloth'), 'head')
for q in (1, -1):
    m.add(tone(petal(KN, A(q, .45, .10), A(0, 1, .2), .30 * U, .22 * U, 24, bud(12, .15, .5, .6), .06 * U, -.35, 16), [(0, MAG0), (1, MAG)], MAG0).use('cloth'), 'head')
for nm, sx, L, wid, wob, up_ in (('bandA', .34, 6.6, .50, 0.4, .55), ('bandB', -.05, 5.0, .42, 2.3, .10)):
    s_ = np.linspace(0, 1, 40)
    P = KN + V(0, .05, 0) + np.stack([(sx * s_ * L * .55 + .16 * sin(s_ * 5 + wob) * s_) * U, (L * (.60 * s_ - .06 * s_ ** 2)) * U,
                       (up_ * sin(pi * s_ * .75) + .36 * sin(s_ * 6.4 + wob) * s_ ** .8 - L * .30 * s_ ** 1.5) * U], 1)
    tw = .5 + .55 * sin(s_ * 4.2 + wob)
    nr = np.stack([.75 * cos(tw) + 0 * s_, -.35 * cos(tw), .30 + .8 * sin(tw)], 1)
    wd = wid / 2 * U * (.50 + .50 * smoothstep(s_, 0, .25)) * (1 + .18 * s_)
    g = sweep(P, nr, wd, .013 * U, .22 * (1 - s_), 16)
    g.col[:, :3] = ramp([(0, MAG0), (.25, MAG), (.8, MAG), (1, MAG2)], g.t)
    g.tint(MAG0, (~g.top) * .55)
    g.tint(WHITE, smoothstep(np.abs(g.t - .90), .020, .012) + smoothstep(np.abs(g.t - .945), .012, .006))
    ch = m.chain(nm, [P[int(i)] for i in np.linspace(0, 39, 7)], 'head')
    f_c = g.t * 6
    w = {'head': 1 - smoothstep(f_c, 0, .5)}
    for i, b in enumerate(ch):
        w[b] = (smoothstep(f_c, 0, .5) if i == 0 else smoothstep(f_c, i - .5, i + .5)) * (1 - (smoothstep(f_c, i + .5, i + 1.5) if i < 5 else 0))
    g.w = ('map', w, 0)
    m.add(g.use('cloth'))
    m.soft.append(dict(bones=ch, w=.36, gain=1.0, amp=4.5, phase=wob, lag=.8, most=55))

# ---------------------------------------------------------------- trunk: dark plate in two shells, the open jacket, a standing collar
bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
vee = lambda c: np.maximum(10 - c.ax, 0) * (c.y < 2)
m.shell(lambda c: lo(c.z - 97, 117.5 - c.z, c.trunk + 1), .022, lambda c: ramp([(0, NAVY), (1, SLATE)], (c.z - 96) / 22), None, mat='bone', relax=14,
        lift=lambda c: .016 * np.abs(sin((c.z - 97 + .22 * vee(c)) * pi / 6.6)) ** .7)                                       # soft rows over the belly
m.shell(lambda c: lo(c.z - 112.5 + .42 * vee(c), bust(c), c.trunk + 1), .052, lambda c: ramp([(0, SLATE), (1, '#5b7fc0')], (c.z - 108) / 24), WHITE, mat='bone', trim_r=.013, trim_mat='bone', relax=16)
m.gorget((NAVY, SLATE), 2, trim=WHITE, high=140.0, point=2.4)
for k in range(2):                                                       # light in the breastplate, and a line down its middle
    m.draw([(x_, 116.8 - 3.6 * k + 5.4 * (x_ / 9) ** 1.3) for x_ in (.5, 1.6, 3, 4.6, 6.2, 7.6)], off=.066, r=.013 - .003 * k, col=(C2, C3)[k], mirror=True, mat='glow:#3fd6f6')
m.draw([(0, 129), (0, 125), (0, 120.5)], off=.058, r=.009, col=NAVY, mat='bone')
m.draw([(1.4, 125.4), (5, 126.6), (9.0, 125.6)], off=.056, r=.008, col=NAVY, mirror=True, mat='bone')
opening = lambda c: c.ax - 6.2 - .05 * np.maximum(c.z - 104, 0) - .010 * np.maximum(c.z - 124, 0) ** 2 + 60 * (c.y > 0)
jack = lambda k0, k1: (lambda c: ramp([(0, C0), (.45, C1), (1, C2)], (c.z - k0) / (k1 - k0)))
m.shell(lambda c: lo(136.8 - c.z, c.z - 97.5, opening(c), c.trunk + 2.2), .104, jack(96, 136), None, mat='cloth', relax=14)
m.shell(lambda c: lo(132.5 - c.z, c.z - 97.0, opening(c) + .5, 4.4 - opening(c) + .06 * (c.z - 104), c.trunk + 2.2), .126, lambda c: ramp([(0, NAVY), (1, SLATE)], (c.z - 98) / 36), WHITE, mat='cloth', trim_r=.012, trim_mat='bone', relax=8)     # lapels
m.seam(lambda c: c.ax - 12.2 - .06 * (c.z - 110), lambda c: lo(c.y - 3, c.trunk + 1, 131 - c.z, c.z - 100), .100, C0, .012, 'cloth')
m.shell(lambda c: lo((.93 - c.up) * 29, c.arm + 2.0), .066, lambda c: ramp([(0, C2), (1, C0)], c.up), None, mat='cloth', relax=6,
        lift=lambda c: .055 * smoothstep(c.up, .0, .7) + .010 * sin(c.up * 26) * smoothstep(c.up, .45, .7))
for q, n in SIDES:                                                       # turned-up cuffs over the elbow
    a = np.linspace(0, 2 * pi, 40, endpoint=False)
    R = [m.limb('upper' + n, np.full(40, t_), a, np.full(40, o * U)) for t_, o in ((.86, .10), (.85, .145), (.89, .160), (.97, .155), (1.00, .140), (.98, .08))]
    g = rings(R)
    g.col[:, :3] = ramp([(0, NAVY), (1, SLATE)], np.repeat([0, .8, 1, 1, .6, 0], 40))
    m.add(g.use('cloth'), 'upper' + n)
a = np.linspace(-pi * .78, pi * .78, 61) + pi                            # the collar, open in front
nk = m.P['neck']
R = []
for r0, z0 in ((.52, -.40), (.56, -.10), (.63, .20), (.71, .46), (.745, .50), (.73, .44), (.62, .16), (.52, -.10), (.46, -.36)):
    up1 = .50 + .50 * np.maximum(-cos(a), 0) ** .7
    R.append(np.stack([nk[0] + r0 * 1.12 * sin(a) * U, nk[1] + .06 * U - r0 * .92 * cos(a) * U, nk[2] + (z0 * (up1 if z0 > 0 else 1) - (.12 * np.maximum(cos(a), 0) if z0 < 0 else 0)) * U], 1))
G = np.array(R)
k_, n_ = G.shape[:2]
f = [(i * k_ + j, i * k_ + (j + 1) % k_, (i + 1) * k_ + (j + 1) % k_, (i + 1) * k_ + j) for i in range(n_ - 1) for j in range(k_)] + [tuple(range(k_))[::-1], tuple((n_ - 1) * k_ + j for j in range(k_))]
g = Geo(G.transpose(1, 0, 2).reshape(-1, 3), f, mat='cloth', sharp=180)
kk = np.tile(np.arange(k_), n_)
g.col[:, :3] = ramp([(0, C1), (1, C2)], np.clip(kk / 3.5, 0, 1)); g.tint(NAVY, (kk >= 5) * 1.0)
if (g.normals()[kk == 1] * (g.v[kk == 1] - nk)).sum() < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g, 'chest')
rim = np.vstack([G[:5, 0], G[4], G[4::-1, -1]])
m.add(cord(rim, np.tile(UP, (len(rim), 1)), .015 * U, 1, False, None, WHITE, 8, 'bone'), 'chest')

# the sign on his back: the quarter turn, an arrow that sweeps down and forward into a lit button
s0 = m.spot(0, 119.0, True)
bo, bn = s0[0] + s0[1] * .150 * U, unit(s0[1] * [1, 1, .4])
bx, bz = A(-1, 0, 0), unit(UP - bn * bn[2])
at_ = lambda x, z, o=0: bo + (bx * x + bz * z + bn * o) * U
m.add(disc(.62 * U, .055 * U, 64, .8).aim(at_(0, 0, -.03), bn, UP).paint(NAVY).use('bone'), 'chest')
m.add(ring(.60 * U, .030 * U, 64, 10).aim(at_(0, 0, .015), bn).paint(WHITE).use('bone'), 'chest')
t = np.linspace(0, 1, 26)
ag = pi - (pi / 2) * t * 1.02
P = np.array([at_(.34 + .56 * cos(x), .30 - .56 * sin(x), .045) for x in ag])
g = sweep(P, bn, U * (.060 + .050 * t), .020 * U, 0, 14, 0, True, .6)
g.col[:, :3] = ramp([(0, C1), (1, WHITE)], g.t)
m.add(g.use('bone'), 'chest')
m.add(extrude(np.array([(-.02, .19), (.0, .20), (.24, .02), (.24, -.02), (.0, -.20), (-.02, -.19)]) * U, .044 * U, .012 * U, 1, 180).paint(WHITE).use('bone').aim(at_(.33, -.26, .045), bz, bn).warp(lambda v: v), 'chest')
m.add(disc(.135 * U, .085 * U, 36, .6).aim(at_(.16, .22, .02), bn, UP).paint(YEL).use(GY), 'chest')
m.add(ring(.150 * U, .022 * U, 36, 8).aim(at_(.16, .22, .035), bn).paint(WHITE).use('bone'), 'chest')

# ---------------------------------------------------------------- shoulders: one great round shell each
for q, n in SIDES:
    S = m.P['shoulder'] * [q, 1, 1]
    e = unit(A(q * .74, .02, .67))
    R_ = .56 * U
    v = np.linspace(0, 1.30, 14)
    pf = [(R_ * sin(x), R_ * .82 * cos(x)) for x in v] + [((R_ - .05 * U) * sin(x), (R_ - .05 * U) * .82 * cos(x)) for x in v[::-1]]
    g = lathe(pf, 48, 1, 180); g.col[:, :3] = ramp([(0, INK), (.5, NAVY), (1, SLATE)], np.clip(g.v[:, 2] / (R_ * .82), 0, 1))
    o = S + V(q * .15, 0, -.10)
    m.add(g.aim(o, e, FRONT).use('bone'), 'upper' + n)
    t = np.linspace(0, 2 * pi, 48, endpoint=False)
    for v_, r_ in ((1.30, .018), (1.06, .008)):
        P = np.stack([R_ * sin(v_) * cos(t), R_ * sin(v_) * sin(t), np.full(48, R_ * .82 * cos(v_))], 1)
        m.add(cord(P, np.stack([cos(t), sin(t), 0 * t + .5], 1), r_ * U, 1, True, None, WHITE, 8, 'bone').aim(o, e, FRONT), 'upper' + n)
    t = np.linspace(-1, 1, 26)                                           # the bar of life over the shoulder, in three lit lengths
    for i, (t0, t1) in enumerate(((-.92, -.34), (-.28, .28), (.34, .92))):
        an = np.linspace(t0, t1, 12)
        P = np.stack([R_ * 1.01 * sin(.62) * cos(an * 1.2 - pi / 2 * 0), R_ * 1.01 * sin(.62) * sin(an * 1.2), np.full(12, R_ * .82 * 1.01 * cos(.62))], 1) * [q, 1, 1]
        g = sweep(P, np.stack([P[:, 0], P[:, 1], P[:, 2] * 1.5], 1), .034 * U, .012 * U, 0, 10)
        m.add(g.aim(o, e, FRONT).paint((C3, C3, C3)[i]).use(GC), 'upper' + n)

# ---------------------------------------------------------------- forearms: wraps, and gauntlets of soft blocks
m.shell(lambda c: lo((c.fo - .02) * 24, (1.06 - c.fo) * 24, c.arm), .020, SLATE, None, mat='cloth', relax=2)
for q, n in SIDES:
    a = np.linspace(0, 2 * pi, 36, endpoint=False)
    for i in range(6):
        t0 = .13 + .105 * i
        tl = .050 * cos(a - 1.1 * q)                                      # every turn lies a little askew
        R = [m.limb('fore' + n, t0 + dt + tl, a, np.full(36, o * U)) for dt, o in ((-.050, .020), (-.056, .046), (-.02, .064), (.03, .070), (.062, .058), (.064, .020))]
        g = rings(R); g.col[:, :3] = ramp([(0, '#8fb4cc'), (1, WHITE)], np.repeat([0, .3, .9, 1, .8, .2], 36))
        m.add(g.use('cloth'), 'fore' + n)
for q, n in SIDES:
    g_, ax, pn = m.grip[q]
    w0 = m.P['wrist'] * [q, 1, 1]
    fd = unit(w0 - m.P['elbow'] * [q, 1, 1])
    kd = unit(-pn - fd * (-pn @ fd))                                    # out of the back of the hand
    sd = np.cross(fd, kd)
    c0 = w0 + fd * .34 * U
    b = 'hand' + n
    # back plate and four knuckle blocks, then a cuff with a lit button
    m.add(cube((.46 * U, .15 * U, .40 * U), NAVY, b=.42).aim(c0 + kd * .17 * U - fd * .08 * U, fd, kd).grad(NAVY, SLATE, tuple(kd)), b)
    for i in range(3):
        m.add(cube((.156 * U, .29 * U, .27 * U), WHITE, b=.26).grad(SLATE, WHITE, 'y', .145 * U, -.10 * U).aim(c0 + fd * .27 * U + kd * .115 * U + sd * (i - 1) * .162 * U, fd, kd), b)
    m.add(cube((.40 * U, .050 * U, .060 * U), YEL, GY, .4).aim(c0 + kd * .250 * U + fd * .02 * U, fd, kd), b)
    a = np.linspace(0, 2 * pi, 36, endpoint=False)
    sq = lambda r: np.stack([np.sign(cos(a)) * np.abs(cos(a)) ** .72 * r, np.sign(sin(a)) * np.abs(sin(a)) ** .72 * r], 1)
    R = [w0 + np.outer(sq(r)[:, 0], sd) * U + np.outer(sq(r)[:, 1], kd) * U + fd * h * U for r, h in ((.17, -.38), (.235, -.40), (.262, -.35), (.268, -.18), (.250, -.02), (.225, .03), (.16, .02))]
    g = rings(R); g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], np.repeat([0, .3, .6, .9, 1, .8, .2], 36))
    m.add(g.use('bone'), 'fore' + n)
    m.add(cord(R[2], R[2] - R[2].mean(0), .022 * U, 1, True, None, WHITE, 8, 'bone'), 'fore' + n)
    m.add(disc(.095 * U, .05 * U).aim(w0 - fd * .16 * U + kd * .255 * U, kd, fd).paint(MAG).use('glow:' + MAG), 'fore' + n)
    m.add(ring(.110 * U, .020 * U, 32, 8).aim(w0 - fd * .16 * U + kd * .268 * U, kd).paint(WHITE).use('bone'), 'fore' + n)

# ---------------------------------------------------------------- legs: full dark trousers, tall cyan greaves, white knees
m.shell(lambda c: lo((c.th - .02) * 40, (1.12 - c.th) * 40, c.leg + 4), .045, lambda c: ramp([(0, NAVY), (1, SLATE)], .5 + .5 * cos(seen(c) * 5)), None,
        lift=lambda c: .080 * sin(np.clip((c.th - .0) / 1.10, 0, 1) * pi) ** .8 + .012 * cos(seen(c) * 5) * smoothstep(c.th, .1, .5), relax=5)
m.shoes(C1, NAVY, shaft=None, trim=WHITE, toe=C2)
m.shell(lambda c: lo((c.sh - .08) * 37 + 4 * cos(seen(c)), (.96 - c.sh) * 37, c.leg), .060, lambda c: ramp([(0, C2), (.5, C2), (1, C1)], c.sh), WHITE, mat='bone', trim_r=.017, trim_mat='bone', relax=8, lift=lambda c: .030 * smoothstep(c.sh, .5, .1))
for q, n in SIDES:
    lo_, hi_ = (m.limb('shin' + n, np.array([k]), np.array([0.]), np.array([o * U]))[0] for k, o in ((.84, .075), (.22, .090)))
    g = petal(lo_, hi_ - lo_, FRONT, np.linalg.norm(hi_ - lo_), .27 * U, 0, bud(14, .35, .45, .60), .034 * U, -.34, 16, 0, .02 * U)
    m.add(tone(g, [(0, WHITE), (1, WHITE)], SIL).use('bone'), 'shin' + n)
    o, e = (m.limb('thigh' + n, np.array([k]), np.array([.50]), np.array([w_ * U]))[0] for k, w_ in ((.10, .135), (.88, .135)))
    g = petal(o, e - o, FRONT + A(q * .55, 0, 0), np.linalg.norm(e - o), .62 * U, 4, bud(16, .25, .62, .45), .050 * U, -.34, 20, 6, .02 * U)      # one long guard on each thigh
    m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], NAVY, WHITE, .07).use('bone'), 'thigh' + n)
    P = np.array([o + (e - o) * k + unit(FRONT + A(q * .55, 0, 0)) * .070 * U for k in np.linspace(.22, .62, 12)])
    m.add(sweep(P, FRONT + A(q * .55, 0, 0), .022 * U, .012 * U, 0, 10).paint(C3).use(GC), 'thigh' + n)
    o = m.limb('shin' + n, np.array([.05]), np.array([0.]), np.array([.075 * U]))[0]
    m.add(ball((.180 * U, .110 * U, .205 * U), 28, 18).move(*o).grad(SIL, WHITE).use('bone'), 'shin' + n)
    m.add(disc(.085 * U, .035 * U).aim(o + FRONT * .098 * U, FRONT, UP).paint(YEL).use(GY), 'shin' + n)

# ---------------------------------------------------------------- the long jacket: tails that end in soft steps
def steps(a):
    """Length of the hem: three broad steps on each side, longest behind."""
    b = abs(a)
    return .66 + .115 * sum(float(smoothstep(b, x - .022, x + .022)) for x in (1.50, 1.98, 2.48)) - .05 - .52 * float(smoothstep(b, 2.98, 3.02))


NB = 12
m.skirt(99.5, 3.75, .82, gap=2.35, pleats=4, col=(C0, C2), inside=NAVY, trim=None, off=.100, deep=.075, nb=NB, seg=150, hem=steps, thick=.045)
CO = m.parts[-1]
nn = 150; q13 = 13
row = CO.v[q13 * nn:(q13 + 1) * nn]                                      # its lowest line, which carries a thick rolled border
Wm = {b: w[q13 * nn:(q13 + 1) * nn] for b, w in CO.w[1].items()}
side0, side1 = CO.v[:q13 * nn].reshape(q13, nn, 3)[:, 0], CO.v[:q13 * nn].reshape(q13, nn, 3)[:, -1]


def border(P, W, r, col=WHITE):
    ctr = A(0, 0, 0)
    N = P * [1, 1, 0]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    g = cord(P, N, r * U, 1, False, None, col, 8, 'bone')
    g.w = ('map', {b: np.concatenate([np.repeat(w, 8), w[:1], w[-1:]]) for b, w in W.items()}, 0)
    m.add(g)


q_ = np.repeat(np.concatenate([np.linspace(0, 1, 13), [1], np.linspace(1, 0, 13)]), nn)
out_ = np.arange(27 * nn) < 14 * nn
CO.col[out_, :3] = CO.col[out_, :3] * .45 + .55 * ramp([(0, C1), (.35, C2), (1, C0)], q_[out_])      # it darkens towards the hem
border(row, Wm, .017)
for sd_, P in ((0, side0), (nn - 1, side1)):
    border(P, {b: w[:q13 * nn].reshape(q13, nn)[:, sd_] for b, w in CO.w[1].items()}, .017)
HEM = []                                                                 # blocks that come loose under the steps
for a_, dz, s_, col in ((1.35, .20, .22, C2), (1.80, .22, .25, C1), (2.28, .22, .27, C2), (2.36, .58, .17, C3), (2.72, .22, .28, C1)):
    for sg in (1, -1):
        aa = a_ if sg > 0 else 2 * pi - a_
        j = int(np.argmin(np.abs(np.linspace(1.175, 2 * pi - 1.175, nn) - aa)))
        p = row[j] - UP * dz * U
        rz = math.degrees(math.atan2(row[j][0], -row[j][1]))
        g = cube(s_ * U, col, b=.22).rot(z=-rz * -1).move(*p)
        g.w = ('map', {b: np.full(len(g.v), w[j]) for b, w in Wm.items()}, 0)
        m.add(g)

# ---------------------------------------------------------------- the champion's belt
m.belt(100.0, .21, .115, NAVY, None, thick=.050)
f0 = m.torso(np.zeros(1), 100.0, np.array([.185 * U]))[0]
for r_, h_, c_, mt in ((.40, .040, YEL, 'metal'), (.325, .075, INK, 'bone'), (.265, .095, YEL, 'metal')):
    m.add(disc(r_ * U, h_ * U, 56, .6).aim(f0 + A(0, .0, 0), FRONT, UP).paint(c_).use(mt), 'hips')
m.add(ring(.362 * U, .020 * U, 56, 8).aim(f0 + FRONT * .052 * U, FRONT).paint('#fff3b0').use('metal'), 'hips')
for q in (1, -1):                                                        # two arrows that meet: versus
    o = np.array([(.03, 0), (.17, .13), (.17, .05), (.225, .05), (.225, -.05), (.17, -.05), (.17, -.13)]) * [q, 1] * U
    m.add(extrude(o, .040 * U, .010 * U, 1, 180).move(*(f0 + FRONT * .100 * U)).paint(C2 if q > 0 else MAG).use('glow:' + (C2 if q > 0 else MAG)), 'hips')
for q in (1, -1):
    for aa, r_ in ((.86, .20), (1.52, .15)):
        o = m.torso(np.array([aa * q]), 100.0, np.array([.170 * U]))[0]
        r = A(sin(aa * q), -cos(aa), 0)
        m.add(disc(r_ * U, .035 * U, 40, .6).aim(o, r, UP).paint(YEL).use('metal'), 'hips')
        m.add(ring(r_ * .74 * U, .014 * U, 40, 8).aim(o + r * .036 * U, r).paint('#fff3b0').use('metal'), 'hips')

# ---------------------------------------------------------------- posture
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


READY = fists(m.fight(1, .30, .95, 34, 6), (.70, -1.75, 5.45), (-.80, -.62, 4.62), Ld=(-.15, -.6, .8), Rd=(.30, -.9, .25), Lk=(.5, -.7, -.3), Rk=(-.8, -.2, .5))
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
    if g.mat in ('skin', 'bone', 'metal'):
        lighten(g, dict(skin=.30, bone=.62, metal=.50)[g.mat])

# ---------------------------------------------------------------- effects
HIT, ATT = 40, 74
B1, B2 = 20, 29


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def frame4(R, w, c, mat, th=.5):
    """A square frame with round corners in the XY plane."""
    a = np.linspace(0, 2 * pi, 48, endpoint=False)
    e = lambda r: np.stack([np.sign(cos(a)) * np.abs(cos(a)) ** .35 * r, np.sign(sin(a)) * np.abs(sin(a)) ** .35 * r, 0 * a], 1)
    return rings([np.vstack([e(r) + UP * h]) for r, h in ((R - w, -w * th), (R, -w * th), (R, w * th), (R - w, w * th), (R - w, -w * th))]).paint(c).use(mat)


TOP = A(0, -1.55, 2.30)                                                  # where the last fist stops
BLOW = [A(.03, -1.42, 1.42), A(-.02, -1.62, 1.46), A(0, -1.75, 1.60)]
for i in range(2):                                                       # the first two blows: a square of light jumps off the fist
    n = fxb(f'fx_hit{i}', BLOW[i], FRONT)
    m.add(frame4(.34, .055, (C2, WHITE)[i], ('glow:#3fd6f6', GC)[i]).rot(z=45 * i).aim(BLOW[i], unit(A(0, -1, .10)), UP), n)
    m.add(star(.62, 4, .15, '#ffffff', C2).aim(BLOW[i], unit(A(0, -.8, .6)), UP).move(0, .06, .04), n)
fxb('fx_arc', A(0, -1.05, 1.35), A(1, 0, 0))                             # the last one: a moon of light drawn from the floor to the sky
for R, w, a0, a1, cols, al, dx in ((1.18, .52, -152, 14, ('#ffffff', YEL, '#ff9d1a'), .95, 0), (1.36, .16, -140, 4, ('#ffffff', C2, C1), .9, .05), (1.36, .16, -140, 4, ('#ffffff', C2, C1), .9, -.05)):
    g = crescent(R, a0, a1, w, cols, 48, al)
    v = g.v.copy(); g.v = np.stack([0 * v[:, 0] + dx, v[:, 0] * 1.0, v[:, 1]], 1)      # stands upright, open towards him
    m.add(g.rot(z=14).move(0, -1.05, 1.35), 'fx_arc')
fxb('fx_star', BLOW[2]); m.add(star(1.75, 6, .12, '#ffffff', YEL).aim(BLOW[2], (0, -.75, .66), UP), 'fx_star')
for i, (R, w, c, mt) in enumerate(((.62, .075, YEL, GY), (.80, .050, C2, 'glow:#3fd6f6'))):
    n = fxb(f'fx_sq{i}', BLOW[2]); m.add(frame4(R, w, c, mt).rot(z=45 * i).aim(BLOW[2], unit(A(0, -1, .55)), UP), n)
PIP = []
for i in range(3):                                                       # three marks over the rival: one lit by each blow
    p = A((i - 1) * .36, -1.95, 2.62)
    PIP.append(fxb(f'fx_pip{i}', p)); m.add(cube((.25, .09, .25), (C2, C2, YEL)[i], ('glow:#3fd6f6', 'glow:#3fd6f6', GY)[i], .3).rot(x=-24).move(*p), PIP[-1])
BIT = []
for i in range(12):
    d = unit(A(cos(2.4 * i), -.25 + .7 * sin(2.4 * i), .25 + .9 * ((i * 7) % 5) / 5))
    n = fxb(f'fx_bit{i}', BLOW[2]); s_ = (.17, .11, .14)[i % 3]
    m.add(cube(s_, (C2, WHITE, YEL)[i % 3], 'bone' if i % 3 < 2 else GY, .22).move(*BLOW[2]), n); BIT.append((n, d))
for i, (R, w, c, mt) in enumerate(((.80, .07, C2, 'glow:#3fd6f6'), (.60, .04, WHITE, GC))):      # square frames on the floor
    n = fxb(f'fx_floor{i}', A(0, 0, .03)); m.add(frame4(R, w, c, mt, .15).rot(z=45 * i).move(0, 0, .03), n)
GC_ = A(.02, -.98, 1.30)                                                 # the parry: rings of blue squares
gd = unit(A(0, -1, .16))
for i, (R, cnt, s_, c, mt) in enumerate(((.92, 12, .22, C2, 'glow:#2fb8ee'), (.58, 8, .13, C3, GC))):
    n = fxb(f'fx_ward{i}', GC_, gd)
    for j in range(cnt):
        a_ = 2 * pi * j / cnt
        m.add(cube((s_, s_, .055), c, mt, .32).rot(z=math.degrees(a_)).move(R * cos(a_), R * sin(a_), 0).aim(GC_ + gd * .05 * i, gd, UP), n)
fxb('fx_wring', GC_, gd); m.add(disc_ring(1.12, .16, 72, '#ffffff', C1, .95, 0).aim(GC_, gd, UP), 'fx_wring')
fxb('fx_wstar', GC_, gd); m.add(star(1.05, 4, .13, '#ffffff', C2).aim(GC_ + gd * .1, gd, UP), 'fx_wstar')

# ---------------------------------------------------------------- moves
STR = dict(Lk=(0, 0, 1), Rk=(0, 0, 1))
BREATH = fists(m.fight(1, .27, .95, 36, 4), (.71, -1.77, 5.53), (-.81, -.62, 4.70), Ld=(-.15, -.6, .8), Rd=(.30, -.9, .25), Lk=(.5, -.7, -.3), Rk=(-.8, -.2, .5))
m.play('idle', 84, {0: READY, 42: BREATH}, m.blink({}, 26, 66), loop=True, step=3)

COIL = fists(m.fight(1, .42, .90, 52, 2, (0, .55)), (.55, -.75, 5.25), (-.95, .40, 4.80), Ld=(-.2, -.7, .7), Rd=(.2, -1, .2), Lk=(.5, -.7, -.3), Rk=(-.6, 0, 1))
JAB = fists(m.fight(1, .40, 1.15, 62, 10, (0, -1.10)), (.10, -4.3, 5.62), (-.60, -1.35, 5.30), Ld=(0, -1, .02), Rd=(.2, -.6, .8), Lk=(.25, 0, 1), Rk=(-.7, -.7, -.2), lp=(.6, .3, -1))
PULL = fists(m.fight(1, .45, 1.05, 10, 10, (0, -1.60)), (.55, -2.60, 5.30), (-.95, -1.55, 5.20), Ld=(-.1, -.6, .8), Rd=(.1, -1, .1), Lk=(.6, -.7, -.2), Rk=(-.5, 0, 1))
CROSS = fists(m.fight(1, .52, 1.25, -30, 14, (0, -2.00)), (.62, -2.75, 5.35), (.05, -5.1, 5.55), Ld=(-.2, -.5, .85), Rd=(.02, -1, .02), Lk=(.6, -.7, -.2), Rk=(-.25, 0, 1), rp=(-.6, .3, -1))
DIP = fists(m.fight(1, .92, 1.05, 58, 26, (0, -3.10)), (.55, -4.25, 4.70), (-.75, -2.55, 3.05), Ld=(-.2, -.5, .85), Rd=(.2, -.8, -.3), Lk=(.6, -.7, -.2), Rk=(-.6, .2, -1), rp=(-.8, .6, .2))


def rise(h, knee, turn=-38):
    """In the air: the right fist over the head, the right knee drawn up, the left leg trailing."""
    p = m.fight(1, .05, .8, turn, -10, (0, -3.9))
    p['hips'] = dict(rot=(-9, 0, -turn * .9), loc=(0, -3.9 * U, h * U)); p['chest'] = (-10, -6, 12); p['spine'] = (-6, -4, 6)
    p['neck'] = (6, 0, -14); p['head'] = (8, 0, -16)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.16 * U, (-3.15) * U, an + (h - .15) * U), (.2, -1, 0), quat((38, 0, 6)))
    m.place(p, 'leg.R', (-.32 * U, (-4.35 - .25 * knee) * U, an + (h + 1.55 * knee) * U), (-.25, -1, .4), quat((30, 0, -8)))
    return fists(p, (.95, -3.65, 4.35 + h), (-.10, -5.0, 8.7 + h), Ld=(.1, -.9, -.1), Rd=(.05, -.25, 1), Lk=(.9, .1, .3), Rk=(-.2, -1, .1), lp=(.8, .7, -.4), rp=(-.7, -.4, -.4))


FLY, HANG = rise(1.55, 1.0), rise(1.75, .85, -44)
LAND = fists(m.fight(1, .72, 1.0, 26, 16, (0, -2.9)), (.80, -4.4, 4.70), (-.95, -3.05, 4.10), Ld=(-.1, -.7, .7), Rd=(.3, -.9, .1), Lk=(.5, -.7, -.3), Rk=(-.8, -.2, .5))
BACK = fists(m.fight(1, .32, .92, 32, 6, (0, -1.2)), (.70, -2.9, 5.35), (-.80, -1.8, 4.60), Ld=(-.15, -.6, .8), Rd=(.30, -.9, .25), Lk=(.5, -.7, -.3), Rk=(-.8, -.2, .5))
K = m.blink({}, 64)
for i, f in enumerate((B1, B2)):
    show(K, f'fx_hit{i}', (f - 1, .3, (0, 0, 0), (0, 0, 0)), (f + 2, 1.0, (0, -.12, 0), (0, 30, 0)), (f + 6, 1.35, (0, -.45, 0), (0, 75, 0)), (f + 9, 0, (0, -.6, 0), (0, 95, 0)))
show(K, 'fx_arc', (HIT - 5, (1, .55, .55), (0, .10, -.30), (55, 0, 0)), (HIT - 2, (1, .95, .95), (0, 0, -.05), (18, 0, 0)), (HIT + 1, (1, 1.05, 1.05), (0, 0, .08), (0, 0, 0)), (HIT + 6, (1, 1.12, 1.12), (0, -.05, .22), (-14, 0, 0)), (HIT + 10, (.1, 1.1, 1.1), (0, -.05, .30), (-22, 0, 0)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.35), (HIT + 5, .9), (HIT + 11, 0))
for i in range(2):
    show(K, f'fx_sq{i}', (HIT + 2 * i, .2, (0, 0, 0), (0, 0, 0)), (HIT + 6 + 2 * i, 1.0 + .15 * i, (0, 0, 0), (0, 60 - 100 * i, 0)), (HIT + 12 + 2 * i, 1.12 + .2 * i, (0, 0, 0), (0, 85 - 150 * i, 0)), (HIT + 15 + 2 * i, 0, (0, 0, 0), (0, 95 - 170 * i, 0)))
for i, (n, f) in enumerate(zip(PIP, (B1, B2, HIT))):
    show(K, n, (f, .2), (f + 3, 1.25), (f + 6, 1.0), (HIT, 1.0) if i < 2 else (HIT + 7, 1.0), (HIT + 9, 1.0), (HIT + 11, 1.35), (HIT + 15, 1.0), (HIT + 19, 0))
for i, (n, d) in enumerate(BIT):
    q = d * (1.0 + .4 * (i % 3))
    show(K, n, (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.2, tuple(q * .8), (70, 40 * i, 60)), (HIT + 14, 1, tuple(q * 1.1 - A(0, 0, .2)), (120, 40 * i, 120)), (HIT + 22, 0, tuple(q * 1.2 - A(0, 0, 1.0)), (200, 40 * i, 200)))
jump = tuple(A(0, -3.3 * U, 0))
show(K, 'fx_floor0', (HIT - 6, .3, jump, (0, 0, 0)), (HIT + 1, 1.5, jump, (0, 0, 40)), (HIT + 5, 1.8, jump, (0, 0, 60)), (HIT + 8, 0, jump, (0, 0, 70)))
m.play('attack', ATT, {9: COIL, 12: COIL, B1: JAB, B1 + 2: JAB, B2 - 4: PULL, B2: CROSS, B2 + 2: CROSS, HIT - 5: DIP, HIT: FLY, HIT + 8: HANG, HIT + 16: LAND, 65: BACK}, K, step=1, hit=HIT)

DEF, GA, GB = 64, 14, 46
TURN = fists(m.fight(1, .55, 1.0, 58, 4, (0, .25)), (-.25, -1.55, 5.00), (-.85, .10, 4.55), Ld=(-.5, -.4, .8), Rd=(.30, -.9, .25), Lk=(-.3, -1, 0), Rk=(-.8, -.2, .5))
PARRY = fists(m.fight(1, .55, 1.10, 40, 4, (0, .10)), (.62, -2.25, 5.95), (-.85, -.05, 4.60), Ld=(.12, -.25, 1), Rd=(.30, -.9, .25), Lk=(.45, -1, .1), Rk=(-.8, -.2, .5), lp=(1, .1, -1))
SHAKE = fists(m.fight(1, .66, 1.12, 44, -1, (0, .38)), (.66, -1.98, 5.86), (-.85, .20, 4.45), Ld=(.12, -.15, 1), Rd=(.30, -.9, .25), Lk=(.45, -1, .1), Rk=(-.8, -.2, .5), lp=(1, .1, -1))
K = m.blink({}, 56)
show(K, 'fx_ward0', (GA - 4, .1, (0, 0, 0), (0, 0, 0)), (GA + 1, 1.12, (0, 0, 0), (0, 70, 0)), (GA + 4, 1.0, (0, 0, 0), (0, 85, 0)), (30, 1.0, (0, 0, 0), (0, 130, 0)), (33, 1.18, (0, 0, 0), (0, 150, 0)), (37, 1.0, (0, 0, 0), (0, 165, 0)), (GB, 1.0, (0, 0, 0), (0, 200, 0)), (GB + 6, 0, (0, 0, 0), (0, 260, 0)))
show(K, 'fx_ward1', (GA - 2, .1, (0, 0, 0), (0, 0, 0)), (GA + 3, 1.10, (0, 0, 0), (0, -70, 0)), (30, 1.0, (0, 0, 0), (0, -140, 0)), (33, .84, (0, 0, 0), (0, -150, 0)), (37, 1.0, (0, 0, 0), (0, -165, 0)), (GB, 1.0, (0, 0, 0), (0, -210, 0)), (GB + 5, 0, (0, 0, 0), (0, -260, 0)))
show(K, 'fx_wring', (GA - 3, .2), (GA + 1, 1.08), (GA + 4, 1.0), (30, 1.0), (33, 1.25), (37, 1.0), (GB, 1.0), (GB + 5, 0))
show(K, 'fx_wstar', (GA - 1, .2), (GA + 2, 1.0), (GA + 8, 0), (29, 0), (30, .3), (33, 1.35), (40, 0))
m.play('defend', DEF, {8: TURN, GA: PARRY, 29: PARRY, 33: SHAKE, 39: PARRY, GB: PARRY}, K, step=1, guard=(GA, GB))

# the entrance: he stands with his back to the rival while the blocks gather; a look over the shoulder, one turn in the air, and he lands on guard
SUM = 56
AWAY = fists(m.stand(1, 0, 1.15, 26), (.80, .30, 3.55), (-.86, .20, 3.55), Ld=(.12, -.1, -1), Rd=(-.12, -.1, -1), Lk=(1, 0, 0), Rk=(-1, 0, 0))
LOOK = fists(m.stand(1, 6, 1.15, 62), (.86, .25, 3.75), (-.90, .10, 3.75), Ld=(.12, -.2, -1), Rd=(-.12, -.2, -1), Lk=(1, 0, 0), Rk=(-1, 0, 0))
CROUCH = fists(m.fight(1, .62, .70, 20, 18), (.80, -.5, 3.7), (-.85, .1, 3.7), Ld=(.2, -.5, -.7), Rd=(-.2, -.5, -.7), Lk=(1, 0, 0), Rk=(-1, 0, 0))
AIR = m.fight(1, .05, .6, 20, 6); AIR['hips'] = dict(rot=(6, 0, -14), loc=(0, 0, 1.05 * U))
an_ = m.P['ankle'][2]
m.place(AIR, 'leg.L', (.22 * U, -.75 * U, an_ + 1.75 * U), (.35, -1, .1), quat((34, 0, 8)))
m.place(AIR, 'leg.R', (-.30 * U, .55 * U, an_ + 1.35 * U), (-.4, -1, 0), quat((40, 0, -14)))
AIR = fists(AIR, (.55, -1.0, 6.35), (-.55, -.85, 6.2), Ld=(-.5, -.4, .8), Rd=(.5, -.4, .8), Lk=(.5, -.7, 0), Rk=(-.5, -.7, 0))
DOWN = fists(m.fight(1, .95, 1.15, 34, 20), (.85, -1.95, 4.35), (-1.05, .15, 3.75), Ld=(-.1, -.8, .6), Rd=(.3, -.9, .1), Lk=(.5, -.7, -.3), Rk=(-.8, -.2, .5))


def about(a, f):
    """Turns the whole figure about its own axis: from his back to his face."""
    w = float(pchip([0, 19, 23, 32, SUM], [180, 180, 176, 0, 0], float(f)))
    if w > 1e-3:
        R = Matrix.Rotation(math.radians(w), 4, 'Z')
        M_ = R @ a.d('hips')
        a.put('hips', R @ a.at('hips', m.bones['hips'][0]), M_.to_quaternion())


K = {}
for e in ('eye.L', 'eye.R'):
    for f, k in ((0, .06), (8, .06), (13, 1.25), (20, 1), (SUM, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, k))
show(K, 'fx_floor0', (2, .15, (0, 0, 0), (0, 0, -90)), (10, 1.0, (0, 0, 0), (0, 0, 0)), (20, .9, (0, 0, 0), (0, 0, 0)), (24, .3, (0, 0, 0), (0, 0, 45)), (26, 0), (33, 0), (34, .5, (0, 0, 0), (0, 0, 0)), (40, 2.0, (0, 0, 0), (0, 0, 40)), (45, 2.4, (0, 0, 0), (0, 0, 55)), (48, 0, (0, 0, 0), (0, 0, 60)))
show(K, 'fx_floor1', (5, .15, (0, 0, 0), (0, 0, 90)), (13, 1.0, (0, 0, 0), (0, 0, 0)), (20, .9), (24, 0), (34, 0), (36, .6, (0, 0, 0), (0, 0, 0)), (43, 2.0, (0, 0, 0), (0, 0, -50)), (48, 0, (0, 0, 0), (0, 0, -70)))
for i, (n, d) in enumerate(BIT):                                         # blocks climb round him and close in
    a_ = lambda f: 2 * pi * i / 12 * 5 + f * .16
    pos = lambda f, r, z: tuple(A(r * sin(a_(f)), -r * cos(a_(f)), z) - BLOW[2])
    show(K, n, (1 + i, .2, pos(0, .95, .1), (0, 0, 0)), (8 + i, 1, pos(8, .82, .6 + .05 * i), (0, 0, 90)), (15 + i // 2, 1, pos(15, .66, 1.1 + .08 * i), (0, 0, 180)), (22 + i // 2, 0, pos(21, .15, 1.2 + .05 * i), (0, 0, 250)))
m.play('summon', SUM, {0: AWAY, 9: AWAY, 15: LOOK, 19: LOOK, 23: CROUCH, 28: AIR, 34: DOWN, 38: DOWN, SUM: READY}, K, about, step=1)

CARD = dict(clip='attack', frame=B2 + 1, yaw=24, pitch=-6, zoom=1.2)
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .5, soft=1)

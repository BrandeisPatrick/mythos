"""Strikara, Ace of the Court: a volleyball captain sealed in orange plate, white trim and a dark suit. A sleek helmet with a smoked visor, two lights
behind it and swept wing fins; a long raven tail of hair, a swallow-tailed coat, a scarf in the wind. The ball rests on her left palm and leaves as a comet.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('strikara', 'Strikara, Ace of the Court', H=1.9, build='f', deck='Sports', attribute='WIND', type='Warrior', level=4, atk=1800, defense=1200,
          accent='#8fe9ff', range='ranged', lore='She has called every point before the serve. When the wind drops and the hall falls silent, '
          'the ball is already on its way back down.')
U, P = m.U, m.P
O0, O1, O2, O3 = '#a53c08', '#e8620f', '#ff8a26', '#ffc27a'              # the team orange, dark to light
W0, W1 = '#c9ccdc', '#fffaf2'                                           # white enamel
INK, INK1, INK2 = '#14131f', '#2a2940', '#55557c'                      # the one dark trim
SIL = '#eef0f6'                                                         # rolled edges
AIR, AIR2 = '#8fe9ff', '#e6fbff'
HAIR = ('#0e0d1a', '#2b2a4a', '#8a8fc6')

m.hands(left=24, right=34, spread=.6)
m.suit(INK, INK1)


def fin(o, d, nr, L, W, cols, bone, bend=-10, rim=SIL, thick=.030, pointed=.55, cup=-.18):
    """A smooth blade with a rounded tip and a pale rolled rim: helmet fins, tassets, knee wings."""
    g = petal(o, d, nr, L * U, W * U, bend, bud(12, pointed, .55, .45), thick * U, cup, 14, 22, .010)
    m.add(tone(g, [(0, cols[0]), (.55, cols[1]), (1, cols[2])], cols[0], rim, .10).use('bone'), bone)


# ---- the helmet: orange shell, white brow, smoked visor, a round turbine at each ear with three fins swept back like a wing
F = m.helm((O0, O1, O2), eye=AIR, trim=SIL, gem=AIR, slant=.36, slit=1.25, brow_=(W0, W1), holes=False, keel=.035, muzzle=.045, brow=.026, jaw=.24,
           visor=lambda c: ramp([(0, INK), (.45, INK1), (1, INK1)], (c.z - 139) / 12))
F.shell(lambda c: lo(145.2 - c.z + .34 * c.ax, c.z - 139.6 + .25 * c.ax, (1.02 - c.aa) * 9), .085, lambda c: ramp([(0, O0), (.5, O1), (1, O2)], (c.z - 139) / 8), SIL, mat='bone', trim_r=.010)      # chin guard
F.shell(lambda c: lo(c.z - 153.6 - .30 * c.ax, c.ax - 2.9 - .10 * (c.z - 155), 4.9 + .10 * (c.z - 155) - c.ax, (2.75 - c.aa) * 9), .050, (W0, W1), INK, mat='bone', trim_r=.007)        # two racing stripes over the crown
for q_ in (1, -1):
    e = m.HC + A(q_ * .445, .03, -.02) * U
    n_ = unit(A(q_, -.10, .06))
    m.add(lathe([(0, -.05 * U), (.185 * U, -.05 * U), (.200 * U, .015 * U), (.180 * U, .050 * U), (.150 * U, .040 * U), (.135 * U, .018 * U), (0, .018 * U)], 40, 2, 180).aim(e, n_, UP).paint(W1).use('bone'), 'head')
    for k in range(6):                                                  # six blades of the turbine
        b0 = 2 * pi * k / 6
        s1 = unit(np.cross(n_, UP)); s2 = np.cross(n_, s1)
        d = s1 * cos(b0) + s2 * sin(b0)
        g = petal(e + n_ * .028 * U + d * .035 * U, d, unit(n_ + np.cross(n_, d) * .5), .105 * U, .085 * U, 0, bud(8, .2, .5, .5), .012 * U, .1, 10)
        m.add(g.paint(O2).use('bone'), 'head')
    m.jewel((e + n_ * .040 * U, n_, None), .050, AIR, SIL, bone='head')
    for k, (up1, L, wd) in enumerate(((.62, 1.18, .25), (.34, 1.00, .235), (.06, .78, .215))):
        o = m.HC + A(q_ * .43, .13, .10 - .115 * k) * U
        fin(o, unit(A(q_ * .30, 1, up1)), unit(A(q_, .08, .20)), L, wd, (O0, O1, W1) if k % 2 == 0 else (W0, W1, O2), 'head', -14)
# the tail of hair, high on the crown, through a white ring
kn = m.HC + A(0, .27, .50) * U
kd = unit(A(0, .75, .85))
m.add(lathe([(.10 * U, -.05 * U), (.165 * U, -.06 * U), (.185 * U, .02 * U), (.165 * U, .11 * U), (.10 * U, .12 * U)], 30, 2, 180).aim(kn, kd, UP).paint(W1).use('bone'), 'head')
m.add(ring(.180 * U, .020 * U, 36, 10).aim(kn + kd * .025 * U, kd, UP).paint(O1).use('bone'), 'head')
m._tail('tail', [kn - kd * .02 * U, kn + A(0, .30, .30) * U, kn + A(.05, .82, .18) * U, kn + A(.16, 1.18, -.50) * U, kn + A(.10, 1.32, -1.35) * U, kn + A(.30, 1.55, -2.15) * U, kn + A(.22, 1.95, -2.85) * U], .27 * U, HAIR, 4, 8)

# ---- neck and trunk
m.gorget((O0, O2), 2, SIL, high=140.4, point=2.2)
bust = lambda c: 130.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
wv = lambda c: .16 * np.maximum(c.ax, 0)                                 # chevrons that rise to the sides
m.shell(lambda c: lo(c.z - 95.5, bust(c), c.trunk + 1), .020, lambda c: ramp([(0, INK), (1, INK1)], (c.z - 95) / 32), None, mat='bone')
m.shell(lambda c: lo(bust(c) - 1.6, c.z - 111.5 - .26 * np.maximum(c.ax - 1.5, 0), c.trunk + .5), .048, lambda c: ramp([(0, O0), (.5, O1), (1, O2)], (c.z - 109) / 23), None, mat='bone', relax=3)
m.shell(lambda c: lo(c.z - 117.6 - .50 * c.ax, 121.6 + .42 * c.ax - c.z, 12.6 - c.ax, -c.y + 1), .098, (W0, W1), INK, mat='bone', trim_r=.008, relax=10, hides=False)        # the white chevron
m.belt(98.0, .24, .030, W1, SIL, thick=.026, mat='bone')                # two smooth waist lames, each a closed band
m.belt(104.6, .22, .046, O1, SIL, thick=.026, mat='bone')
a = np.linspace(0, 2 * pi, 72, endpoint=False)
z_ = np.full(72, 111.5)
for _ in range(3):                                                      # a rolled edge that closes the lower line of the breastplate
    x_ = np.abs(m.torso(a, z_, 0)[:, 0]) * 22.16 / U
    z_ = 111.7 + .26 * np.maximum(x_ - 1.5, 0)
Q = m.torso(a, z_, .046 * U)
Q = (np.roll(Q, 1, 0) + Q * 2 + np.roll(Q, -1, 0)) / 4
g = cord(Q, np.stack([sin(a), -cos(a), 0 * a], 1), .020 * U, 1, True, None, SIL)
m.fit(g)


def cuffs(limb, t, off, col, r=.016):
    """A rolled edge round a limb, on both sides: it finishes a plate."""
    for q_ in ('.L', '.R'):
        a = np.linspace(0, 2 * pi, 36, endpoint=False)
        Q = m.limb(limb + q_, np.full(36, t), a, off * U)
        c_ = m.limb(limb + q_, np.full(36, t), a, 0)
        d_ = np.linalg.norm(Q - np.median(c_, 0), axis=1)              # a ray may meet the other leg: keep the ring on its own
        k_ = np.minimum(1, 1.18 * np.median(d_) / d_)[:, None]
        Q = np.median(c_, 0) + (Q - np.median(c_, 0)) * k_
        Q = (np.roll(Q, 1, 0) + Q * 2 + np.roll(Q, -1, 0)) / 4
        N = Q - Q.mean(0)
        m.add(cord(Q, N / np.linalg.norm(N, axis=1, keepdims=True), r * U, 1, True, None, col), limb + q_)


p, nn, w = m.spot(0, 119.8)
m.jewel((p + nn * .122 * U, unit(nn + A(0, 0, .15)), None), .078, AIR, GOLD, rays=8, tall=1.25, bone='chest')
m.draw([(3.2, 124.4), (6.4, 126.6), (10.6, 128.0)], mirror=True, off=.054, r=.008, col=GOLD)
# on her back: a captain's one over a bar, in white
m.shell(lambda c: lo(hi(lo(1.35 - np.abs(c.x), c.z - 115.4, 127.0 - c.z), lo(.9 - np.abs((c.x - 1.6) * .62 + (c.z - 125.0) * .78 * 0 + 0) * .9, c.z - 123.5, 127.0 - c.z) - .2), c.y - 1), .085, W1, INK, mat='bone', trim_r=.007, relax=2, hides=False)
m.shell(lambda c: lo(4.6 - np.abs(c.x), c.z - 111.4, 114.2 - c.z, c.y - 1), .085, W1, INK, mat='bone', trim_r=.007, relax=2, hides=False)

# ---- shoulders: a great guard on her left, a lighter one on the hitting arm
m.pauldron(1, .62, (W0, W1), 2, O1, AIR, flat=.78)
m.pauldron(-1, .46, (O0, O2), 2, SIL, AIR, flat=.78)
for q_, L, k_ in ((1, .92, 3), (-1, .66, 2)):
    c0 = P['shoulder'] * [q_, 1, 1] + A(q_ * .16, .10, .28) * U
    for k in range(k_):
        fin(c0 + A(q_ * .05 * k, .05 * k, -.13 * k) * U, unit(A(q_ * .62, 1, .52 - .30 * k)), unit(A(q_ * .35, -.25, 1)), L * (1 - .14 * k), .25, (O0, O1, W1) if k % 2 == 0 else (W0, W1, O2), 'upper.L' if q_ > 0 else 'upper.R', -18)
# ---- arms: plate over the dark sleeve; long smooth forearm guards, made to meet the ball
m.shell(lambda c: lo((c.up - .36) * 29, (.88 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, W1), (1, W0)], c.up), None, mat='bone')
cuffs('upper', .87, .028, INK1)
m.shell(lambda c: lo((c.fo - .14) * 24, (.99 - c.fo) * 24, c.arm), .034, lambda c: ramp([(0, W1), (1, W0)], c.fo), INK, mat='bone', lift=lambda c: .050 * smoothstep(c.fo, .62, .14))
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    t_ = np.linspace(.90, .02, 12)
    for a0, wd, cols in ((.15, .17, (O0, O1, O2)),):
        Q = m.limb('fore' + n_, t_, np.full(12, a0), .090 * U + .055 * U * (1 - t_))
        C = m.limb('fore' + n_, t_, np.full(12, a0), 0)
        g = sweep(Q, Q - C, wd * U * np.maximum(sin(pi * np.linspace(.06, .97, 12)) ** .55, .15), .020 * U, -.35, 18, .0)
        m.add(tone(g, [(0, cols[2]), (1, cols[0])], cols[0], SIL, .12).use('bone'), 'fore' + n_)
m.shell(lambda c: lo((c.fo - .955) * 24, (1.10 - c.fo) * 24, hi(c.arm, c.hand)), .022, (O0, O1), SIL, mat='skin', trim_r=.008)

# ---- legs: cuisse, great knee guard, greave, court boots
m.shell(lambda c: lo((c.th - .16) * 40 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 5, (.80 - c.th) * 40, c.leg + 3), .030, lambda c: ramp([(0, O2), (1, O0)], c.th), None, mat='bone')
cuffs('thigh', .785, .028, SIL)
ang = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)
m.shell(lambda c: lo(3.4 - np.abs(ang(c) - 1.25) * (5 + 6 * np.maximum(c.th - .3, 0)), (c.th - .24) * 40, (.74 - c.th) * 40, c.leg + 3), .056, (W0, W1), INK, mat='bone', trim_r=.007, hides=False)        # a white blade down the thigh
m.shoes(INK1, W1, shaft=.62, trim=O1)
m.shell(lambda c: lo((c.sh - .10) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.86 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, O2), (1, O0)], c.sh), None, mat='bone')
cuffs('shin', .845, .044, SIL)
m.shell(lambda c: lo(4.0 - np.abs(np.arctan2(c.x * c.q - 12.3, 3.6 - c.y)) * (4.4 + 9 * np.maximum(c.sh - .3, 0)), (c.sh - .16) * 37, (.80 - c.sh) * 37, c.leg), .078, (W0, W1), INK, mat='bone', trim_r=.007, hides=False)        # the white keel of the greave
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    kc = m.limb('shin' + n_, np.array([.01]), np.array([0.]), 0)[0]
    kz = unit(FRONT + UP * .06)
    for r_, h_, y0, col, tr in ((.235, .15, .02, (INK, INK1), None), (.205, .15, .055, (O0, O2), SIL), (.125, .085, .135, (W0, W1), INK)):
        v = np.linspace(0, 1.30, 8)
        g = lathe([(r_ * U * sin(x), h_ * U * cos(x)) for x in v] + [(r_ * .93 * U * sin(x), h_ * .85 * U * cos(x)) for x in v[::-1][:3]], 32, 1, 180).scale(1, 1.18, 1)
        g.col[:, :3] = ramp([(0, col[0]), (1, col[1])], smoothstep(g.v[:, 2], h_ * U * .25, h_ * U))
        m.add(g.aim(kc + kz * y0 * U, kz, UP).use('bone'), 'shin' + n_)
        if tr:
            t = np.linspace(0, 2 * pi, 40, endpoint=False)
            m.add(cord(np.stack([r_ * U * sin(1.30) * cos(t), 1.18 * r_ * U * sin(1.30) * sin(t), np.full(40, h_ * U * cos(1.30))], 1), np.stack([cos(t), sin(t), 0 * t], 1), .010 * U, 1, True, None, tr).aim(kc + kz * y0 * U, kz, UP), 'shin' + n_)
    for s_ in (1, -1):                                                 # a small wing on each side of the knee
        fin(kc + A(s_ * .15, -.06, .02) * U, unit(A(s_ * .45, .75, .55)), unit(A(s_, -.35, .1)), .40, .17, (O0, O1, W1), 'shin' + n_, -12)

# ---- a swallow-tailed coat, open in front, with a white lining; tassets, belt and a short tabard with her sign
tails = lambda a: (.60 + .52 * float(smoothstep(abs(a), .9, 2.35))) * (1 - .58 * math.exp(-((abs(a) - pi) / .20) ** 2)) * (1 - .06 * abs(sin(abs(a) * 5)))
m.skirt(101.0, 3.30, 1.25, gap=1.9, pleats=5, col=(O0, O1), inside=W1, trim=SIL, pattern=lambda a, q: smoothstep(abs(abs(abs(a) - pi) - .62), .10, .075) + .0 * q, off=.075, deep=.050, nb=12, seg=90, hem=tails)


m.panel(0, 99.5, 1.85, .66, (INK, INK1), trim=SIL, inside=O1, off=.13, tip=.75)
pb = f'pn{len(m._sk) - 1}x0'
pc = m.torso(np.zeros(1), 99.5, np.array([.13 * U]))[0] + A(0, -.18 * (1 - .48 ** 1.7) - .025, -.52 * 1.85) * U                  # her sign on it: a ball with three lines of wind
m.jewel((pc, unit(FRONT + UP * .1), None), .085, O2, GOLD, bone=pb)
for k in range(3):
    z_ = -.17 - .085 * k
    h_ = .17 - .035 * k
    m.add(rod(np.array([pc + A(-h_, .01, z_ + .02) * U, pc + A(0, -.015, z_ - .015) * U, pc + A(h_, .01, z_ + .02) * U]), np.array([.010, .017, .010]) * U, 8, 6).paint(GOLD).use('metal'), pb)
for i, (aa, L) in enumerate(((-.95, .66), (.95, .66), (-1.60, .84), (1.60, .84), (-2.25, .74), (2.25, .74))):
    o = m.torso(np.array([aa]), 101.0, np.array([.13 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    fin(o, -UP + r_ * .40, r_, L, .46, (O0, O1, O2) if i in (0, 1, 4, 5) else (W0, W1, W1), b, 6, SIL if i in (0, 1, 4, 5) else INK, .028, .35)
    m.add(ball(.040 * U, 14, 8).move(*(o - UP * .10 * U + r_ * .050 * U)).paint(GOLD).use('metal'), b)
bk = m.belt(101.0, .10, .080, INK, SIL, thick=.032)
f_ = m.torso(np.zeros(1), 101.0, np.array([.150 * U]))[0]
m.add(lathe([(0, -.03 * U), (.165 * U, -.03 * U), (.180 * U, .01 * U), (.165 * U, .045 * U), (.135 * U, .040 * U), (.125 * U, .020 * U), (0, .020 * U)], 40, 2, 180).aim(f_, FRONT, UP).paint(GOLD).use('metal'), 'hips')
m.jewel((f_ - A(0, .02, 0) * U, FRONT, None), .085, AIR, GOLD, bone='hips')


# ---------------------------------------------------------------- the ball: eighteen cushioned panels, three to a side
def volley(R):
    out = {}
    for f in range(6):
        ax = np.eye(3)[f % 3] * (1 if f < 3 else -1)
        e1 = np.eye(3)[(f + 1) % 3]; e2 = np.cross(ax, e1)
        for s in range(3):
            nu, nv = 11, 7
            u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
            x = u * .985; y = (-1 + (2 * s + 1) / 3 + v * (1 / 3 - .015))
            d = ax + e1 * np.tan(x * pi / 4)[..., None] + e2 * np.tan(y * pi / 4)[..., None]
            d /= np.linalg.norm(d, axis=-1, keepdims=True)
            e = np.maximum(np.abs(u) ** 10, np.abs(v) ** 5)
            V = (d * (R * (1 - .045 * e))[..., None]).reshape(-1, 3)
            i = np.arange(nu * nv).reshape(nu, nv)
            Fc = [(i[a, b], i[a + 1, b], i[a + 1, b + 1], i[a, b + 1]) for a in range(nu - 1) for b in range(nv - 1)]
            g = Geo(V, Fc, sharp=180)
            if (g.normals() * V).sum() < 0:
                g.f = [q[::-1] for q in g.f]
            out.setdefault(s == 1, []).append(g)
    parts = [many(v).paint(O1 if k else W1).use('bone') for k, v in out.items()]
    return parts + [ball(R * .968, 28, 18).paint(INK).use('skin')]


BR = .50 * U
g_, ax_, pn_ = m.grip[1]
BC = A(1.6, 0, 1.0)                                                     # where it is modelled: apart, so that it bakes no shade on her
m.bone('ball', BC, BC + UP * BR, 'root')
for g in volley(BR):
    m.add(g.surface('smooth').move(*BC), 'ball')


# ---- the scarf: a collar roll and two long ends that stream from her left shoulder
def ribbon(name, P_, w, nr, cols, bone='chest'):
    Q = spline(np.array(P_), 8)
    q = np.linspace(0, 1, len(Q))
    Q = Q + np.outer(sin(q * 9) * .05 * U * q, nr)
    g = sweep(Q, nr, w * U * (.45 + .55 * smoothstep(q, 0, .35)) * (1 + .08 * sin(q * 11)) * np.sqrt(np.clip((1.0 - q) / .10, .02, 1)), .013 * U, .10 * sin(q * 6), 20)
    g.col[:, :3] = ramp([(0, cols[0]), (.4, cols[1]), (1, cols[2])], g.t)
    n = len(Q)
    C = m.chain(name, [Q[0], Q[n // 4], Q[n // 2], Q[n * 3 // 4], Q[-1]], bone)
    m.soft.append(dict(bones=C, w=.40, gain=1.1, amp=5.0, phase=len(m.soft), most=45))
    t = g.t * 4
    W = {bone: np.clip(1 - t * 2.5, 0, 1)}
    for i, b in enumerate(C):
        a = np.clip(1 - np.abs(t - (i + .5)), 0, 1)
        W[b] = np.where((i == 0) & (t < .5), 1, np.where((i == 3) & (t > 3.5), 1, a)) * (1 - W[bone])
    g.w = ('map', W, 0)
    m.add(g.use('cloth'))


sc = m.torso(np.array([pi - 1.05]), 133.5, np.array([.20 * U]))[0]
ribbon('scA', [sc, sc + A(.18, .35, .02) * U, sc + A(.42, .95, -.30) * U, sc + A(.55, 1.60, -.62) * U, sc + A(.95, 2.25, -.70) * U, sc + A(1.10, 2.95, -1.10) * U], .34, unit(A(.25, .45, 1)), (W0, W1, O2))
ribbon('scB', [sc + A(-.05, .02, -.04) * U, sc + A(.05, .35, -.18) * U, sc + A(.12, .85, -.75) * U, sc + A(.30, 1.30, -1.35) * U, sc + A(.40, 1.85, -1.75) * U, sc + A(.70, 2.30, -2.30) * U], .30, unit(A(.35, .8, 1)), (O0, O1, W1))
a = np.linspace(0, 2 * pi, 56, endpoint=False)
for k, (r_, z_, th, col) in enumerate(((.415, 137.6, .070, W1), (.475, 135.9, .062, W0))):
    zz = m.M(A(0, 0, z_ / 100))[2]
    Q = np.stack([r_ * 1.10 * U * sin(a), P['neck'][1] - r_ * .95 * U * cos(a) - .02 * U, zz + (-.10 * np.maximum(cos(a), 0) ** 2 + .035 * cos(a * 3 + k)) * U], 1)
    m.add(cord(Q, np.stack([sin(a), -cos(a), 0 * a], 1), th * U * (1 + .12 * cos(a * 5 + k)), 1, True, None, col, 12, 'cloth'), 'chest')

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


ORG = A(0, 9, 1)                                                        # modelled far behind her, brought into place by the keys
END = A(-.05, -6.1, .95)                                                # where the comet lands


def cone(R, L, a0, c0, c1, twist=0.0, n=40, k=16, lobes=0, deep=.0):
    """A veil of light behind the ball: round in front, drawn out to nothing. Travels to -Y."""
    t = np.linspace(0, 1, k) ** 2.0
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rows = [np.stack([(r := R * (math.sqrt(1 - (1 - min(1, x / .16)) ** 2) * (1 - max(0, x - .1) / .9) ** 1.1 + .004) * (1 + deep * cos(lobes * a + twist * x))) * cos(a), 0 * a + L * (x - .14), r * sin(a)], 1) for x in t]
    g = _stitch(rows, False, 180)
    q = np.repeat(t, n)
    g.col[:, :3] = mix(c0, c1, q)
    g.col[:, 3] = a0 * (1 - smoothstep(q, .55, 1))
    return g.use('fx').move(*ORG)


fxb('fx_comet', ORG, FRONT)
for g in (cone(BR * 1.40, 1.9, .72, '#ff9a2a', '#ff3c00', 5, 40, 18, 5, .08), cone(BR * 1.80, 2.3, .26, '#c8f5ff', '#2fb4e4', 7, 40, 18, 4, .12)):
    m.add(g, 'fx_comet')
for k in range(3):                                                      # three ribbons of wind wound round its path
    q = np.linspace(0, 1, 40)
    R_ = BR * (1.95 - 1.1 * q); an = 2 * pi * (k / 3 + 1.25 * q)
    Q = ORG + np.stack([R_ * cos(an), 2.3 * q - .1, R_ * sin(an)], 1)
    g = sweep(Q, np.stack([cos(an), 0 * an, sin(an)], 1), .050 * sin(pi * q) ** .7 + .002, .006, 0, 10)
    g.paint(AIR2).col[:, 3] = .95 * (1 - g.t ** 2)
    m.add(g.use('fx'), 'fx_comet')
fxb('fx_smack', ORG, FRONT)                                             # the hand meets the ball
m.add(star(.62, 8, .10, '#ffffff', '#ffd9a0').aim(ORG, FRONT, UP), 'fx_smack')
m.add(disc_ring(.46, .10, 56, '#ffffff', AIR, 1, 0).aim(ORG + A(0, .05, 0), FRONT, UP), 'fx_smack')
for i, (R_, w_) in enumerate(((.55, .26), (.75, .26), (.95, .26))):    # rings of air it leaves behind
    fxb(f'fx_hoop{i}', ORG, FRONT)
    m.add(disc_ring(R_, w_, 64, '#ffffff', AIR, .95, 0).aim(ORG, FRONT, UP), f'fx_hoop{i}')
fxb('fx_boom', ORG, UP)                                                 # it bursts on the floor: a crown of wind blades round a white heart
for i in range(12):
    b0 = 2 * pi * i / 12
    d = A(cos(b0), sin(b0), 0)
    L = 1.15 if i % 2 else .82
    g = petal(ORG + d * .10, unit(d + UP * (.55 if i % 2 else 1.0)), unit(UP - d * .5), L, .34, 38, bud(12, .5, .4, .4), .02, .25, 12)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.4, '#ffb45a' if i % 2 else AIR2), (1, '#f0660e' if i % 2 else '#56cdf0')], g.t)
    g.col[:, 3] = .92 * (1 - .75 * g.t ** 2)
    m.add(g.use('fx'), 'fx_boom')
m.add(ball(.30, 24, 14).paint('#ffffff', alpha=.95).use('fx').move(*ORG), 'fx_boom')
fxb('fx_floor', ORG, UP)
m.add(disc_ring(1.25, .22, 72, '#ffffff', AIR, .95, 0), 'fx_floor'); m.parts[-1].move(*ORG)
m.add(disc_ring(.88, .10, 64, '#ffc27a', '#ff7a1a', .9, 0), 'fx_floor'); m.parts[-1].move(*ORG)
fxb('fx_leap', ORG, UP)                                                 # the floor where she takes off
m.add(disc_ring(.75, .20, 56, '#ffffff', AIR, .8, 0), 'fx_leap'); m.parts[-1].move(*ORG)
# the guard: a wheel of wind in front of her forearms, three rings and swept blades
GC = A(0, -1.02, .98)
fxb('fx_wheel', ORG, FRONT)
for R_, w_, c0, al in ((1.00, .13, '#ffffff', .95), (.84, .05, O3, .95), (.50, .05, AIR2, .9)):
    m.add(disc_ring(R_, w_, 72, c0, AIR, al, .05).aim(ORG, FRONT, UP), 'fx_wheel')
for i in range(9):
    b0 = 2 * pi * i / 9
    q = np.linspace(0, 1, 16)
    r_, an = .34 + .60 * q, b0 + 1.0 * q
    Q = ORG + np.stack([r_ * cos(an), -.10 * sin(pi * q), r_ * sin(an)], 1)
    g = sweep(Q, FRONT, .085 * sin(pi * np.clip(q, .02, .98)) ** .8, .008, 0, 10)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.5, AIR), (1, O2 if i % 3 == 0 else '#3fb8e6')], g.t); g.col[:, 3] = .80
    m.add(g.use('fx'), 'fx_wheel')
fxb('fx_hit', ORG, FRONT)
m.add(star(.55, 6, .11, '#ffffff', AIR).aim(ORG, FRONT, UP), 'fx_hit')
m.add(disc_ring(.62, .08, 56, '#ffffff', O2, 1, 0).aim(ORG, FRONT, UP), 'fx_hit')

# ---------------------------------------------------------------- posture and moves. Lengths in heads of her own.
HIPZ = P['hips'][2] / U
at0 = lambda p: tuple(np.asarray(p, float) - ORG)


def body(hips, rot, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
    p = dict(hips=dict(loc=tuple(A(*hips) * U), rot=rot), spine=spine, chest=chest, neck=neck, head=head)
    p['shout'] = dict(scale=.001)
    return p


def feet(p, L, R):
    """(x, y, height, yaw, heel lift) of each foot, heads and degrees; knees look where the toes look."""
    for n, (x, y, z, yaw, lift) in (('leg.L', L), ('leg.R', R)):
        W = quat((0, 0, yaw)) @ quat((lift, 0, 0))
        k = math.radians(yaw)
        m.place(p, n, A(x * U, y * U, P['ankle'][2] + z * U), (sin(k) * 1.0, -cos(k), .25), W)
    return p


def hands_(p, L, R, lp=(.8, .5, -.9), rp=(-.8, .5, -.9), LW=None, RW=None):
    m.place(p, 'arm.L', A(*L) * U, lp, LW); m.place(p, 'arm.R', A(*R) * U, rp, RW)
    return p


def carry(p, at, along=(1, -.25, 0), pole=(.7, .8, -.9)):
    """The ball rests on the open left palm."""
    return m.hold(p, 1, A(*at) * U, along, (0, 0, 1), pole)


def ready(b=0.0):
    p = body((-.17, 0, -.07 + .012 * b), (2, 8, 14), (-4, -7, -4), (-2 - 1.2 * b, -6, -8), (4, 1, -1), (-2, 4, -2 - 3 * b))
    feet(p, (.90, -.48, 0, 42, 0), (-.34, .20, 0, -16, 0))
    m.place(p, 'arm.R', A(-1.02, .02, 3.58 + .02 * b) * U, (-1, .9, .15))
    carry(p, (1.58, -.95, 4.72 + .04 * b))
    p['hand.R'] = (-8, -8, 0)
    return p


READY = ready()
m.stance(READY)
palm = lambda a_, lift=0: a_.at('hand.L', g_ + pn_ * (BR + .015 * U)) + Vector((0, 0, lift))


def ball_idle(a_, f):
    a_.put('ball', palm(a_), quat((0, 0, 4 * f)))


m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 34, 70), ball_idle, loop=True, step=3)

ATT, SM, HIT = 70, 31, 37
TOSS0 = carry(feet(m.place(body((-.05, 0, -.42), (8, 2, 10), (6, 0, 0), (6, 0, 2), (-3, 0, 0), (-10, 0, -8)), 'arm.R', A(-1.0, .30, 3.4) * U, (-1, .7, 0)), (.55, -.40, 0, 24, 0), (-.40, .30, 0, -24, 0)), (1.05, -1.15, 3.75))
TOSS1 = hands_(feet(body((.02, -.10, .02), (-3, 0, 8), (-5, 0, 0), (-8, 0, 0), (-6, 0, 0), (-14, 0, -4)), (.48, -.45, 0, 20, 0), (-.40, .32, .06, -20, 18)), (.62, -1.35, 6.75), (-1.0, .15, 3.8), (.9, .3, -.6))
RUN = hands_(feet(body((0, -1.05, -.28), (16, 0, -14), (8, 0, 4), (4, 0, 8), (-8, 0, 2), (-22, 0, 6)), (.24, -.30, .34, 6, 42), (-.22, -1.95, 0, -6, 0)), (.85, -.10, 4.2), (-.80, -1.75, 4.3), (.8, 1, 0), (-.9, .6, -.3))
PLANT = hands_(feet(body((0, -2.25, -.92), (22, 0, -10), (14, 0, 2), (8, 0, 4), (-14, 0, 0), (-30, 0, 4)), (.40, -2.75, 0, -8, 0), (-.36, -2.10, 0, -30, 8)), (.95, -1.20, 2.9), (-.95, -1.05, 2.9), (.6, 1, .5), (-.6, 1, .5))
LEAP = hands_(feet(body((0, -2.95, 1.55), (-12, 0, -22), (-8, 0, -6), (-10, 0, -10), (0, 0, 8), (-4, 0, 26)), (.28, -2.30, 1.25, 0, 55), (-.36, -1.55, 1.95, -14, 80)), (.52, -4.50, 8.60), (-1.0, -2.40, 7.60), (.9, .3, -.5), (-.9, .5, .4))
COCK = hands_(feet(body((0, -3.30, 2.05), (-20, 0, -32), (-14, 0, -8), (-16, 0, -14), (4, 0, 12), (4, 0, 36)), (.30, -2.05, 2.55, 0, 75), (-.40, -1.55, 3.35, -16, 105)), (.55, -4.95, 9.10), (-.80, -2.45, 8.75), (.9, .3, -.5), (-1, -.1, .5))
SMASH = hands_(feet(body((0, -3.55, 2.05), (18, 0, 20), (16, 0, 6), (18, 0, 12), (-8, 0, -8), (-18, 0, -20)), (.34, -3.95, 2.05, 4, 20), (-.36, -2.75, 2.35, -8, 60)), (.95, -3.35, 6.2), (-.28, -5.35, 9.00), (.8, .8, .2), (-.9, -.2, .9))
THRU = hands_(feet(body((0, -3.75, 1.35), (24, 0, 30), (18, 0, 8), (20, 0, 14), (-10, 0, -10), (-26, 0, -26)), (.36, -4.35, 1.05, 6, 10), (-.36, -3.25, 1.35, -8, 42)), (1.05, -3.0, 5.4), (.25, -5.45, 5.3), (.8, .8, .2), (-.9, .2, .5))
LAND = hands_(feet(body((0, -3.85, -1.05), (22, 0, 14), (14, 0, 2), (10, 0, 4), (-12, 0, -2), (-32, 0, -10)), (.62, -4.55, 0, 22, 0), (-.52, -3.35, 0, -34, 22)), (1.25, -4.1, 3.3), (-.75, -4.55, 2.4), (.8, .8, .2), (-.9, .6, .2))
HOLD = hands_(feet(body((0, -3.80, -.80), (16, 0, 16), (8, 0, 2), (6, 0, 4), (-8, 0, -4), (-22, 0, -14)), (.62, -4.55, 0, 22, 0), (-.52, -3.35, 0, -34, 16)), (1.20, -4.1, 3.5), (-.85, -4.35, 2.7), (.8, .8, .2), (-.9, .6, .2))
STEP = hands_(feet(body((0, -1.95, -.20), (4, 0, 14), (2, 0, 0), (0, 0, 0), (0, 0, -4), (-6, 0, -8)), (.52, -2.45, 0, 26, 0), (-.30, -1.45, .22, -16, 22)), (1.1, -2.2, 3.9), (-1.0, -1.9, 3.6))


def curve(f, t):
    x = sorted(t)
    y = [np.asarray(t[k], float) for k in x]
    if y[0].ndim == 0:
        return float(pchip(x, [float(v) for v in y], float(f)))
    return np.array([float(pchip(x, [v[i] for v in y], float(f))) for i in range(len(y[0]))])


SPOT = A(-.26, -5.95, 9.25) * U                                         # where hand and ball meet
UPB = {6: 0, 7: 0, 20: 0, SM: 0}


def ball_att(a_, f):
    h = palm(a_)
    if f <= 6:
        a_.put('ball', h, quat((0, 0, 4 * f)))
    elif f <= SM:                                                       # the toss: a clean parabola from palm to hand
        if not hasattr(a_, 'p0'):
            a_.p0 = np.array(h)
        q = (f - 6) / (SM - 6)
        p_ = a_.p0 * (1 - q) + SPOT * q
        p_[2] += 4 * .95 * q * (1 - q)
        a_.put('ball', p_, quat((-26 * (f - 6), 0, 0)))
    elif f <= HIT:
        q = (f - SM) / (HIT - SM)
        a_.put('ball', SPOT * (1 - q) + END * q, quat((-60 * f, 0, 0)), (.86, 1.20, .86) if f < HIT else 1.0)
    elif f < 56:
        a_.put('ball', END, None, .0011)
    else:
        a_.put('ball', h, quat((0, 0, 4 * f - 4 * ATT)), max(.0011, min(1, (f - 55) / 5)))


K = m.blink({}, 58)
W_ = Vector((0, -1, 0)).rotation_difference(Vector(unit(END - SPOT)))
RT = deg(W_)
fly = lambda f: SPOT + (END - SPOT) * (f - SM) / (HIT - SM)
show(K, 'fx_leap', (19, .3, at0((0, -2.45 * U, .03))), (24, 1.35, at0((0, -2.45 * U, .03))), (29, 0, at0((0, -2.45 * U, .03))))
show(K, 'fx_smack', (SM - 1, .5, at0(SPOT), RT), (SM + 1, 1.25, at0(SPOT), RT), (SM + 5, 0, at0(SPOT), RT))
show(K, 'fx_comet', (SM, (.7, .3, .7), at0(fly(SM)), RT), (SM + 2, (1, .8, 1), at0(fly(SM + 2)), RT), (HIT - 1, (1.1, 1.1, 1.1), at0(fly(HIT - 1)), RT), (HIT + 1, (.8, .5, .8), at0(END), RT), (HIT + 3, 0, at0(END), RT))
for i in range(3):
    f0 = SM + 1 + 1.6 * i
    f0 = int(round(f0)); o_ = at0(fly(f0))
    show(K, f'fx_hoop{i}', (f0, .25, o_, RT), (f0 + 4, 1.0, o_, RT), (f0 + 9, 0, o_, RT))
E0 = A(END[0], END[1], .04)
show(K, 'fx_boom', (HIT - 1, .2, at0(E0), (0, 0, 0)), (HIT + 3, 1.25, at0(E0), (0, 0, 25)), (HIT + 9, 1.35, at0(E0), (0, 0, 50)), (HIT + 15, 0, at0(E0), (0, 0, 70)))
show(K, 'fx_floor', (HIT, .2, at0(E0)), (HIT + 6, 1.35, at0(E0)), (HIT + 12, 1.7, at0(E0)), (HIT + 15, 0, at0(E0)))
m.play('attack', ATT, {6: TOSS0, 11: TOSS1, 16: RUN, 20: PLANT, 25: LEAP, 28: COCK, SM: SMASH, SM + 3: THRU, 40: LAND, 47: HOLD, 58: STEP}, K, ball_att, hit=HIT)

DEF, GA, GB, KN = 64, 13, 46, 26


def dig(z, lean=0, out=0.0):
    p = feet(body((0, .10 - out * .4, -1.18 + z), (24 + lean, 0, 0), (12, 0, 0), (6, 0, 0), (-10, 0, 0), (-30 - lean, 0, 0)), (.86, -.52, 0, 26, 0), (-.80, .28, 0, -30, 12))
    return hands_(p, (.115, -1.62 - out, 2.92 + z * 1.3), (-.115, -1.62 - out, 2.92 + z * 1.3), (.7, .2, -1), (-.7, .2, -1))


SINK, DIG, LIFT = carry(feet(m.place(body((0, 0, -.55), (12, 0, 6), (6, 0, 0), (4, 0, 0), (-6, 0, 0), (-16, 0, -4)), 'arm.R', A(-.9, -.8, 3.3) * U, (-1, .7, 0)), (.75, -.50, 0, 28, 0), (-.55, .24, 0, -26, 0)), (1.0, -1.3, 3.5)), dig(0), dig(.16, -6, .12)


def ball_def(a_, f):
    h = np.array(palm(a_))
    fa = np.array(a_.at('fore.L', m.limb('fore.L', np.array([.72]), np.array([.15]), np.array([0.]))[0])) * [0, 1, 1] + A(0, -.03, .10 * U + BR)
    if f <= 6:
        a_.put('ball', h, quat((0, 0, 4 * f)))
    elif f <= KN:                                                       # it jumps from her palm high up and drops on both forearms
        a_.q0 = getattr(a_, 'q0', h)
        q = (f - 6) / (KN - 6)
        p_ = a_.q0 * (1 - q) + A(0, -1.36 * U, 3.55 * U) * q
        p_[2] += 4 * .75 * q * (1 - q)
        a_.put('ball', p_, quat((-20 * (f - 6), 0, 0)))
    elif f <= 54:
        q = (f - KN) / (54 - KN)
        p_ = A(0, -1.36 * U, 3.55 * U) * (1 - q) + np.array(h) * q
        p_[2] += 4 * 1.0 * q * (1 - q)
        a_.put('ball', p_, quat((22 * (f - KN) * (1 - q), 0, 0)))
    else:
        a_.put('ball', h, quat((0, 0, 4 * (f - DEF))))


K = m.blink({}, KN, 58, shut=.4)
g0 = at0(GC)
show(K, 'fx_wheel', (GA - 4, .15, g0, (0, 0, 0)), (GA + 3, 1.05, g0, (0, 70, 0)), (KN, .95, g0, (0, 160, 0)), (KN + 4, 1.12, g0, (0, 230, 0)), (GB, 1.0, g0, (0, 330, 0)), (GB + 7, 0, g0, (0, 400, 0)))
show(K, 'fx_hit', (KN - 1, .4, g0), (KN + 2, 1.3, g0), (KN + 8, 0, g0))
m.play('defend', DEF, {6: SINK, GA: DIG, KN - 1: DIG, KN + 3: LIFT, 36: DIG, GB: DIG}, K, ball_def, guard=(GA, GB))

FY = {16: -1, 20: -2.2, 25: -3, 28: -3.3, 31: -3.5, 34: -3.7, 40: -3.8, 47: -3.8} if 'attack' in sys.argv else {}      # where she is, for the quick pictures
# ---------------------------------------------------------------- summon: on one knee, eyes closed; the ball circles down on the wind and she rises to take it
SUML = 58


def kneel(head=16, lift=0.0):
    p = feet(body((0, .06, -1.62 + lift), (20, 0, 8), (14, 0, 0), (12, 0, -4), (4, 0, 0), (head, 0, -4)), (.46, -.78, 0, 16, 0), (-.36, 1.05, .16, -10, 62))
    return hands_(p, (.62, -1.12, 3.05 + lift), (-.98, -.72, 1.62 + lift), (1, .5, -.2), (-1, .6, .1))


KN0, KN1 = kneel(), kneel(-34, .04)
RISE = hands_(feet(body((.02, -.20, -.62), (12, 0, 4), (6, 0, 0), (2, 0, -6), (-4, 0, 0), (-20, 0, 2)), (.62, -.66, 0, 28, 0), (-.36, .55, .05, -14, 26)), (1.10, -1.25, 4.4), (-1.15, .20, 3.0), (.8, .6, -.8), (-1, .7, .1))
TAKE = carry(feet(m.place(body((-.10, -.02, .03), (-3, 4, 12), (-6, -3, -2), (-7, -3, -8), (-2, 0, 0), (-14, 2, 0)), 'arm.R', A(-1.25, .15, 3.6) * U, (-1, .8, .15)), (.88, -.50, 0, 40, 0), (-.34, .22, 0, -16, 0)), (1.42, -1.10, 5.55))
DIP = carry(feet(m.place(body((-.14, 0, -.22), (7, 6, 13), (1, -5, -3), (2, -5, -8), (0, 0, 0), (-9, 3, -2)), 'arm.R', A(-1.05, .05, 3.45) * U, (-1, .8, .15)), (.90, -.48, 0, 42, 0), (-.34, .20, 0, -16, 0)), (1.54, -1.0, 4.25))
TK = 36


def ball_sum(a_, f):
    h = np.array(palm(a_))
    if f >= TK:
        a_.put('ball', h, quat((0, 0, 4 * (f - SUML))))
        return
    q = f / TK                                                          # a falling spiral that tightens onto her palm
    e = q * q * (3 - 2 * q)
    an = math.radians(-50 - 470 * (1 - q) ** 1.15)
    r_ = 2.5 * U * (1 - q ** 3.5)
    e3 = q ** 3
    p_ = h * e3 + A(0, -.3 * U, 0) * (1 - e3) + A(cos(an) * r_, sin(an) * r_, 0)
    p_[2] = (6.7 - 3.6 * q) * U * (1 - e) + (h[2] + .10 * U * sin(pi * q)) * e
    a_.put('ball', p_, quat((0, 0, 14 * (f - TK) - 88)))


K = m.blink({}, 5, 48, shut=.10)
for f in (0, 9, 13):
    for e_ in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e_] = dict(scale=(1, .06 if f < 13 else 1, 1))
for f in (2, 5):
    for e_ in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e_] = dict(scale=(1, .06, 1))
o0 = at0((0, -.1 * U, .03))
show(K, 'fx_leap', (3, .4, o0), (14, 1.25, o0), (24, 1.55, o0), (30, 0, o0))
show(K, 'fx_floor', (18, .2, o0), (26, .75, o0), (34, 1.0, o0), (38, 0, o0))
for i in range(3):                                                      # three hoops of wind rise round her as she stands up
    o1, o2 = at0((0, -.1 * U, (.4 + .9 * i) * U)), at0((0, -.1 * U, (2.4 + 1.6 * i) * U))
    show(K, f'fx_hoop{i}', (17 + 3 * i, .5, o1, (90, 0, 0)), (24 + 3 * i, 1.15 - .10 * i, o2, (90, 0, 0)), (31 + 3 * i, 0, o2, (90, 0, 0)))
m.play('summon', SUML, {0: KN0, 9: KN0, 15: KN1, 25: RISE, 33: TAKE, TK + 1: TAKE, 44: DIP, SUML: READY}, K, ball_sum)

CARD = dict(clip='idle', frame=0, yaw=14, pitch=-6, zoom=1.04, shift=(0, -.035))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 0), ('body', 155, 8), ('head', 25, 3), ('chest', 20, 4), ('body', 90, 5), ('chest', 170, 4), ((A(0, 0, 1.6 * U), 3.2 * U), 25, 4))
        m.preview(sys.argv[1], [((A(0, FY.get(int(x), 0) * U, 5.2 * U), 11 * U), 40, 8) for x in fr] if fr else v, clip or 'idle', [int(x) for x in fr] or 0, size=560 if fr else 800)
    else:
        m.finish(card=CARD, ao_tint='#4a2a2a', ao=0 if '--draft' in sys.argv else .5)

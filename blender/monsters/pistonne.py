"""Pistonne, Boilerplate Boxer: an engineer sealed in riveted boilerplate, a diver's helmet with a valve wheel on its crown and two coals for eyes. A boiler on
her back feeds two huge gauntlets through hoses; in each a steam piston drives the fist. The needle on her breastplate shows how long you have left.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch
import human

m = Human('pistonne', 'Pistonne, Boilerplate Boxer', H=2.34, build=dict(mix=.42, wide=1.13, legs=1.03, jaw=.3, heads=7.3, arm=1.02), deck='Clockwork', role='medium',
          attribute='EARTH', type='Machine', level=6, atk=2500, defense=1700, accent='#ff5a36', range='melee', reach=3.1,
          lore='She was hired to test the strength of boilers, and no boiler has passed. When the needle on her breastplate leaves the white, the city moves its walls.')
U = m.U
C0, C1, C2, C3 = '#84493a', '#d08b74', '#f2c2ae', '#ffe4d8'             # polished copper
L0, L1, L2 = '#3a1c15', '#7c4133', '#b0705c'                            # copper-brown leather
BR, BR1 = '#e9b95c', '#ffe3a2'
I0, I1, I2 = '#1f1f26', '#3b3c47', '#777a8a'                            # dark iron
ST, CR = '#e6e2de', '#fff1d8'
INK, EYE = '#17110f', '#ff5a36'
CU = lambda t: ramp([(0, C0), (.5, C1), (1, C2)], np.clip(t, 0, 1))
LE = lambda t: ramp([(0, L0), (.6, L1), (1, L2)], np.clip(t, 0, 1))
IR = lambda t: ramp([(0, I0), (.6, I1), (1, I2)], np.clip(t, 0, 1))
SIDES = ((1, '.L'), (-1, '.R'))


def turned(prof, seg=28, col=BR, mat='metal'):
    """Lathe about z, closed at the axis when the profile starts and ends there."""
    return lathe(prof, seg, 1, 50).paint(col).use(mat)


def gearring(R, r_in, n, h, t):
    """A cog about z with softly rounded teeth: R root radius, h tooth height, t thickness."""
    k = n * 6
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    ro = R + h * smoothstep(np.clip(cos(a * n) * 1.7, -1, 1) * .5 + .5, 0, 1)
    b = t * .24
    rows = [(r_in + 0 * a, -t / 2), (r_in + 0 * a, t / 2), (np.full(k, R * .93), t / 2), (ro - b, t / 2), (ro, t / 2 - b), (ro, -t / 2 + b), (ro - b, -t / 2), (np.full(k, R * .93), -t / 2)]
    v = np.concatenate([np.stack([r * cos(a), r * sin(a), np.full(k, z)], 1) for r, z in rows])
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % 8) * k + (j + 1) % k, ((i + 1) % 8) * k + j) for i in range(8) for j in range(k)]
    g = Geo(v, f, sharp=60)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def studs(P, N, r=.020, col=BR):
    o = []
    for p, n in zip(P, N):
        g = lathe([(r * U, -.3 * r * U), (r * U * .82, r * U * .55), (0, r * U * .85)], 8, sharp=180)
        o.append(g.aim(p, n, (.13, -.7, .7)).paint(col))
    return many(o).use('metal')


def bolts(o, n, R, k, r=.02, col=BR, a0=0.0, lift=0.0):
    """A ring of k rivets about the point o with axis n."""
    n = unit(n)
    x = unit(np.cross(n, UP if abs(n[2]) < .9 else FRONT)); y = np.cross(n, x)
    a = a0 + np.arange(k) * 2 * pi / k
    return studs([o + (x * cos(q) + y * sin(q)) * R + n * lift for q in a], [n] * k, r, col)


m.hands(left=120, right=120)
m.suit(INK, lines=False)
nk = m.P['neck']

# ---------------------------------------------------------------- the helmet
F = human.Form(m, human._helm_shape(m, keel=.012, muzzle=.045, wide=1.10, brow=.045, top=.585, jaw=.10))
win = lambda c: (np.abs(c.x / 7.3) ** 3.2 + np.abs((c.z - 151.6 - .10 * c.ax) / 2.75) ** 3.2) ** (1 / 3.2)      # the window
F.shell(lambda c: lo(hi((win(c) - 1) * 4, (c.aa - 1.5) * 9), c.z - 139.6), .040, lambda c: CU((c.z - 141) / 24), None, mat='metal', relax=6)
F.shell(lambda c: lo((win(c) - 1.02) * 4, (1.42 - win(c)) * 4, (1.4 - c.aa) * 9), .105, lambda c: ramp([(0, '#c48a35'), (1, BR1)], (c.z - 146) / 11), BR, mat='metal', relax=6, trim_r=.010)
F.shell(lambda c: lo(c.z - 154.6 - .34 * c.ax - .7 * np.exp(-(c.x / 2.2) ** 2) * -1, 158.6 + .10 * c.ax - c.z, (1.22 - c.aa) * 9), .135, lambda c: CU((c.z - 152) / 9), BR, mat='metal', trim_r=.010, relax=6)      # a heavy brow
F.shell(lambda c: lo(148.6 - .20 * c.ax - c.z, c.z - 139.2, (.98 - c.aa) * 9 + .35 * (c.z - 144)), .115, lambda c: CU((c.z - 138) / 13), BR, mat='metal', trim_r=.012, relax=8, double=True)              # the chin bar
F.shell(lambda c: lo(1.25 - c.ax, hi(c.z - 158.4, (c.aa - 2.5) * 9), c.z - 146), .075, lambda c: IR(.6), BR, mat='metal', trim_r=.008)
for q_ in (1, -1):                                                       # slots in the chin bar
    for i in range(3):
        P = [F.spot(q_ * (1.0 + 1.45 * i), 146.9 - .28 * i - k * 3.4) for k in np.linspace(0, 1, 6)]
        P = [x for x in P if x]
        m.add(cord(np.array([x[0] + x[1] * .108 * U for x in P]), np.array([x[1] for x in P]), .021 * U, .6, False, None, INK, 8, 'bone'), 'head')
g = rings([m.skull(np.linspace(-pi, pi, 36, endpoint=False), e, .006 * U) for e in np.linspace(-1.35, 1.35, 18)], True)
m.add(g.paint('#0b0706').use('cloth'), 'head')
m.eyes(EYE, x=.175, z=-.055, w=.115, h=.040, slant=.46, F=F, lift=.050)
a_, b_ = F.spot(0, 155.2), F.spot(0, 147.6)                              # one iron bar before the window
m.add(rod(np.array([a_[0] + a_[1] * .07 * U, (a_[0] + b_[0]) / 2 + FRONT * .085 * U, b_[0] + b_[1] * .07 * U]), .024 * U, 10, 4).paint(I1).use('metal'), 'head')
P, N_ = [], []
for t in np.linspace(0, 2 * pi, 14, endpoint=False):                     # bolts round the window
    s_ = F.spot(8.55 * np.sign(cos(t)) * abs(cos(t)) ** .62, 151.6 + .10 * 8.5 * abs(cos(t)) + 3.55 * np.sign(sin(t)) * abs(sin(t)) ** .62)
    if s_:
        P.append(s_[0] + s_[1] * .106 * U); N_.append(s_[1])
m.add(studs(P, N_, .019, I1), 'head')
for q_, sfx in SIDES:                                                    # round ports over the ears, with a hose to the collar
    c = m.HC + A(q_ * .49, .02, -.02) * U
    n = unit(A(q_, -.10, .04))
    m.add(turned([(0, -.09 * U), (.215 * U, -.09 * U), (.225 * U, -.05 * U), (.215 * U, .0), (.185 * U, .035 * U), (.150 * U, .040 * U), (.140 * U, .02 * U), (0, .02 * U)], 32, BR).aim(c, n, UP), 'head')
    m.add(turned([(.139 * U, .015 * U), (.10 * U, .045 * U), (.05 * U, .060 * U), (0, .063 * U)], 28, C1).aim(c, n, UP), 'head')
    m.add(bolts(c, n, .180 * U, 8, .018, I1, .2, .032 * U), 'head')
    P = np.array([c + n * .05 * U, c + n * .20 * U + A(0, .05, -.10) * U, c + n * .20 * U + A(0, .10, -.34) * U, c + A(q_ * -.02, .16, -.56) * U])
    g = tube(P, .062 * U, 12, 7, sharp=180)
    r_ = .5 + .5 * cos(np.linspace(0, 1, len(g.v)) * 14 * 2 * pi)
    m.add(g.paint(L1).use('skin'), 'head')
# the valve wheel on the crown
vo, vn = m.HC + A(0, .17, .545) * U, unit(A(0, .42, 1))
m.bone('valve', vo, vo + vn * .1 * U, 'head')
m.add(turned([(0, -.10 * U), (.17 * U, -.10 * U), (.185 * U, -.05 * U), (.15 * U, .03 * U), (.085 * U, .06 * U), (.075 * U, .09 * U), (0, .09 * U)], 28, BR).aim(vo, vn, FRONT), 'head')
g = ring(.245 * U, .036 * U, 36, 10, sharp=180).paint('#c8301e').use('bone')
m.add(g.aim(vo + vn * .125 * U, vn, FRONT), 'valve')
vx = unit(np.cross(vn, FRONT)); vy = np.cross(vn, vx)
for k in range(5):
    d = vx * cos(2 * pi * k / 5) + vy * sin(2 * pi * k / 5)
    m.add(rod(np.array([vo + vn * .125 * U, vo + vn * .115 * U + d * .12 * U, vo + vn * .125 * U + d * .24 * U]), .024 * U, 8, 2).paint('#c8301e').use('bone'), 'valve')
m.add(turned([(0, .06 * U), (.07 * U, .06 * U), (.075 * U, .13 * U), (.05 * U, .17 * U), (0, .175 * U)], 20, BR).aim(vo, vn, FRONT), 'valve')

# ---------------------------------------------------------------- collar: a diver's bolted ring
cc = nk + A(0, -.015, .13) * U
cn = unit(A(0, -.14, 1))
g = turned([(.36 * U, -.15 * U), (.56 * U, -.17 * U), (.60 * U, -.13 * U), (.585 * U, -.06 * U), (.47 * U, .02 * U), (.455 * U, .10 * U), (.42 * U, .13 * U), (.37 * U, .12 * U), (.35 * U, .02 * U)], 48, C1)
g.col[:, :3] = CU(.1 + (g.v[:, 2] / U + .17) * 3.0)
g.scale(1.08, .92, 1)
m.add(g.aim(cc, cn, FRONT), 'chest')
a = np.linspace(0, 2 * pi, 48, endpoint=False)
for r_, z_, w_ in ((.60, -.125, .017), (.475, .035, .012)):
    P = np.stack([r_ * 1.08 * U * cos(a), r_ * .92 * U * sin(a), 0 * a + z_ * U], 1)
    m.add(cord(P, np.stack([cos(a), sin(a), 0 * a + .3], 1), w_ * U, 1, True, None, BR).aim(cc, cn, FRONT), 'chest')
for k in range(10):
    t = 2 * pi * (k + .5) / 10
    g = turned([(.040 * U, -.03 * U), (.040 * U, .022 * U), (.030 * U, .034 * U), (0, .036 * U)], 6, BR).aim(A(.535 * 1.08 * cos(t), .535 * .92 * sin(t), -.035) * U, unit(A(cos(t), sin(t), 1.6)), UP)
    m.add(g.aim(cc, cn, FRONT), 'chest')

# ---------------------------------------------------------------- trunk: a riveted boiler over a leather jacket
top = lambda c: 133.0 - c.z - .10 * np.maximum(c.ax - 9, 0) ** 1.3
m.shell(lambda c: lo(c.z - 95, top(c) + 1.5, c.trunk + 1, hi(110 - c.z, c.ax - 12.5, c.z - 129)), .016, lambda c: LE((c.z - 96) / 36), None, mat='skin')
m.shell(lambda c: lo(top(c), c.z - 108.0 + .30 * np.maximum(9 - c.ax, 0) * (c.y < 0), 14.6 - c.ax + .16 * (c.z - 120) - .012 * np.maximum(c.z - 118, 0) ** 2, c.trunk + 3), .125, lambda c: CU((c.z - 104) / 28), BR, mat='metal', relax=12, trim_r=.018,
        lift=lambda c: .055 * np.exp(-((c.z - 119) / 8.0) ** 2) * (c.y < 2) + .03 * np.exp(-(c.ax / 6.0) ** 2) * (c.y < 0))
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (97.2 + 3.9 * k) + .12 * np.maximum(9 - c.ax, 0) * (c.y < 2), (102.6 + 3.9 * k) - c.z - .12 * np.maximum(9 - c.ax, 0) * (c.y < 2), c.trunk + 2), .044 + .010 * k,
            lambda c, k=k: CU(.70 - c.y / 34) if k % 2 == 0 else IR(.75 - c.y / 40), BR, mat='metal', trim_r=.010, relax=10)
# the pressure gauge
p, nn, w = m.spot(0, 120.5)
nn = unit(nn * [0, 1, .35]); gc = p + nn * .215 * U
m.add(turned([(0, -.10 * U), (.285 * U, -.10 * U), (.300 * U, -.06 * U), (.300 * U, .0), (.275 * U, .040 * U), (.235 * U, .055 * U), (.215 * U, .035 * U), (0, .035 * U)], 44, BR).aim(gc, nn, UP), 'chest')
m.add(turned([(.214 * U, .030 * U), (.205 * U, .042 * U), (0, .042 * U)], 40, CR, 'bone').aim(gc, nn, UP), 'chest')
m.add(bolts(gc, nn, .262 * U, 10, .018, I1, .3, .045 * U), 'chest')
gx = unit(np.cross(UP, nn)); gy = np.cross(nn, gx); gx = gx if gx[0] > 0 else -gx
GA_ = lambda t: gx * -cos(math.radians(t)) + gy * sin(math.radians(t))     # 0 = left end of the scale as you read it, 180 = right end
for t in np.linspace(-30, 210, 13):
    big = abs((t + 30) % 60) < 1
    d = GA_(180 - t) if False else (gx * cos(math.radians(180 - t)) + gy * sin(math.radians(180 - t)))
    red = t < -200
    m.add(rod(np.array([gc + nn * .046 * U + d * (.145 if big else .160) * U, gc + nn * .046 * U + d * .188 * U]), (.010 if big else .006) * U, 6, 1).paint(INK).use('bone'), 'chest')
P = np.array([gc + nn * .046 * U + (gx * cos(t) + gy * sin(t)) * .176 * U for t in np.radians(np.linspace(-28, 38, 12))])
m.add(cord(P, nn, .016 * U, .5, False, None, '#d8321e', 6, 'bone'), 'chest')
m.bone('needle', gc + nn * .05 * U, gc + nn * .15 * U, 'chest')
N0 = 200.0                                                               # where the needle rests, degrees from the right
d = gx * cos(math.radians(N0)) + gy * sin(math.radians(N0))
m.add(rod(np.array([gc + nn * .058 * U - d * .05 * U, gc + nn * .058 * U + d * .165 * U]), [.016 * U, .005 * U], 8, 1).paint('#d8321e').use('bone'), 'needle')
m.add(ball(.028 * U, 14, 8).move(*(gc + nn * .058 * U)).paint(BR).use('metal'), 'needle')
for z, x in ((128.5, 6.2), (128.0, 9.8), (113.0, 9.2), (112.4, 12.0)):
    for back in (False, True):
        q = [m.spot(s_ * x, z, back) for s_ in (1, -1)]
        m.add(studs([i[0] + i[1] * .140 * U for i in q if i], [i[1] for i in q if i], .030), 'chest')

# ---------------------------------------------------------------- the boiler on her back
bz = m.torso(pi, 121)[2]
yb = m.torso(pi, 121)[1]
bo = A(0, yb + .36 * U, bz - .62 * U)
g = turned([(0, -.02 * U), (.20 * U, .0), (.32 * U, .07 * U), (.36 * U, .18 * U), (.365 * U, .35 * U), (.365 * U, 1.00 * U), (.36 * U, 1.12 * U), (.31 * U, 1.24 * U), (.19 * U, 1.32 * U), (0, 1.35 * U)], 40, C1)
g.col[:, :3] = CU(.12 + .62 * g.v[:, 2] / U)
m.add(g.move(*bo), 'chest')
for z in (.22, .66, 1.08):
    g = turned([(.355 * U, -.045 * U), (.385 * U, -.040 * U), (.385 * U, .040 * U), (.355 * U, .045 * U)], 40, BR).move(*(bo + UP * z * U))
    m.add(g, 'chest')
    t = np.linspace(-.35 * pi, 1.35 * pi, 13)
    m.add(studs([bo + UP * z * U + A(cos(q), sin(q), 0) * .383 * U for q in t], [A(cos(q), sin(q), 0) for q in t], .022, C0), 'chest')
fd = unit(A(0, 1, .10)); fc = bo + UP * .87 * U + A(0, .375, 0) * U       # a round fire door with a glow behind its bars
m.add(turned([(0, -.05 * U), (.175 * U, -.05 * U), (.185 * U, -.01 * U), (.170 * U, .025 * U), (.140 * U, .03 * U), (.130 * U, .005 * U), (0, .005 * U)], 34, BR).aim(fc, fd, UP), 'chest')
g = lathe([(.129 * U, .010 * U), (.07 * U, .014 * U), (0, .016 * U)], 30, sharp=180)
r_ = np.hypot(g.v[:, 0], g.v[:, 1]) / (.129 * U)
g.col[:, :3] = ramp([(0, '#ffe2a0'), (.5, '#ff9a3c'), (1, '#d83a14')], r_)
m.add(g.use('glow:' + EYE).aim(fc, fd, UP), 'chest')
for x in (-.065, 0, .065):
    h_ = math.sqrt(.135 ** 2 - x * x)
    m.add(rod(np.array([fc + fd * .030 * U + A(x, 0, -h_) * U, fc + fd * .038 * U + A(x, 0, h_) * U]), .013 * U, 8, 1).paint(I1).use('metal'), 'chest')
for q_, sfx in SIDES:                                                    # two stacks with flared mouths
    b0 = bo + A(q_ * .22, .02, 1.18) * U
    d = unit(A(q_ * .30, .30, 1))
    g = turned([(0, -.05 * U), (.085 * U, -.05 * U), (.080 * U, .30 * U), (.080 * U, .46 * U), (.125 * U, .60 * U), (.130 * U, .65 * U), (.105 * U, .655 * U), (.070 * U, .56 * U), (0, .54 * U)], 26, C1)
    g.col[:, :3] = CU(.25 + .9 * g.v[:, 2] / U)
    g.tint(INK, (np.hypot(g.v[:, 0], g.v[:, 1]) < .108 * U) * (g.v[:, 2] > .5 * U) * .92)
    m.add(g.aim(b0, d, FRONT), 'chest')
    for z in (.08, .44):
        m.add(turned([(.078 * U, -.025 * U), (.100 * U, -.02 * U), (.100 * U, .02 * U), (.078 * U, .025 * U)], 24, BR).aim(b0 + d * z * U, d, FRONT), 'chest')
STACK = [bo + A(q_ * .22, .02, 1.18) * U + unit(A(q_ * .30, .30, 1)) * .66 * U for q_ in (1, -1)]

# ---------------------------------------------------------------- shoulders and sleeves
for q_, sfx in SIDES:
    sh = m.P['shoulder'] * [q_, 1, 1]
    for i, (dx, dz, k_, el) in enumerate(((.10, -.02, 1, .85), (.21, -.22, .92, .36), (.27, -.42, .80, .0))):
        R = .55 * k_ * U
        e = unit(A(q_ * (.60 + .30 * i), 0, el)); o = sh + A(q_ * dx, 0, dz) * U
        pf = [(R * sin(v), R * .82 * cos(v)) for v in np.linspace(0, 1.20, 9)] + [(R * sin(1.20) + .014 * U, R * .82 * cos(1.24)), (R * sin(1.20) - .014 * U, R * .82 * cos(1.31)), (R * .84, R * .30), (R * .5, R * .60)]
        g = lathe(pf, 36, 1, 180)
        ang = np.arccos(np.clip(g.v[:, 2] / (R * .82), -1, 1))
        g.col[:, :3] = CU(1.05 - ang / 1.3 * .95) if i != 1 else IR(1.1 - ang / 1.3)
        g.tint(BR, smoothstep(ang, 1.11, 1.16) * (np.hypot(g.v[:, 0], g.v[:, 1]) > R * .86))
        m.add(g.use('metal').aim(o, e, FRONT), 'upper' + sfx)
        if i == 0:
            m.add(bolts(o + e * R * .82 * cos(.86), e, R * sin(.86), 12, .030, BR, .2), 'upper' + sfx)
            m.add(turned([(0, .0), (.17 * U, .0), (.18 * U, .03 * U), (.15 * U, .055 * U), (.11 * U, .06 * U), (.10 * U, .04 * U), (0, .04 * U)], 28, BR).aim(o + e * R * .80, e, FRONT), 'upper' + sfx)
            m.jewel((o + e * (R * .80 + .035 * U), e, None), .070, EYE, BR, bone='upper' + sfx)
m.shell(lambda c: lo((c.up - .38) * 29, (1.02 - c.up) * 29, c.arm + 1.5), .045, lambda c: LE(.55 + .45 * cos(c.up * 46)), None, mat='skin', relax=1, lift=lambda c: .032 * cos(c.up * 46) + .03)      # rolled leather sleeves

# ---------------------------------------------------------------- gauntlets: a cylinder on the forearm, the fist on a ram
GN = {}
for q_, sfx in SIDES:
    E, W_ = m.P['elbow'] * [q_, 1, 1], m.P['wrist'] * [q_, 1, 1]
    LF = np.linalg.norm(W_ - E) / U
    d = unit(W_ - E)
    dor = -m.grip[q_][2]; dor = unit(dor - d * (dor @ d))                # the back of the hand
    lat = np.cross(d, dor) * q_                                          # towards the thumb side
    G_ = lambda l, x=0.0, y=0.0: E + (d * l + lat * x + dor * y) * U
    b = 'fore' + sfx
    pf = [(0, .10), (.24, .10), (.33, .13), (.37, .20), (.40, .34), (.455, .46), (.47, .60), (.47, LF + .14), (.455, LF + .18), (.30, LF + .20), (0, LF + .20)]
    g = lathe([(a_ * U, z_ * U) for a_, z_ in pf], 40, 1, 60)
    g.col[:, :3] = CU(.15 + .75 * (g.v[:, 2] / U) / (LF + .2))
    m.add(g.use('metal').aim(E, d, dor), b)
    for z, w_, r_, c_ in ((.40, .05, .455, BR), (LF - .32, .045, .500, I1), (LF + .06, .075, .515, BR)):
        m.add(turned([((r_ - .06) * U, -w_ * U), (r_ * U, -w_ * U * .92), ((r_ + .008) * U, 0), (r_ * U, w_ * U * .92), ((r_ - .06) * U, w_ * U)], 40, c_).aim(G_(z), d, dor), b)
    a = np.arange(16) * 2 * pi / 16
    N_ = [lat * cos(t) + dor * sin(t) for t in a]
    m.add(studs([G_(LF + .06) + n * .518 * U for n in N_], N_, .026, C0), b)
    m.add(turned([(.440 * U, 0), (.478 * U, .012 * U), (.478 * U, .070 * U), (.440 * U, .082 * U)], 40, EYE).use('glow:' + EYE).aim(G_(LF - .19), d, dor), b)      # the fire shows between two bands
    for t in a:
        n = lat * cos(t + .2) + dor * sin(t + .2)
        m.add(rod(np.array([G_(LF - .21) + n * .485 * U, G_(LF - .09) + n * .485 * U]), .022 * U, 7, 1).paint(I1).use('metal'), b)
    for k, (z, h_) in enumerate(((.56, .52), (LF - .48 + .30, .44))):    # two little chimneys, leaning back
        dd = unit(dor * 1.0 - d * .55 + lat * 0)
        o = G_(z, 0, .40)
        h2 = h_
        g = turned([(.105 * U, .0), (.100 * U, .04 * U), (.080 * U, .08 * U), (.075 * U, (h2 - .16) * U), (.120 * U, (h2 - .03) * U), (.125 * U, h2 * U), (.100 * U, (h2 + .004) * U), (.066 * U, (h2 - .10) * U), (0, (h2 - .11) * U)], 24, C1)
        g.tint(INK, (np.hypot(g.v[:, 0], g.v[:, 1]) < .098 * U) * (g.v[:, 2] > (h2 - .12) * U) * .92)
        m.add(g.aim(o, dd, d), b)
        m.add(turned([(.070 * U, -.022 * U), (.095 * U, -.018 * U), (.095 * U, .018 * U), (.070 * U, .022 * U)], 22, BR).aim(o + dd * (h2 - .18) * U, dd, d), b)
        GN[q_, k] = o + dd * h2 * U
    m.add(turned([(0, 0), (.14 * U, 0), (.15 * U, .03 * U), (.12 * U, .05 * U), (0, .055 * U)], 26, BR).aim(G_(.70, .46, 0), lat, d), b)                             # a small red wheel on the thumb side
    m.add(ring(.10 * U, .020 * U, 24, 8, sharp=180).paint('#c8301e').use('bone').aim(G_(.70, .57, 0), lat, d), b)
    m.add(rod(np.array([G_(.70, .50, 0), G_(.70, .585, 0)]), .022 * U, 8, 1).paint(BR).use('metal'), b)
    for t in (0, pi / 2):
        x_ = d * cos(t) + dor * sin(t)
        m.add(rod(np.array([G_(.70, .57, 0) - x_ * .10 * U, G_(.70, .57, 0) + x_ * .10 * U]), .013 * U, 6, 1).paint('#c8301e').use('bone'), b)
    # the ram: three polished rods and the fist
    rb = m.bone('ram' + sfx, G_(LF + .20), G_(LF + .50), b)
    for t in (pi / 2, pi / 2 + 2 * pi / 3, pi / 2 - 2 * pi / 3):
        x, y = .22 * cos(t), .22 * sin(t)
        m.add(rod(np.array([G_(LF - .55, x, y), G_(LF + .46, x, y)]), .062 * U, 12, 1).paint(ST).use('metal'), rb)
    m.add(turned([(0, -.02 * U), (.13 * U, -.02 * U), (.13 * U, .24 * U), (0, .24 * U)], 20, BR).aim(G_(LF + .22), d, dor), rb)
    H = LF + .72                                                         # middle of the fist
    m.add(turned([(0, -.34 * U), (.40 * U, -.34 * U), (.44 * U, -.31 * U), (.44 * U, -.23 * U), (.38 * U, -.20 * U), (0, -.20 * U)], 36, I1).aim(G_(H), d, dor), rb)
    g = block((.86 * U, .62 * U, .56 * U), (.94, .9), .10 * U, 3).paint(I1).use('metal')      # core: x = lat, y = -dor, z = d
    M_ = np.stack([lat, -dor, d])
    fl = np.linalg.det(M_) < 0

    def seat(g):
        g.v = g.v @ M_ + G_(H)
        if fl:
            g.f = [z[::-1] for z in g.f]
        return g
    m.add(seat(g), rb)
    for i in range(4):                                                   # four thick fingers folded over the front
        x = (-.33 + .22 * i) * U
        P = np.array([(x, -.30 * U, -.10 * U), (x, -.345 * U, .14 * U), (x, -.25 * U, .335 * U), (x, -.02 * U, .385 * U), (x, .20 * U, .32 * U), (x, .30 * U, .10 * U)])
        g = tube(P, [.100 * U, .112 * U, .116 * U, .112 * U, .108 * U, .095 * U], 12, 3, sharp=180)
        g.col[:, :3] = CU(.95 - (g.v[:, 1] / U + .45) * 1.0)
        m.add(seat(g.use('metal')), rb)
        g = lathe([(.092 * U, -.03 * U), (.100 * U, .0), (.080 * U, .045 * U), (.04 * U, .072 * U), (0, .078 * U)], 18, 1, 180).paint(BR).use('metal')
        m.add(seat(g.aim((x, -.335 * U, .315 * U), (0, -.55, .83), (1, 0, 0))), rb)
    P = np.array([(.40 * U, -.10 * U, -.16 * U), (.52 * U, .06 * U, -.02 * U), (.50 * U, .22 * U, .16 * U), (.34 * U, .36 * U, .26 * U), (.12 * U, .40 * U, .25 * U)])      # the thumb closes over them
    g = tube(P, [.10 * U, .12 * U, .12 * U, .112 * U, .095 * U], 12, 4, sharp=180); g.col[:, :3] = CU(.62 - g.v[:, 1] / U * .5)
    m.add(seat(g.use('metal')), rb)
    g = plate([(-.40 * U, -.27 * U), (.40 * U, -.27 * U), (.43 * U, .02 * U), (.36 * U, .19 * U), (-.36 * U, .19 * U), (-.43 * U, .02 * U)], .06 * U, .085 * U, 5, 4, 180)      # a riveted plate over the back of the hand
    g.col[:, :3] = CU(.45 - g.v[:, 1] / U * 3)
    g.move(0, -.345 * U, -.03 * U)
    m.add(seat(g.use('metal')), rb)
    m.add(seat(gearring(.125 * U, .06 * U, 12, .026 * U, .05 * U).paint(BR).use('metal').aim((0, -.468 * U, -.06 * U), (0, -1, 0), (0, 0, 1))), rb)
    m.jewel((G_(H - .06, 0, .475), dor, None), .052, EYE, BR, bone=rb)
    GN[q_, 'fist'], GN[q_, 'd'], GN[q_, 'L'] = G_(H + .42), d, (H + .42) * U

# ---------------------------------------------------------------- hoses from the boiler to the gauntlets
for q_, sfx in SIDES:
    E, S = m.P['elbow'] * [q_, 1, 1], m.P['shoulder'] * [q_, 1, 1]
    P = np.array([bo + A(q_ * .30, .04, .92) * U, bo + A(q_ * .62, .16, 1.00) * U, S + A(q_ * .28, .56, .02) * U, S * .45 + E * .55 + A(q_ * .16, .46, 0) * U, E + A(q_ * .06, .42, .02) * U, E + unit(m.P['wrist'] * [q_, 1, 1] - E) * .28 * U + A(0, .33, 0) * U])
    f = spline(P, 8)
    g = tube(P, .075 * U, 12, 8, sharp=180)
    n = len(f)
    t = np.array([np.argmin(np.linalg.norm(f - v, axis=1)) / (n - 1) for v in g.v])
    rib = np.repeat(np.arange(len(g.v) // 12 + 1), 12)[:len(g.v)]
    g.col[:, :3] = LE(.25 + .6 * (rib % 2))
    c_ = 1 - smoothstep(t, .28, .52); fo_ = smoothstep(t, .66, .90)
    g.w = ('map', {'chest': c_, 'upper' + sfx: np.clip(1 - c_ - fo_, 0, 1), 'fore' + sfx: fo_}, 0)
    m.add(g.use('skin'))
    m.add(turned([(.07 * U, -.05 * U), (.110 * U, -.04 * U), (.110 * U, .04 * U), (.07 * U, .05 * U)], 22, BR).aim(P[0] + unit(P[1] - P[0]) * .06 * U, P[1] - P[0], UP), 'chest')
    m.add(turned([(.07 * U, -.06 * U), (.112 * U, -.05 * U), (.112 * U, .05 * U), (.07 * U, .06 * U)], 22, BR).aim(P[-1], P[-1] - P[-2], UP), 'fore' + sfx)

# ---------------------------------------------------------------- belt, apron, boilerplate on the hips
m.skirt(100, 1.65, .52, gap=2.3, pleats=6, col=('#2c1512', L1), inside='#5a2219', trim=BR, off=.06, deep=.045, nb=12, seg=70)
m.panel(0, 99.5, 2.55, 1.02, ('#2c1512', L1), trim=BR, off=.15, tip=.25, inside='#5a2219', mat='skin', thick=.035, prefix='ap')
p0, p1 = (np.array(m.bones['ap0b'][k]) for k in (0, 1))                  # her mark on the apron: a cog with a clenched piston in it
dn_ = unit(p1 - p0); nr = unit(np.cross(A(1, 0, 0), dn_)); nr = nr if nr[1] < 0 else -nr
o = p0 + (p1 - p0) * .42 + nr * .035 * U
m.add(gearring(.27 * U, .19 * U, 14, .05 * U, .03 * U).paint(BR).use('metal').aim(o, nr, UP), 'ap0b')
for g in (rod(np.array([o + dn_ * .12 * U, o - dn_ * .02 * U]), .035 * U, 10, 1), rod(np.array([o - dn_ * .02 * U - A(.09, 0, 0) * U, o - dn_ * .02 * U + A(.09, 0, 0) * U]), .040 * U, 10, 1),
          rod(np.array([o - dn_ * .09 * U - A(.09, 0, 0) * U, o - dn_ * .09 * U + A(.09, 0, 0) * U]), .040 * U, 10, 1)):
    m.add(g.paint(BR).use('metal'), 'ap0b')
m.belt(100.5, .17, .085, I1, trim=BR, tilt=0, thick=.045, mat='metal')
f_ = m.torso(np.zeros(1), 100.4, np.array([.16 * U]))[0]
m.add(turned([(0, -.03 * U), (.165 * U, -.03 * U), (.180 * U, .0), (.165 * U, .035 * U), (.13 * U, .045 * U), (.12 * U, .03 * U), (0, .03 * U)], 32, BR).aim(f_, FRONT, UP), 'hips')
m.add(gearring(.085 * U, .04 * U, 10, .022 * U, .04 * U).paint(C1).use('metal').aim(f_ + FRONT * .045 * U, FRONT, UP), 'hips')
m.jewel((f_ + FRONT * .05 * U, FRONT, None), .036, EYE, BR, bone='hips')
for aa in (-.95, .95, -1.62, 1.62, -2.35, 2.35):                         # two rows of riveted plates each
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    for k in (1, 0):
        o = m.torso(np.array([aa]), 99.0, np.array([(.15 - .035 * k) * U]))[0] - UP * .36 * k * U + r_ * .13 * k * U
        dd = unit(-UP + r_ * .36); nr = unit(r_ + UP * .36); xx = np.cross(dd, nr)
        g = plate([(-.27 * U, 0), (.27 * U, 0), (.30 * U, -.40 * U), (.22 * U, -.50 * U), (-.22 * U, -.50 * U), (-.30 * U, -.40 * U)], .045 * U, .06 * U, 4, 1, 60)
        g.col[:, :3] = CU(.30 + 1.0 * (g.v[:, 2] / U + .5))
        rim = np.maximum(np.abs(g.v[:, 0]) / (.28 * U), np.abs(g.v[:, 2] + .25 * U) / (.25 * U))
        g.tint(BR, smoothstep(rim, .90, .95))
        M_ = np.stack([xx, -nr, -dd])
        if np.linalg.det(M_) < 0:
            M_ = np.stack([-xx, -nr, -dd])
        g.v = g.v @ M_ + o
        m.add(g.use('metal'), b)
        if k == 0:
            m.add(studs([o + dd * z_ * U + xx * x_ * U + nr * .055 * U for x_, z_ in ((-.17, .10), (.17, .10), (-.17, .38), (.17, .38))], [nr] * 4, .026), b)

# ---------------------------------------------------------------- legs
m.shell(lambda c: lo((c.th - .06) * 40, (.98 - c.th) * 40, c.leg + 3), .030, lambda c: LE(.95 - .5 * c.th), None, mat='skin', lift=lambda c: .035 * sin(pi * np.clip(c.th, 0, 1)))
m.shell(lambda c: lo((c.th - .30) * 40, (.82 - c.th) * 40, c.leg + 3, 6.5 - c.y + 0 * c.x), .085, lambda c: CU(1.1 - c.th), BR, mat='metal', trim_r=.014, relax=10)
m.shell(lambda c: lo((c.sh - .10) * 37, (.92 - c.sh) * 37, c.leg), .070, lambda c: CU(1.0 - c.sh), BR, mat='metal', trim_r=.014, lift=lambda c: .07 * smoothstep(c.sh, .55, .95), relax=8)
an_, toe_ = m.P['ankle'], m.P['toe']
fo = unit((toe_ - an_) * [1, 1, 0]); fs = np.cross(UP, fo); FL = np.linalg.norm((toe_ - an_)[:2])
B_ = lambda x, y, z: an_ * [1, 1, 0] + fo * x * FL + fs * y * U + UP * z * U
m.add(tube([an_ + UP * .32 * U, an_ + UP * .08 * U, B_(.02, 0, .16)], [.165 * U, .175 * U, .18 * U], 22, 3, sharp=180).paint(L0).use('skin'), bones=['shin.L', 'foot.L'], power=6, mirror=True)
g = tube([B_(-.34, 0, .17), B_(.08, 0, .20), B_(.55, 0, .17), B_(1.0, 0, .14), B_(1.20, 0, .12)], [(.14 * U, .12 * U), (.19 * U, .17 * U), (.19 * U, .15 * U), (.17 * U, .08 * U), (.10 * U, .05 * U)], 22, 4, sharp=180)
g.v[:, 2] = np.maximum(g.v[:, 2], .05 * U); g.col[:, :3] = LE(.7)
m.add(g.use('skin'), 'foot.L', mirror=True)
t = np.linspace(0, 2 * pi, 30, endpoint=False)
sx = .46 + .90 * cos(t); sw = .245 * np.abs(sin(t)) ** .65 * np.sign(sin(t))
lay = lambda k, z: np.array([B_(.46 + (x - .46) * k, y * k, z) for x, y in zip(sx, sw)])
m.add(_stitch([lay(.94, .0), lay(1.0, .014), lay(1.0, .075), lay(.95, .092)], True, 180).paint(I1).use('metal'), 'foot.L', mirror=True)
for k, (x0, x1, w0, h0) in enumerate(((.78, 1.30, .225, .225), (.40, .86, .220, .260), (.0, .48, .215, .33))):      # iron toe cap, copper lames
    rows = []
    for q in np.linspace(0, 1, 6):
        h_ = h0 * (1 - .20 * q) * (1 if k else (1 - .62 * q ** 3)); w_ = w0 * (1 if k else (1 - .34 * q ** 3))
        a = np.linspace(-1.45, 1.45, 15)
        rows.append(an_ * [1, 1, 0] + fo * (x0 + (x1 - x0) * q) * FL + np.outer(sin(a) * w_ * U, fs) + np.outer((.07 + np.maximum(cos(a), 0) ** .7 * h_) * U, UP))
    g = loft(rows, sharp=180).solidify(.03 * U)
    g.col[:, :3] = CU(.4 + .2 * k) if k else IR(.95)
    m.add(g.use('metal'), 'foot.L', mirror=True)
    m.add(cord(rows[0], UP, .014 * U, 1, False, None, BR), 'foot.L', mirror=True)
for q_, sfx in SIDES:
    o = m.limb('shin' + sfx, np.array([.02]), np.array([0.]), np.array([.07 * U]))[0]
    m.add(lathe([(.24 * U, -.12 * U), (.265 * U, -.05 * U), (.225 * U, .06 * U), (.13 * U, .12 * U), (0, .135 * U)], 32, 2, 180).scale(1, 1.12, 1).paint(C1).use('metal').aim(o, FRONT, UP), 'shin' + sfx)
    t = np.linspace(0, 2 * pi, 36, endpoint=False)
    m.add(cord(np.stack([.266 * U * cos(t), .298 * U * sin(t), 0 * t - .05 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), .018 * U, 1, True, None, BR).aim(o, FRONT, UP), 'shin' + sfx)
    m.add(bolts(o, FRONT, .175 * U, 6, .026, BR, .5, .085 * U), 'shin' + sfx)
    m.jewel((o + FRONT * .125 * U, FRONT, None), .060, EYE, BR, bone='shin' + sfx)
    for z in (.36, .70):
        P = m.limb('shin' + sfx, np.full(5, z), np.linspace(-1.1, 1.1, 5), np.full(5, (.056 if z < .5 else .088) * U))
        c = m.limb('shin' + sfx, np.full(5, z), np.linspace(-1.1, 1.1, 5), np.zeros(5)).mean(0)
        m.add(studs(P, [unit((p - c) * [1, 1, .1] + FRONT * .02) for p in P], .026), 'shin' + sfx)

# ---------------------------------------------------------------- effects: steam, hot light, broken ground
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


W0_, W1_, W2_ = '#fffaf0', '#ffd08a', '#ff5a24'
def hoops(R, w, waves=0, amp=.0, n=72, cols=(W2_, W1_, W0_), al=1.0, h=0.0):
    """A ring of light in the XY plane with a bright middle; waves make it tremble like a struck spring."""
    n = max(n, waves * 6)
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rr = R * (1 + amp * sin(a * waves))
    v, c = [], []
    for k, col_, al_ in ((-1, cols[0], 0), (-.45, cols[1], .9), (0, cols[2], 1), (.45, cols[1], .9), (1, cols[0], 0)):
        q = rr + w * k
        v.append(np.stack([q * cos(a), q * sin(a), 0 * a + h], 1)); c.append(np.tile(np.append(rgb(col_), al_ * al), (n, 1)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def cloud(r0=.17, lobes=16, seed=.6, top='#d8d2cc', low='#66757e'):
    """A rolling ring of dust in one piece, about the origin on the ground, radius 1, with even round lobes."""
    nu, nv = lobes * 6, 8
    t = np.arange(nu) * 2 * pi / nu
    r_ = r0 * (1 + .28 * np.abs(cos(t * lobes / 2)) ** .6 + .20 * sin(5 * t + seed))
    u = np.radians(np.linspace(-12, 192, nv))
    q = 1 + np.outer(r_, cos(u)) * 1.3
    v = np.stack([q * cos(t)[:, None], q * sin(t)[:, None], np.maximum(.012, np.outer(r_, sin(u)) * 1.15)], -1).reshape(-1, 3)
    g = Geo(v, [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + j + 1, i * nv + j + 1) for i in range(nu) for j in range(nv - 1)], mat='fx', sharp=180)
    if g.normals()[:, 2].sum() < 0:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = mix(low, top, smoothstep(v[:, 2], 0, r0 * 1.4) * .6 + .4 * smoothstep(g.normals() @ unit((-.35, -.25, .9)), -.2, .8))
    return g


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


FY = -1.22                                                              # how far the punch carries her


def box(base, left, right, lp=(.9, .4, -.7), rp=(-.9, .5, -.7), dy=0.0, dx=0.0):
    """The two wrists of a boxing pose, given as if she stood at home; dy, dx carry the whole figure."""
    m.place(base, 'arm.L', left, lp); m.place(base, 'arm.R', right, rp)
    h = dict(base['hips']); l_ = h.get('loc', (0, 0, 0)); h['loc'] = (l_[0] + dx, l_[1] + dy, l_[2]); base['hips'] = h
    base['_ik'] = {k: ((t[0][0] + dx, t[0][1] + dy, t[0][2]), t[1]) for k, t in base['_ik'].items()}
    return base


CROSS = box(m.fight(1, .62, 1.45, -22, 20), (.52, -.02, 1.30), (-.08, -1.30, 1.60), lp=(.9, .6, -.5), rp=(-.9, .1, -.4), dy=FY)
RL_ = .46                                                              # stroke of the ram
END = np.array(m._D(CROSS, 'fore.R') @ Vector(GN[-1, 'fist'] + GN[-1, 'd'] * RL_)) + A(0, -.04, 0)      # where the second fist lands
for k in range(8):                                                      # puffs of steam: they leave whatever stack the clip names
    fxb(f'fx_st{k}', (0, 0, 0))
    g = []
    for p, r in (((.0, .0, .05), .10), ((-.09 + .05 * (k % 2), .05, .20), .145), ((.09, -.05, .33), .18)):
        q = ball(r, 14, 7)
        q.col[:, :3] = mix('#6a5a63', '#ddd3cd', smoothstep(q.normals() @ unit((-.35, -.25, .9)), -.75, .55))
        q.mat = 'fx'; g.append(q.move(*p))
    g = many(g); g.sharp = 180
    m.add(g, f'fx_st{k}')
for k in range(3):                                                      # rolling rings of steam round the punch
    fxb(f'fx_sm{k}', END)
    m.add(cloud(.13, 14, k * 1.3).aim(END, (0, 1, 0), UP), f'fx_sm{k}')
fxb('fx_jab', END)
m.add(cloud(.13, 12, 2.2).aim(END, (0, 1, 0), UP), 'fx_jab')
for k in range(2):
    fxb(f'fx_ring{k}', END)
    m.add(hoops(1.0, .10 - .03 * k).aim(END, (0, 1, .12), UP), f'fx_ring{k}')
fxb('fx_star', END)
g = []
for i in range(16):
    t = 2 * pi * i / 16 + .1
    d = A(cos(t), .28 * (i % 3) - .30, sin(t)) * (.75 if i % 2 else 1.25)
    n = unit(np.cross(d, A(.1, 1, .2))) * .070
    n2 = unit(np.cross(d, n)) * .070
    for q in (n, n2):
        g.append(Geo(np.array([d * .20, d * .42 + q, d, d * .42 - q]), [(0, 1, 2, 3)], np.array([[*rgb(W0_), 1], [*rgb(W1_), 1], [*rgb(W2_), .6], [*rgb(W1_), 1]]), mat='fx', sharp=180))
g.append(ball(.16, 16, 9).paint(W0_).use('fx'))
m.add(many(g).move(*END), 'fx_star')
fxb('fx_line', END, (0, 1, 0), 1.0)                                      # the push of air behind the fist
g = []
for i in range(10):
    t = 2 * pi * i / 10; r_ = .30 + .10 * (i % 3)
    p = A(r_ * cos(t), .15 + .1 * (i % 2), r_ * sin(t)); L_ = 1.2 + .35 * (i % 3)
    for n in (A(.032, 0, 0), A(0, 0, .032)):
        g.append(Geo(np.array([p, p + A(0, L_ * .3, 0) + n, p + A(0, L_, 0), p + A(0, L_ * .3, 0) - n]), [(0, 1, 2, 3)], np.array([[*rgb(W0_), 1], [*rgb(W1_), .9], [*rgb(W2_), 0], [*rgb(W1_), .9]]), mat='fx', sharp=180))
m.add(many(g).move(*END), 'fx_line')
FT = A(*CROSS['_ik']['leg.L'][0][:2], 0) + A(0, -.10, 0)                                                   # where the front boot stamps
fxb('fx_dust', FT)
m.add(cloud(.13, 16, .3, '#d6c4ae', '#7a6250').move(*FT), 'fx_dust')
fxb('fx_slab', FT)
g = []
for i in range(9):
    t = 2 * pi * i / 9 + .2
    d = A(cos(t), sin(t), 0)
    s_ = .20 + .06 * (i % 3)
    b_ = block((s_ * 1.25, s_ * .8, s_ * 1.5), (.62, .7), .022, 2).paint('#b99a7e')
    b_.grad('#7d5f4a', '#d9bd9f', 'z')
    g.append(b_.aim(d * (.62 + .07 * (i % 2)) + UP * .04, unit(d * .75 + UP), d))
g = many(g); g.surf = ('smooth', 1.0, 1.0); g.v[:, 2] = np.maximum(g.v[:, 2], .004)
m.add(g.move(*FT).use('bone'), 'fx_slab')

# the hatch: a bolted ring, two sliding leaves and a wheel
HC_, HR = A(0, -1.42, 1.36), 1.02
sec = [(-.115, -.05), (-.115, .05), (-.07, .085), (.05, .085), (.10, .045), (.10, -.045), (.05, -.07), (-.07, -.07)]
HA = (HC_, FRONT, UP)
fxb('fx_frame', HC_, UP, .5)
g = ring(HR, seg=56, section=sec, sharp=50); g.paint(C1)
if np.sum(g.normals() * (g.v - g.v * [HR / 1.0, HR / 1.0, 0] / np.linalg.norm(g.v[:, :2], axis=1, keepdims=True))) < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.use('metal').aim(*HA), 'fx_frame')
m.add(ring(HR + .075, .022, 56, 8, sharp=180).paint(BR).use('metal').aim(HC_ + FRONT * .06, FRONT, UP), 'fx_frame')
m.add(ring(HR - .10, .016, 56, 8, sharp=180).paint(BR).use('metal').aim(HC_ + FRONT * .075, FRONT, UP), 'fx_frame')
for sd in (1, -1):
    t = np.arange(18) * 2 * pi / 18
    m.add(studs([HC_ + A(cos(q) * HR, 0, sin(q) * HR) + FRONT * sd * (.082 if sd > 0 else .068) for q in t], [FRONT * sd] * 18, .085, BR if sd > 0 else I1), 'fx_frame')
for q_, sfx in SIDES:
    n_ = fxb('fx_leaf' + sfx, HC_, UP, .5)
    rr = np.array([.0, .18, .40, .62, .80, .90, .93])
    tt = np.linspace(-pi / 2, pi / 2, 19)
    rows = []
    for side_ in (1, -1):
        for r_ in rr:
            y = (.075 * (1 - (r_ / .93) ** 2) + .022) * side_ if r_ < .93 else .012 * side_
            rows.append(np.stack([q_ * (.012 + r_ * cos(tt)), np.full(19, -y), r_ * sin(tt)], 1))
    v = np.concatenate(rows); n = 19; k = len(rr)
    f = [(a_ * n + c_, a_ * n + c_ + 1, (a_ + 1) * n + c_ + 1, (a_ + 1) * n + c_) for a_ in range(k - 1) for c_ in range(n - 1)]
    f += [tuple(x + k * n for x in z[::-1]) for z in f]
    f += [((k - 1) * n + c_, (k - 1) * n + c_ + 1, (2 * k - 1) * n + c_ + 1, (2 * k - 1) * n + c_) for c_ in range(n - 1)]
    for e_ in (0, n - 1):
        f += [(a_ * n + e_, (a_ + 1) * n + e_, (k + a_ + 1) * n + e_, (k + a_) * n + e_) for a_ in range(k - 1)]
    g = Geo(v, f, sharp=50)
    if np.sum(g.normals()[:k * n, 1]) > 0:
        g.f = [z[::-1] for z in g.f[:2 * (k - 1) * (n - 1)]] + g.f[2 * (k - 1) * (n - 1):]
    rad = np.linalg.norm(g.v[:, [0, 2]], axis=1)
    g.col[:, :3] = CU(.25 + .55 * (g.v[:, 2] + 1) / 2 + .12 * (rad / .9))
    m.add(g.use('metal').move(*HC_), n_)
    for z in (-.46, 0, .46):                                             # ribs with rivets
        x1 = math.sqrt(.88 ** 2 - z * z)
        for sd in (1, -1):
            y0 = lambda x: HC_[1] - sd * (.075 * (1 - (x * x + z * z) / .93 ** 2) + .030)
            P = np.array([(q_ * x, y0(x), HC_[2] + z) for x in np.linspace(.05, x1, 6)])
            m.add(sweep(P, FRONT * sd, .055, .016, 0, 10).paint(BR if z else I1).use('metal'), n_)
            m.add(studs([p + FRONT * sd * .014 for p in P[1::2]], [FRONT * sd] * 3, .055, I1 if z else BR), n_)
    for sd in (1, -1):                                                   # the seam glows
        P = np.array([(q_ * .010, HC_[1] - sd * (.075 * (1 - (z / .93) ** 2) + .026), HC_[2] + z) for z in np.linspace(-.90, .90, 15)])
        m.add(tube(P, .012, 6, 1, sharp=180).paint(W1_).use('glow:' + EYE), n_)
fxb('fx_wheel', HC_, UP, .5)
wo = HC_ + FRONT * .20
g = [ring(.27, .034, 36, 10, sharp=180).aim(wo, FRONT, UP)]
for k in range(5):
    t = 2 * pi * k / 5
    g.append(rod(np.array([wo - FRONT * .02, wo + A(cos(t), 0, sin(t)) * .26]), .022, 8, 1))
m.add(many(g).paint('#c8301e').use('bone'), 'fx_wheel')
m.add(turned([(0, .02), (.12, .02), (.13, .10), (.09, .16), (.075, .235), (.045, .26), (0, .265)], 26, BR).aim(HC_, FRONT, UP), 'fx_wheel')
fxb('fx_clash', HC_ + FRONT * .22)
m.add(many([star(1.25, 7, .13, W0_, W1_), hoops(.62, .06), hoops(.95, .05)]).aim(HC_ + FRONT * .30, FRONT, UP), 'fx_clash')


# ---------------------------------------------------------------- posture and moves
READY = box(m.fight(1, .20, .96, 32, 6), (.44, -.66, 1.42), (-.60, -.26, 1.18))
m.stance(READY)
BREATH = box(m.fight(1, .245, .96, 34, 8), (.45, -.68, 1.385), (-.61, -.28, 1.14))
SRC = {0: ('fore.L', GN[1, 0]), 1: ('fore.L', GN[1, 1]), 2: ('fore.R', GN[-1, 0]), 3: ('fore.R', GN[-1, 1]), 4: ('chest', STACK[0]), 5: ('chest', STACK[1])}


def steam(a, f, k, src, t0, dur, size=1.0, drift=(0, .10, .75)):
    """Puff k leaves the stack src at frame t0, swells, rises and shrinks away."""
    if not t0 < f < t0 + dur:
        return
    t = (f - t0) / dur
    s_ = float(smoothstep(t, 0, .35) * (1 - smoothstep(t, .5, 1))) * size
    b_, p = SRC[src]
    a.put(f'fx_st{k}', a.at(b_, p) + Vector(drift) * (t ** .8) * size, quat((0, 0, 60 * t + 40 * k)), max(s_, .001))


def works(a, f, ramL=None, ramR=None, needle=None, valve=None):
    for q_, sfx, t in ((1, '.L', ramL), (-1, '.R', ramR)):
        x = curve(f, t) if t else 0.0
        a._set('ram' + sfx, None, Vector(GN[q_, 'd']) * x)
    a._set('needle', Quaternion(Vector(nn), math.radians(curve(f, needle) if needle else 0)))
    a._set('valve', Quaternion(Vector(vn), math.radians(curve(f, valve) if valve else 0)))


def idle(a, f):
    w = lambda n_, p=0: math.sin(2 * pi * (n_ * f / 90 + p))
    works(a, f)
    a._set('needle', Quaternion(Vector(nn), math.radians(-9 * (1 - math.cos(2 * pi * f / 90)) - 3 * (w(6)))))
    for q_, sfx in SIDES:
        a._set('ram' + sfx, None, Vector(GN[q_, 'd']) * .018 * (1 - math.cos(2 * pi * 2 * f / 90 + (0 if q_ > 0 else 0))))
    for k, (src, t0) in enumerate(((4, 4), (5, 34), (4, 62))):
        steam(a, f, k, src, t0, 26, .85)
    for k, (src, t0) in enumerate(((0, 18), (3, 50))):
        steam(a, f, 3 + k, src, t0, 22, .50)


m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 30, 74), idle, loop=True, step=3)

ATT, HIT, JB = 70, 31, 20
COIL = box(m.fight(1, .46, 1.05, 52, 10, (0, .35)), (.30, -.62, 1.55), (-.72, .52, 1.42), rp=(-.8, .8, .1))
LOAD = box(m.fight(1, .52, 1.08, 58, 12, (0, .40)), (.32, -.60, 1.56), (-.74, .58, 1.44), rp=(-.8, .8, .1))
JAB = box(m.fight(1, .42, 1.18, 24, 12), (.16, -1.08, 1.66), (-.62, .10, 1.42), lp=(.9, .2, -.5), rp=(-.9, .6, -.2), dy=-.42)
PULL = box(m.fight(1, .50, 1.25, 50, 12), (.40, -.58, 1.52), (-.74, .42, 1.46), rp=(-.8, .8, .0), dy=-.62)
HOLD = box(m.fight(1, .66, 1.45, -26, 21), (.54, .02, 1.27), (-.07, -1.32, 1.58), lp=(.9, .6, -.5), rp=(-.9, .1, -.4), dy=FY - .04)
BACK = box(m.fight(1, .38, 1.10, 14, 10), (.46, -.46, 1.42), (-.46, -.62, 1.36), dy=-.55)
K = m.blink({}, HIT + 1, shut=.45)
off = lambda p: tuple(A(*p) - END)
show(K, 'fx_jab', (JB, .15, off((.12, -2.05, 1.66)), (0, 0, 0)), (JB + 5, .48, off((.12, -1.95, 1.66)), (0, 40, 0)), (JB + 10, 0, off((.12, -1.8, 1.7)), (0, 70, 0)))
for k in range(3):
    y = END + A(0, .16 + .36 * k, 0)
    show(K, f'fx_sm{k}', (HIT + k, .18, tuple(y - END), (0, 0, 0)), (HIT + 6 + k, .62 - .11 * k, tuple(y - END + A(0, .12, 0)), (0, 35, 0)), (HIT + 12 + k, .70 - .11 * k, tuple(y - END + A(0, .2, 0)), (0, 55, 0)), (HIT + 18 + k, 0, tuple(y - END + A(0, .22, .05)), (0, 70, 0)))
show(K, 'fx_ring0', (HIT, .2), (HIT + 4, 1.0), (HIT + 9, 1.55), (HIT + 12, 0))
show(K, 'fx_ring1', (HIT + 3, .2), (HIT + 9, 1.1), (HIT + 14, 1.4), (HIT + 17, 0))
show(K, 'fx_star', (HIT - 1, .25, (0, 0, 0), (0, 0, 0)), (HIT + 1, 1.2, (0, 0, 0), (0, 10, 0)), (HIT + 4, .95, (0, 0, 0), (0, 22, 0)), (HIT + 10, 0, (0, 0, 0), (0, 40, 0)))
show(K, 'fx_line', (HIT - 2, (.8, .4, .8), (0, .3, 0)), (HIT + 1, (1, 1, 1), (0, 0, 0)), (HIT + 6, (.5, 1.1, .5), (0, 0, 0)), (HIT + 9, 0))
show(K, 'fx_dust', (HIT - 3, .2), (HIT + 3, .85, (0, 0, 0), (0, 0, 12)), (HIT + 9, 1.05), (HIT + 15, 0, (0, 0, -.05)))
show(K, 'fx_slab', (HIT - 2, (.7, .1, .7), (0, 0, 0)), (HIT + 1, (1, 1.12, 1), (0, 0, 0)), (HIT + 14, (1, 1, 1), (0, 0, 0)), (HIT + 22, (.95, .05, .95), (0, 0, 0)))


def att(a, f):
    shake = 6 * math.sin(f * 2.7) * float(smoothstep(f, 6, 14)) * (f < HIT)
    works(a, f, {0: 0, 8: -.05, JB - 2: -.10, JB + 1: .30, JB + 4: .28, JB + 9: 0, ATT: 0}, {0: 0, 10: -.10, HIT - 2: -.16, HIT: RL_, HIT + 11: RL_ * .96, HIT + 20: 0, ATT: 0},
          {0: 0, 14: -168, HIT: -180, HIT + 5: -60, HIT + 14: 14, HIT + 24: 0, ATT: 0}, {0: 0, 4: 0, 16: 260, HIT: 560, HIT + 16: 720, ATT: 720})
    if shake:
        q = a.P['needle'][0]
        a._set('needle', Quaternion(Vector(nn), math.radians(shake)) @ q)
    for k, (src, t0, d_, s_) in enumerate(((4, 5, 20, 1.2), (5, 8, 20, 1.2), (0, JB, 16, .9), (1, JB + 1, 16, .8), (2, HIT, 20, 1.15), (3, HIT + 1, 20, 1.05), (4, HIT + 2, 24, 1.4), (5, HIT + 4, 24, 1.3))):
        steam(a, f, k, src, t0, d_, s_)


m.play('attack', ATT, {10: COIL, 15: LOAD, JB: JAB, JB + 3: JAB, 26: PULL, HIT: CROSS, HIT + 11: HOLD, 55: BACK}, K, att, hit=HIT)

DEF, GA, GB, BL = 66, 14, 48, 31
XX = dict(lp=(1, .1, -.8), rp=(-1, .1, -.8))
GUARD = box(m.fight(1, .50, 1.05, 14, 8, (0, .25)), (.10, -.66, 1.66), (-.10, -.46, 1.64), **XX)
SHOCK = box(m.fight(1, .66, 1.08, 14, 4, (0, .55)), (.09, -.50, 1.58), (-.09, -.31, 1.56), **XX)


def dfn(a, f):
    works(a, f, {0: 0, 9: -.10, GB: -.10, DEF: 0}, {0: 0, 9: -.10, GB: -.10, DEF: 0}, {0: 0, 12: -70, BL: -70, BL + 3: -165, BL + 16: -60, DEF: 0}, {0: 0, 6: 0, 20: -360, BL: -360, 60: 0, DEF: 0})
    for k, (src, t0, d_, s_) in enumerate(((4, 3, 20, 1.0), (5, 5, 20, 1.0), (0, 10, 17, .8), (2, 12, 17, .8), (1, BL, 18, .95), (3, BL + 1, 18, .95), (4, BL + 2, 22, 1.2), (5, BL + 4, 22, 1.2))):
        steam(a, f, k, src, t0, d_, s_)


K = m.blink({}, BL, 58, shut=.35)
PU = (0, .12, 0)
show(K, 'fx_frame', (5, .3, (0, 0, 0), (0, -40, 0)), (11, 1.06, (0, 0, 0), (0, 0, 0)), (14, 1.0), (BL - 1, 1.0, (0, 0, 0)), (BL + 2, .97, PU), (BL + 9, 1.0, (0, .02, 0)), (GB, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 4, 1.05), (GB + 9, 0, (0, 0, 0), (0, 30, 0)))
for q_, sfx in SIDES:
    show(K, 'fx_leaf' + sfx, (8, (.25, .6, .6), (q_ * .60, 0, 0)), (13, (.75, .9, .9), (q_ * .34, 0, 0)), (17, (1.0, 1, 1), (0, 0, 0)), (BL - 1, 1.0, (0, 0, 0)), (BL + 2, .97, PU), (BL + 9, 1.0, (0, .02, 0)), (GB - 4, 1.0, (0, 0, 0)),
         (GB + 1, (.75, .9, .9), (q_ * .34, 0, 0)), (GB + 6, 0, (q_ * .60, 0, 0)))
show(K, 'fx_wheel', (13, .2, (0, 0, 0), (0, 0, 0)), (18, 1.08, (0, 0, 0), (0, 90, 0)), (26, 1.0, (0, 0, 0), (0, 230, 0)), (BL - 1, 1.0, (0, 0, 0), (0, 240, 0)), (BL + 2, .98, PU, (0, 240, 0)), (GB - 8, 1.0, (0, 0, 0), (0, 240, 0)), (GB - 2, 1.0, (0, 0, 0), (0, 120, 0)), (GB + 3, 0, (0, 0, 0), (0, 60, 0)))
show(K, 'fx_clash', (BL - 1, .2, (0, 0, 0), (0, 0, 0)), (BL + 1, 1.1, (0, .06, 0), (0, 10, 0)), (BL + 4, 1.0, (0, .12, 0), (0, 20, 0)), (BL + 10, 0, (0, .1, 0), (0, 35, 0)))
m.play('defend', DEF, {10: GUARD, BL - 1: GUARD, BL + 3: SHOCK, BL + 13: GUARD, GB: GUARD}, K, dfn, guard=(GA, GB))

# the entrance: down on one fist while the pressure climbs, then she stands and strikes her gauntlets together
KNEEL = box(m.fight(1, 2.02, .60, 20, 34, (0, .10)), (.44, -.62, .70), (-.20, -.66, .37), lp=(1, .3, .1), rp=(-1, .5, .3))
PRESS = box(m.fight(1, 2.08, .60, 20, 38, (0, .10)), (.44, -.61, .67), (-.20, -.66, .36), lp=(1, .3, .1), rp=(-1, .5, .3))
OPEN = box(m.fight(1, .30, 1.02, 12, -4), (.86, -.26, 1.52), (-.86, -.20, 1.52), lp=(.5, .6, -.8), rp=(-.5, .6, -.8))
MEET = box(m.fight(1, .42, 1.02, 8, 12), (.42, -.58, 1.50), (-.42, -.58, 1.50), lp=(1, .5, .1), rp=(-1, .5, .1))
OFF_ = box(m.fight(1, .24, .98, 24, 2), (.60, -.60, 1.50), (-.64, -.40, 1.38))
K = m.blink({}, 6, shut=.15)
CL = tuple(A(0, -.62, 1.56) - END)
SM = 35
show(K, 'fx_star', (SM - 1, .15, CL, (0, 0, 0)), (SM + 1, .72, CL, (0, 12, 0)), (SM + 4, .55, CL, (0, 24, 0)), (SM + 8, 0, CL, (0, 40, 0)))
show(K, 'fx_ring0', (SM, .15, CL), (SM + 4, .62, CL), (SM + 8, .95, CL), (SM + 11, 0, CL))
show(K, 'fx_dust', (13, .2, tuple(A(0, 0, 0) - FT)), (20, .85, tuple(A(0, 0, 0) - FT), (0, 0, 12)), (26, 1.05, tuple(A(0, 0, 0) - FT)), (32, 0, tuple(A(0, 0, -.05) - FT)))


def wake(a, f):
    works(a, f, {0: -.10, 26: -.12, SM: .10, SM + 5: -.06, SM + 12: 0, 60: 0}, {0: .16, 14: .16, 23: -.12, SM: .10, SM + 5: -.06, SM + 12: 0, 60: 0},
          {0: 0, 3: 0, 16: -120, 30: -176, SM + 2: -150, SM + 14: 12, 60: 0}, {0: 0, 3: 0, 18: 300, SM: 600, SM + 14: 720, 60: 720})
    for k, (src, t0, d_, s_) in enumerate(((4, 9, 20, 1.2), (5, 12, 20, 1.2), (0, 20, 16, .8), (2, 21, 16, .8), (1, SM, 18, 1.0), (3, SM + 1, 18, 1.0), (4, SM + 1, 23, 1.4), (5, SM + 3, 20, 1.3))):
        steam(a, f, k, src, t0, d_, s_)


m.play('summon', 60, {0: KNEEL, 8: PRESS, 14: PRESS, 28: OPEN, SM: MEET, SM + 3: MEET, 47: OFF_, 60: READY}, K, wake)

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if 'end' in args:
        print('blow at', END)
    elif args and args[0].endswith('.png'):
        clip, *fr = args[1:] or ['']
        v = (('body', 25, 5), ('body', 155, 10), ('head', 25, 3), ('body', 90, 5), ('chest', 20, 4), ('foot.L', 30, 10))
        m.preview(args[0], [('body', 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=35, yaw=56, pitch=0, zoom=1.12, shift=(-.13, .055)), ao=0 if '--draft' in sys.argv else .5)

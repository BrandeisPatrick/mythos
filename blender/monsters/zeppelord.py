"""Zeppelord, Admiral of the Copper Sky: an admiral sealed in polished copper and brass. A wide bicorne on a closed helmet with a swept metal
moustache and one lens for an eye, huge fringed shoulders, a braided coat and a long cape. A boiler on his back carries a small rigid airship above
his shoulders like wings; his telescope is a cannon.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('zeppelord', 'Zeppelord, Admiral of the Copper Sky', H=3.05, build=dict(mix=1.0, wide=1.03, legs=1.09, jaw=.5, heads=7.7, arm=1.0), deck='Clockwork',
          attribute='WIND', type='Warrior', level=7, atk=2700, defense=2500, accent='#ffb06a', range='ranged',
          lore='He was given command of the sky on the condition that he never land. In two hundred years he has touched the ground once, to accept its surrender.')
U = m.U
C0, C1, C2, C3 = '#4f1d0e', '#a94c25', '#e08650', '#ffc79c'            # copper, dark to light
B0, B1, B2 = '#6d4210', '#d39a35', '#ffe3a0'                            # brass
IV, IV2 = '#fff4e2', '#cdb693'
INK, TEAL = '#16232a', '#7dfff0'
LIN = '#24100c'                                                         # the lining of coat and cape
COAT = ('#2f120b', '#7d3519')                                           # the cloth: dark burnt copper, so that the plates shine
ST0, ST1, ST2 = '#8d8a86', '#d9d2c6', '#ffffff'                         # pale steel of the moustache

m.hands(left=60, right=140)
m.suit(INK, lines=False)

# ================================================================ helmet: closed brass, moustache plate, monocle, bicorne
F = m.helm((C0, C1, C2), eye=TEAL, slant=.34, visor=lambda c: ramp([(0, C0), (.6, C1), (1, C2)], (c.z - 139) / 12), brow_=(B1, B2), mat='metal', crest=False, holes=False, muzzle=.045)
HC = m.HC
hp = lambda x, y, z: HC + A(x, y, z) * U


def swoop(P, nrm, w, t, cols, bone, rim=GOLD, mat='metal', cup=-.15, sides=18, rimw=.13):
    """A smooth curved blade of plate through points in metres, light towards its end, with a gold rim."""
    P = spline(np.asarray(P, float), 7)
    k = np.linspace(0, 1, len(P))
    pr = np.minimum(1, .45 + 1.9 * k) * np.sqrt(np.clip(1 - np.maximum((k - .55) / .45, 0) ** 2.4, .0025, 1))
    g = sweep(P, nrm, w / 2 * pr, np.maximum(t / 2 * np.minimum(1, .3 + pr), .002), cup, sides, 0)
    tone(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])], cols[0], rim, rimw)
    m.add(g.use(mat), bone)


for q in (1, -1):
    # the moustache: two long steel blades a side, swept out past the jaw
    for j, (L, w, dz) in enumerate(((1.0, .098, 0), (.70, .080, -.062))):
        P = [hp(q * .012, -.560, -.235 + dz * .5), hp(q * .17 * L, -.560, -.262 + dz), hp(q * .36 * L, -.480, -.268 + dz), hp(q * .54 * L, -.330, -.215 + dz), hp(q * .68 * L, -.150, -.110 + dz)]
        swoop(P, A(q * .15, -1, .35), w * U, .045 * U, (ST0, ST1, ST2), 'head', None, 'metal', -.10, 14, .10)
    # side whiskers: swept plates along the jaw
    for j, (z0, L, w, up1) in enumerate(((.05, .62, .17, .42), (-.09, .56, .16, .16))):
        o = hp(q * .425 * (1 - .12 * j), -.10 + .03 * j, z0)
        d = unit(A(q * .42, .95, up1))
        m.add(tone(petal(o, d, A(q, -.35, .1), L * U, w * U, -20, bud(12, .8, .50, .45), .030 * U, -.24, 14, 26, .010), [(0, ST0), (.5, ST1), (1, ST2)], ST0, None).use('metal'), 'head')
    # ear valve: a bolted disc
    o, n = hp(q * .452, .00, .00), A(q, -.05, .05)
    m.add(lathe([(0, .10 * U), (.05 * U, .10 * U), (.065 * U, .075 * U), (.12 * U, .07 * U), (.150 * U, .045 * U), (.155 * U, 0)], 26, 1, 180).aim(o, n, UP).paint(B1).use('metal'), 'head')
    for i in range(6):
        a = 2 * pi * i / 6
        m.add(ball(.014 * U, 8, 6).move(.105 * U * cos(a), .105 * U * sin(a), .078 * U).aim(o, n, UP).paint(B2).use('metal'), 'head')
# nose guard
swoop([hp(0, -.545, .10), hp(0, -.575, -.02), hp(0, -.605, -.14), hp(0, -.590, -.215)], FRONT, .105 * U, .06 * U, (B1, B1, B2), 'head', None)
# monocle over his left eye, with its chain
p = F.spot(4.6, 152.7)
o, n = p[0] + p[1] * .080 * U, unit(p[1] + FRONT * .8)
m.add(lathe([(.118 * U, -.05 * U), (.142 * U, -.03 * U), (.146 * U, .02 * U), (.128 * U, .042 * U), (.108 * U, .032 * U), (.104 * U, -.02 * U)], 32, 2, 180).aim(o, n, UP).paint(GOLD).use('metal'), 'head')
m.add(lathe([(.110 * U, -.012 * U), (.06 * U, .010 * U), (0, .018 * U)], 28, 2, 180).aim(o, n, UP).paint('#062a2c').use('gem'), 'head')
sl = np.linspace(-1, 1, 11)
m.add(sweep(np.stack([sl * .088, sl * .034, .026 + 0 * sl], 1) * U, A(0, 0, 1), .026 * U * np.sqrt(np.clip(1 - sl ** 2, .004, 1)), .006 * U, 0, 10).aim(o, n, UP).paint(TEAL).use('glow:' + TEAL), 'head')
m.add(ring(.070 * U, .0065 * U, 28, 5, sharp=180).move(0, 0, .018 * U).aim(o, n, UP).paint('#2bd0c4').use('glow:' + TEAL), 'head')
P = spline(np.array([o + A(.10, 0, -.10) * U, o + A(.18, .06, -.26) * U, o + A(.21, .18, -.40) * U, hp(.43, -.02, -.14)]), 10)
m.add(cord(P, FRONT, .013 * U, 1, False, None, GOLD), 'head')

# the bicorne: a soft crown between two tall curved flaps, worn from side to side
HZ = .27                                                                  # where the brim sits
WX = 1.14


def flap(sg, high, lean, cols, off=0.0, n=45):
    """Front (sg -1) or back (+1) flap of the hat, one closed sheet. u across, v up."""
    u, v = np.linspace(-1, 1, n), np.linspace(0, 1, 8)
    base = HZ - .19 * np.abs(u) ** 2.2 + .02
    top = HZ + high * (1 - np.abs(u) ** 2.3) ** .8 - .15 * np.abs(u) ** 2.2 + .05
    yy = .545 * np.sqrt(np.clip(1 - (.965 * u) ** 2, 0, 1)) ** 1.15

    def pt(k, o):
        z = base + (top - base) * k
        y = sg * (yy + lean * k * (1 - np.abs(u) ** 2) + off + o * .8)
        return np.stack([u * WX * (1 - .03 * k), y + .02, z], 1) * U + HC
    t = .022
    rows = [pt(k, t) for k in v] + [pt(1.015, 0)] + [pt(k, -t) for k in v[::-1]] + [pt(-.01, 0)]
    G = np.array(rows)
    r, c = G.shape[:2]
    idx = np.arange(r * c).reshape(r, c)
    f = [(idx[i, j], idx[i, j + 1], idx[(i + 1) % r, j + 1], idx[(i + 1) % r, j]) for i in range(r) for j in range(c - 1)]
    g = Geo(G.reshape(-1, 3), f, sharp=180)
    vol = sum(np.dot(g.v[q[0]] - HC, np.cross(g.v[q[1]] - HC, g.v[q[2]] - HC)) for q in f[: (len(v) - 1) * (c - 1)])
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    k = np.repeat(np.concatenate([v, [1], v[::-1], [0]]), c)
    outer = np.repeat(np.arange(r) <= len(v), c)
    g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], .15 + .85 * k)
    g.tint(C0, (~outer) * .8)
    m.add(g.use('cloth'), 'head')
    N = np.tile(A(0, sg, .25), (c, 1))
    m.add(cord(pt(1.0, 0), N, .030 * U, 1, False, None, GOLD, 10), 'head')
    m.add(cord(pt(.80, t)[4:-4], N[4:-4], .011 * U, 1, False, None, GOLD), 'head')
    m.add(cord(pt(.0, t * .5), N, .018 * U, 1, False, None, GOLD, 8), 'head')
    return pt


front = flap(-1, .66, .10, COAT)
back = flap(1, .80, .02, COAT)
k = np.linspace(-1, 1, 25)                                                # the crown inside
P = np.stack([k * WX * .97, 0 * k + .02, HZ + .17 * (1 - k ** 2) - .13 * np.abs(k) ** 2.2], 1) * U + HC
m.add(sweep(P, UP, .47 * U * np.maximum(1 - np.abs(k) ** 2.4, .0025) ** .5, .27 * U * np.maximum(1 - np.abs(k) ** 2.2, .003) ** .6, 0, 20).paint(COAT[0]).use('cloth'), 'head')
# cockade: a gear with a lit stone, a gold loop below it, a plume of steam-white locks behind
cc = hp(0, -.655, HZ + .38)
cn = unit(A(0, -1, .12))


def gear(R, n=12, h=.05, tooth=.16, hole=.0):
    """A round-toothed wheel about +Z, front at +h."""
    a = np.linspace(0, 2 * pi, n * 4, endpoint=False) + pi / (n * 4)
    r = R * (1 + tooth * np.clip(1.6 * cos(a * n), -1, 1) * .5)
    rows = [np.stack([r * s_ * cos(a), r * s_ * sin(a), np.full(len(a), z)], 1) for s_, z in ((1.0, -h), (1.0, h * .7), (.94, h), (.66, h), (.60, h * .5))]
    return rings(rows, True)


m.add(gear(.235 * U, 12, .035 * U).aim(cc, cn, UP).paint(B1).use('metal'), 'head')
m.jewel((cc + cn * .03 * U, cn, None), .080, TEAL, rays=0, bone='head')
for q in (1, -1):
    for j in range(2):                                                    # gold wings spread from the cockade
        P = [cc + A(q * .20, .02, -.02 - .09 * j) * U, cc + A(q * .42, .055, .06 - .11 * j) * U, cc + A(q * (.66 - .1 * j), .14, .06 - .12 * j) * U, cc + A(q * (.84 - .16 * j), .24, -.03 - .13 * j) * U]
        swoop(P, FRONT + UP * .1, .115 * U, .04 * U, (B0, B1, B2), 'head', None)
kn = hp(0, .30, HZ + .56)
m._tail('plume', [kn, kn + A(.02, .22, .34) * U, kn + A(.04, .62, .30) * U, kn + A(.02, .92, -.12) * U, kn + A(.05, 1.05, -.62) * U], .17 * U, ('#c9a88a', '#fff1dc', '#ffffff'), 5, 6)
m.gorget((C0, C1), 2, high=140.4, wide=1.04, point=2.2, mat='metal')

# ================================================================ body: breastplate, coat, gauge, medals, sash
m.shell(lambda c: lo(c.z - 96, 131.5 - c.z - .10 * np.maximum(c.ax - 9, 0) ** 1.3, c.trunk + 1), .022, lambda c: ramp([(0, C0), (.7, C1), (1, C2)], (c.z - 96) / 34), GOLD, mat='metal')
# coat front: two broad lapels that open over the breastplate
m.shell(lambda c: lo(c.z - 97, 133 - c.z - .12 * np.maximum(c.ax - 9, 0) ** 1.3, c.trunk + 1.5, c.ax - 4.4 - .155 * np.maximum(c.z - 104, 0) + 60 * (c.y > 1)), .052, lambda c: ramp([(0, COAT[0]), (1, COAT[1])], (c.z - 95) / 36), GOLD, mat='cloth')
for q in (1, -1):
    for i in range(4):                                                    # frogging: gold bars with round buttons
        z = 103.5 + 5.6 * i
        x0 = 4.4 + .155 * max(z - 104, 0) + 1.6
        m.draw([(q * x0, z), (q * (x0 + 2.2), z + .7), (q * (x0 + 5.2), z + 1.0)], off=.068, r=.014, taper=False)
        s_ = m.spot(q * (x0 + .2), z)
        if s_:
            m.stick(ball((.036 * U, .036 * U, .024 * U), 14, 8).move(0, 0, .08 * U).paint(B2).use('metal'), s_)
# the gauge on his breast: dial, glass, needle, light
s_ = m.spot(0, 119.5)
o, n = s_[0] + s_[1] * .05 * U, unit(s_[1] + A(0, 0, .1))
m.bone('needle', o + n * .055 * U, o + n * .055 * U + UP * .1 * U, 'chest')
m.add(lathe([(0, -.04 * U), (.20 * U, -.04 * U), (.225 * U, 0), (.215 * U, .05 * U), (.185 * U, .055 * U), (.175 * U, .02 * U)], 36, 2, 180).aim(o, n, UP).paint(GOLD).use('metal'), 'chest')
m.add(lathe([(.182 * U, .030 * U), (0, .036 * U)], 32, 1, 180).aim(o, n, UP).paint(IV).use('bone'), 'chest')
for i in range(9):
    a = math.radians(-120 + 30 * i)
    m.add(ball((.010 * U, .024 * U, .006 * U), 8, 5).move(0, .145 * U, .038 * U).rot(0, 0, -math.degrees(a)).aim(o, n, UP).paint('#d8432a' if i > 6 else INK).use('bone'), 'chest')
m.add(sweep(np.array([(0, -.03, .050), (0, .05, .050), (0, .125, .050)]) * U, A(0, 0, 1), A(.018, .014, .003) * U, .006 * U, 0, 10).aim(o, n, UP).paint('#d8432a').use('bone'), 'needle')
m.add(ball(.020 * U, 12, 8).move(0, 0, .050 * U).aim(o, n, UP).paint(B1).use('metal'), 'chest')
# medals on his left breast
for i in range(3):
    s_ = m.spot(9.0 + 2.3 * i, 121.5 - .9 * i)
    if s_:
        c_, n = s_[0] + s_[1] * .085 * U, unit(s_[1] + FRONT * .6)
        m.add(plate([(-.030 * U, .0), (.030 * U, .0), (.030 * U, .085 * U), (-.030 * U, .085 * U)], .014 * U, .004 * U, 3, 1, 180).aim(c_, UP, n).paint((TEAL, IV, '#d8432a')[i]).use('cloth'), 'chest')
        m.add((gear(.048 * U, 8, .010 * U, .3) if i != 1 else ball((.046 * U, .046 * U, .012 * U), 18, 8)).aim(c_ - UP * .045 * U, n, UP).paint(GOLD).use('metal'), 'chest')
# aiguillette: three braided cords from the right shoulder to the gauge
for j, d in enumerate((0, 1.7, 3.4)):
    m.draw([(-13.6, 130 - .3 * j), (-11.5, 123.5 - d), (-7.0, 120.0 - d * 1.25), (-3.6, 121.0 - d * .7)], off=.090 + .006 * j, r=.017, taper=False)
m.belt(100.5, .15, .075, INK, tilt=0, thick=.045)
b_ = m.torso(np.zeros(1), 100.5, np.array([.135 * U]))[0]
m.add(gear(.150 * U, 14, .028 * U, .14).aim(b_, FRONT, UP).paint(B1).use('metal'), 'hips')
m.jewel((b_ + FRONT * .022 * U, FRONT, None), .066, TEAL, bone='hips')

# ================================================================ coat tails, tabard plates, cape
m.skirt(101, 3.55, .95, gap=1.15, pleats=8, col=COAT, inside=LIN, off=.075, deep=.05, nb=12, seg=90,
        hem=lambda a: .84 + .16 * float(smoothstep(abs(a), .6, 1.9)), pattern=lambda a, k: float(.0))
for i, (aa, L, W_) in enumerate(((-.98, .74, .52), (.98, .74, .52), (-1.75, .86, .56), (1.75, .86, .56))):      # hip plates with a rolled rim
    o = m.torso(np.array([aa]), 102, np.array([.135 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    m.add(tone(petal(o, -UP + r_ * .30, r_, L * U, W_ * U, 4, bud(14, .15, .72, .50), .036 * U, -.22, 18, 12, .012), [(0, C0), (.5, C1), (1, C2)], C0, GOLD, .11).use('metal'), b)
    m.add(ball(.034 * U, 14, 8).move(*(o - UP * .13 * U + r_ * .085 * U)).paint(B2).use('metal'), b)
m.panel(0, 99.5, 2.25, .66, (C0, C1), inside=LIN, off=.12, tip=.35)
PN = m._sk[-1][0] + '0'
o = np.array(m.bones[PN][0]) * .45 + np.array(m.bones[PN][1]) * .55 + FRONT * .035 * U
m.add(gear(.150 * U, 12, .020 * U, .14).aim(o, FRONT, UP).paint(B1).use('metal'), PN)
m.jewel((o + FRONT * .008 * U, FRONT, None), .050, TEAL, bone=PN)


def sign(u, q):
    """The sign of the fleet on the cape: an anchor in a ring, below the ship."""
    x, z = u * 1.35, (q - .66) * 3.4
    d = np.hypot(x, z)
    ring_ = abs(d - .70) - .085                                           # plain and bold: the cloth has few points to carry it
    stock = max(abs(x) - .075, abs(z) - .42)
    bar = max(abs(z + .22) - .06, abs(x) - .23)
    hook = abs(np.hypot(x, z - .06) - .34) - .075 if z > .10 else 9
    return float(smoothstep(min(ring_, stock, bar, hook), .055, -.050))


m.cape(COAT, 5.15, 1.30, 1.10, 5, GOLD, 131, inside=LIN, off=.36, pattern=sign)

# ================================================================ limbs
m.shell(lambda c: lo((c.up - .30) * 29, (.94 - c.up) * 29, c.arm + 1.5), .034, lambda c: ramp([(0, COAT[1]), (1, COAT[0])], c.up), None, mat='cloth')
m.shell(lambda c: lo((c.fo + .02) * 24, (.62 - c.fo) * 24, c.arm + 1), .036, lambda c: ramp([(0, COAT[1]), (1, COAT[0])], c.fo), None, mat='cloth')
m.shell(lambda c: lo((c.fo - .40) * 24 , (1.02 - c.fo) * 24, c.arm), .050, lambda c: ramp([(0, C2), (1, C0)], (c.fo - .4) / .6), GOLD, mat='metal', lift=lambda c: .11 * smoothstep(c.fo, .74, .38), double=True, trim_r=.014)
for q in (1, -1):                                                         # elbow and knee cops
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('fore' + n_, np.array([.02]), np.array([pi]), np.array([.03 * U]))[0]
    m.add(lathe([(0, .11 * U), (.09 * U, .095 * U), (.155 * U, .045 * U), (.175 * U, -.02 * U), (.16 * U, -.04 * U)], 32, 2, 180).aim(o, unit(o - m.P['elbow'] * [q, 1, 1]), UP).grad(C0, C2, 'z').use('metal'), 'fore' + n_)
m.shell(lambda c: lo((c.th - .22) * 40, (.93 - c.th) * 40, c.leg + 3), .030, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], c.th), GOLD, mat='metal')
m.shoes('#2a1a14', '#120c0a', heel=.12, shaft=None, trim=GOLD)
m.shell(lambda c: lo((c.sh - .18) * 37, c.leg, (1.02 - c.sh) * 37), .030, '#2a1a14', None, mat='skin')
m.shell(lambda c: lo((c.sh - .02) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.90 - c.sh) * 37, c.leg), .052, lambda c: ramp([(0, C2), (1, C0)], c.sh), GOLD, mat='metal', double=True)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.02]), np.array([0.]), np.array([.06 * U]))[0]
    m.add(lathe([(0, .10 * U), (.10 * U, .085 * U), (.165 * U, .035 * U), (.185 * U, -.03 * U), (.17 * U, -.05 * U)], 36, 2, 180).aim(o, FRONT + UP * .12, UP).grad(C1, C3, 'z').use('metal'), 'shin' + n_)
    m.add(gear(.085 * U, 10, .02 * U).aim(o + FRONT * .10 * U, FRONT + UP * .12, UP).paint(B1).use('metal'), 'shin' + n_)

# ================================================================ shoulders: great domes, a gear on top, a fringe of brass
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    sh_ = m.P['shoulder'] * [q, 1, 1]
    m.bone('pad' + n_, sh_, sh_ + A(q * .3, 0, 0) * U, 'chest')
    n0 = len(m.parts)
    m.pauldron(q, .70, (C0, C2), 3, GOLD, None, 'metal', .74)
    c = m.P['shoulder'] * [q, 1, 1]
    e = unit(A(q * .62, 0, .80))
    top = c + A(q * .02, 0, -.10) * U + e * .70 * U * .74
    m.add(gear(.22 * U, 12, .032 * U).aim(top, e, FRONT).paint(B1).use('metal'), 'upper' + n_)
    m.jewel((top + e * .03 * U, e, None), .078, TEAL, bone='upper' + n_)
    a = np.linspace(-.52 * pi, .52 * pi, 15)                              # the fringe hangs from the outer rim of the widest dome
    for i, x in enumerate(a):
        rr = .70 * sin(1.22) * U * .985
        ex, ey = unit(np.cross(A(0, 1, 0), e)) * q, A(0, 1, 0)
        p0 = c + A(q * .02, 0, -.10) * U + e * .70 * .74 * cos(1.22) * U + (ex * cos(x) + ey * sin(x)) * rr
        out_ = unit((ex * cos(x) + ey * sin(x)) * [1, 1, 0])
        L = (.30 + .05 * cos(x)) * U
        m.add(rod(np.array([p0, p0 + out_ * .03 * U - UP * L * .5, p0 + out_ * .02 * U - UP * L]), [.026 * U, .034 * U, .038 * U], 8, 2).grad(B0, B2, 'z').use('metal'), 'upper' + n_)

    for p_ in m.parts[n0:]:
        p_.w = ('rigid', ['pad' + n_], 0)

# ================================================================ the boiler on his back and the airship it carries
yb = m.torso(pi, 118)[1]
BK = A(0, yb + .30 * U, m.torso(pi, 121)[2])
m.add(lathe([(0, -.44 * U), (.20 * U, -.43 * U), (.27 * U, -.33 * U), (.285 * U, 0), (.27 * U, .33 * U), (.20 * U, .43 * U), (0, .44 * U)], 32, 2, 180).move(*BK).grad(C0, C2, 'z').use('metal'), 'chest')
for z in (-.30, 0, .30):
    m.add(ring(.288 * U, .022 * U, 32, 6, sharp=180).move(*(BK + UP * z * U)).paint(GOLD).use('metal'), 'chest')
SH = A(0, yb + 1.42 * U, m.H + .50 * U)                                    # the middle of the ship
m.bone('ship', SH, SH + UP * .5 * U, 'chest')
for q in (1, -1):                                                         # two bent arms hold it from below
    P = np.array([BK + A(q * .20, .02, .28) * U, BK + A(q * .52, .34, .62) * U, SH + A(q * .70, -.30, -.95) * U, SH + A(q * .62, -.02, -.60) * U])
    m.add(rod(P, [.060 * U, .052 * U, .046 * U, .050 * U], 10, 6).paint(B1).use('metal'), 'chest')
    m.add(ball(.085 * U, 14, 9).move(*P[-1]).paint(GOLD).use('metal'), 'chest')
    P = np.array([BK + A(q * .17, .10, .40) * U, BK + A(q * .20, .16, .75) * U, BK + A(q * .34, .20, .98) * U])      # chimneys
    m.add(rod(P, [.075 * U, .070 * U, .085 * U], 14, 4).grad(C0, C2, 'z').use('metal'), 'chest')
    m.add(ring(.088 * U, .018 * U, 28, 8, sharp=180).aim(P[-1], unit(P[-1] - P[-2]), FRONT).paint(GOLD).use('metal'), 'chest')
SL, SR = 2.45 * U, .54 * U                                                # half length and radius


def hull(x, a, o=0.0):
    """Point of the envelope: x -1..1 along it (to his left), a round it (0 = up, pi/2 = back)."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float))
    r = SR * np.clip(1 - np.abs(x) ** 2.5, 0, 1) ** .62 + o
    return SH + np.stack([x * SL, r * sin(a), r * cos(a)], -1)


xx, aa = np.sin(np.linspace(-pi / 2, pi / 2, 31))[1:-1], np.linspace(0, 2 * pi, 48, endpoint=False)
g = rings([hull(-1, np.zeros(1))] + [hull(x, aa) for x in xx] + [hull(1, np.zeros(1))])
k = np.concatenate([[0], np.tile(aa, len(xx)), [0]])
g.col[:, :3] = np.where((np.round(k / (pi / 4)).astype(int) % 2 == 0)[:, None], mix(C1, C2, .35), rgb(C1))
g.tint(C3, .35 * smoothstep(cos(k), .55, 1))
m.add(g.use('metal'), 'ship')
for i in range(8):                                                        # ribs along the hull, hoops round it
    x = np.sin(np.linspace(-1.42, 1.42, 24))
    a = 2 * pi * (i + .5) / 8
    m.add(cord(hull(x, a, .002), np.tile(A(0, sin(a), cos(a)), (24, 1)), .016 * U, 1, False, None, GOLD, 5), 'ship')
for x, r in ((-.70, .026), (0, .032), (.70, .026)):
    P = hull(np.full(36, x), np.linspace(0, 2 * pi, 36, endpoint=False), .004)
    m.add(cord(P, P - (SH + A(x * SL, 0, 0)), r * U, 1, True, None, GOLD, 8), 'ship')
for q in (1, -1):                                                         # nose caps and fins
    x = np.linspace(.86, 1, 5)
    g = rings([hull(np.full(28, q * v), np.linspace(0, 2 * pi, 28, endpoint=False), .016 * U) for v in x[:-1]] + [hull(q, np.zeros(1)) + A(q * .03 * U, 0, 0)])
    g.f = g.f if ((g.normals() * (g.v - SH)).sum() > 0) else [f[::-1] for f in g.f]
    m.add(g.paint(GOLD).use('metal'), 'ship')
    m.add(ball(.055 * U, 16, 10).move(*(SH + A(q * (SL + .05 * U), 0, 0))).paint(B2).use('metal'), 'ship')
    for a in (0, pi / 2, -pi / 2):                                        # three swept fins at each end, like feathers of a wing
        r_ = A(0, sin(a), cos(a))
        for j in range(2):
            o = hull(np.array(q * (.64 + .15 * j)), np.array(a))
            m.add(tone(petal(o - r_ * .06 * U, unit(A(q * .95, 0, 0) + r_ * (.62 - .10 * j)), np.cross(r_, A(1, 0, 0)) * q, (.86 - .14 * j) * U, .36 * U, 0, bud(11, .55, .55, .50), .034 * U, 0, 12, 0, .0), [(0, C0), (.5, C1), (1, C2)], C1, GOLD, .13).use('metal'), 'ship')
# gondola with lit windows, two propellers
GO = SH - UP * (SR + .10 * U)
g = sweep(np.stack([np.linspace(-.62, .62, 15), 0 * np.linspace(0, 1, 15), -.02 * np.ones(15)], 1) * U + GO, UP, .155 * U * np.sqrt(np.clip(1 - np.linspace(-1, 1, 15) ** 4, .003, 1)), .135 * U * np.sqrt(np.clip(1 - np.linspace(-1, 1, 15) ** 4, .003, 1)), 0, 18, 0, True, .7)
m.add(g.paint(C1).grad(C0, C2, 'z').use('metal'), 'ship')
for sy in (1, -1):
    for i in range(3):
        o = GO + A((-.30 + .30 * i), sy * .152, .01) * U
        m.add(ball((.062 * U, .016 * U, .062 * U), 14, 6).move(*o).paint('#ffd98a').use('glow:#ffd070'), 'ship')
        m.add(ring(.066 * U, .013 * U, 20, 5, sharp=180).aim(o, A(0, sy, 0), UP).paint(GOLD).use('metal'), 'ship')
for q, nm in ((1, 'prop.L'), (-1, 'prop.R')):
    o = SH + A(q * 1.22, .0, -.80) * U
    m.bone(nm, o + A(0, .16 * U, 0), o + A(0, .30 * U, 0), 'ship')
    m.add(rod(np.array([hull(np.array(q * .40), np.array(pi)), o + A(0, 0, .12 * U)]), .036 * U, 12, 2).paint(B1).use('metal'), 'ship')
    m.add(tube([o - A(0, .20 * U, 0), o, o + A(0, .16 * U, 0)], [.06 * U, .105 * U, .075 * U], 24, 5).paint(C1).use('metal'), 'ship')
    m.add(ball(.052 * U, 14, 10).move(*(o + A(0, .20 * U, 0))).paint(GOLD).use('metal'), nm)
    for i in range(3):
        b = 2 * pi * i / 3
        d = A(sin(b), 0, cos(b))
        m.add(petal(o + A(0, .19 * U, 0), d, unit(A(0, 1, 0) + np.cross(d, A(0, 1, 0)) * .5), .34 * U, .125 * U, 0, bud(12, .1, .4, .65), .020 * U, 0, 12).paint(B2).use('metal'), nm)
# the sign of the fleet on both flanks: a gear with an anchor
for a in (.36 * pi, -.36 * pi):
    n = A(0, sin(a), cos(a))
    o = hull(np.array(0.), np.array(a), .035 * U)
    up_ = unit(UP - n * n[2])
    sd = np.cross(up_, n)
    m.add(gear(.36 * U, 14, .035 * U, .13).aim(o, n, up_).paint(B1).use('metal'), 'ship')
    m.add(lathe([(0, .055 * U), (.24 * U, .046 * U), (.25 * U, .01 * U)], 30, 1, 180).aim(o, n, up_).paint(IV).use('bone'), 'ship')
    q_ = o + n * .062 * U
    for P in ([q_ + up_ * .16 * U, q_ - up_ * .15 * U], [q_ + up_ * .07 * U - sd * .09 * U, q_ + up_ * .07 * U + sd * .09 * U],
              [q_ + (sd * cos(b) + up_ * sin(b)) * .155 * U for b in np.linspace(pi * 1.06, pi * 1.94, 9)]):
        m.add(cord(np.array(P) if len(P) > 2 else np.linspace(P[0], P[1], 6), n, .024 * U, .7, False, None, C0, 8), 'ship')
    m.add(ring(.036 * U, .014 * U, 18, 6, sharp=180).aim(q_ + up_ * .185 * U, n, up_).paint(C0).use('metal'), 'ship')

# ================================================================ the telescope cannon, built along the grip
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
T = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
turned = lambda pr, res=3: lathe([(r * U, z * U) for r, z in pr], 30, res, 180).aim(g_, ax, pn)
OUT1, OUT2 = 1.02, .98                                                    # how far the two inner tubes slide
m.bone('tel1', T(0, 0, .85), T(0, 0, 1.6), 'hand.R'); m.bone('tel2', T(0, 0, 1.75), T(0, 0, 2.6), 'tel1')
m.bone('muzzle', T(0, 0, 3.70), T(0, 0, 4.0), 'tel2')
hr = lambda g, b='hand.R', c=None, mat='metal': m.add((g.paint(c) if c else g).use(mat), b)
hr(rod(np.array([T(0, 0, -.30), T(0, 0, .26)]), .046 * U), c='#2a1a14', mat='skin')
h = np.linspace(0, 1, 60)
hr(cord(g_ + np.outer(.052 * U * cos(h * 38), side) + np.outer(.052 * U * sin(h * 38), pn) + np.outer((-.26 + .48 * h) * U, ax), np.outer(cos(h * 38), side) + np.outer(sin(h * 38), pn), .009 * U, 1, False, None, GOLD))
hr(turned([(0, -.62), (.10, -.61), (.155, -.55), (.165, -.46), (.13, -.40), (.09, -.36), (.07, -.30)]), c=B1)      # eyepiece
hr(turned([(.12, -.622), (.06, -.632), (0, -.635)], 1), c='#bffff6', mat='glow:' + TEAL)
hr(turned([(.07, .24), (.16, .27), (.215, .33), (.235, .42), (.235, 1.52), (.255, 1.56), (.265, 1.62), (.25, 1.68), (.20, 1.70)], 2).grad(C1, C2, side))
for z, r in ((.40, .250), (.62, .244), (1.30, .244), (1.62, .272)):
    hr(turned([(r - .03, z - .045), (r, z - .035), (r + .012, z), (r, z + .035), (r - .03, z + .045)], 2), c=GOLD)
for i in range(3):                                                        # three carved plates on the big tube
    a = 2 * pi * i / 3 + .4
    P = [g_ + ax * (.70 + .52 * q) * U + (side * cos(a + .55 * sin(q * 2 * pi)) + pn * sin(a + .55 * sin(q * 2 * pi))) * .240 * U for q in np.linspace(0, 1, 18)]
    hr(cord(np.array(P), np.array([p - (g_ + ax * ((p - g_) @ ax)) for p in P]), .015 * U, .8, False, None, B2, 8))
hr(gear(.155 * U, 12, .035 * U).aim(T(.25, 0, .96), side, ax), c=B1); hr(gear(.095 * U, 9, .035 * U).aim(T(.262, .20, 1.12), side, ax), c=B2)
hr(turned([(.13, 1.58), (.175, 1.62), (.175, 2.62), (.192, 2.66), (.198, 2.72), (.185, 2.78), (.14, 2.79)], 2).grad(C1, C3, side), 'tel1')
for z in (2.10, 2.72):
    hr(turned([(.16, z - .04), (.190, z - .03), (.204, z), (.190, z + .03), (.16, z + .04)], 2), 'tel1', GOLD)
hr(turned([(.09, 2.66), (.122, 2.70), (.122, 3.30), (.150, 3.42), (.215, 3.56), (.262, 3.66), (.270, 3.72), (.245, 3.745), (.20, 3.70), (.17, 3.58), (.0, 3.50)], 3).grad(B0, B2, side), 'tel2')
hr(turned([(.262, 3.62), (.288, 3.67), (.290, 3.73), (.262, 3.765)], 2), 'tel2', GOLD)
hr(turned([(.196, 3.66), (.10, 3.70), (0, 3.715)], 2), 'tel2', '#8ffff0', 'glow:' + TEAL)
P = [T(-.10, .0, -.28), T(-.25, .0, -.16), T(-.27, .0, .06), T(-.19, .0, .24)]          # a guard over the hand
hr(rod(np.array(P), [.030 * U, .036 * U, .036 * U, .030 * U], 12, 6), c=GOLD)


# ================================================================ posture
IN = tuple(-ax * (OUT1 + OUT2) * 0)
S1, S2 = tuple(-ax * OUT1 * U * .92), tuple(-ax * OUT2 * U * .92)


def pads(D):
    """The shoulder guards follow the arms half-way, without their twist."""
    C = D('chest').to_quaternion()
    out = {}
    for n in ('.L', '.R'):
        d0 = Vector(m.bones['upper' + n][1]) - Vector(m.bones['upper' + n][0])
        d1 = C.inverted() @ (D('upper' + n).to_quaternion() @ d0)
        out['pad' + n] = C @ Quaternion().slerp(d0.rotation_difference(d1), .42)
    return out


def arms(p, at, along, palm=(.9, -.3, 0), pole=(-.8, .5, -.6), left=None, lpole=(1, .5, -.3), out=0.0, W=None):
    m.hold(p, -1, at, along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole, W)
    for b, w in pads(lambda b: m._D(p, b)).items():
        m._turn(p, b, w)
    p['tel1'] = dict(loc=tuple(np.array(S1) * (1 - out))); p['tel2'] = dict(loc=tuple(np.array(S2) * (1 - out)))
    return p


HIP = m.torso(np.array([1.25]), 99, np.array([.20 * U]))[0]               # where his left fist rests on the belt
READY = arms(m.stand(-1, 4, 1.15, 14, arms=.75), A(-.74, -.46, 1.34), (-.34, -.62, -.62), left=HIP + A(.02, -.02, .10) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)), out=.30)
READY['chest'] = (-5, -5, -5); READY['head'] = (5, 3, 12)
m.stance(READY)


# ================================================================ effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


FAR = A(0, 9, .5)                                                         # effects are modelled out of the way
END = A(0, -6.30, 1.45)                                                   # where the shots land
SKY, STEAM = '#dff6ff', ('#cbd6dc', '#ffffff')
FX0 = {}


def fxnew(n, parts):
    fxb(n, FAR)
    for g in parts:
        m.add(g.move(*FAR), n)


def copper_star(R):
    """A thick five-pointed star with round tips, looking along -Y, with a lit heart."""
    o = [(R * (1 if i % 2 == 0 else .52) * sin(pi * i / 5), R * (1 if i % 2 == 0 else .52) * cos(pi * i / 5)) for i in range(10)]
    f, b = plate(o, .10 * R, .26 * R, 3, 2, 180), plate(o, .10 * R, .26 * R, 3, 2, 180).rot(0, 0, 180)
    out = [g.paint(C2).tint(B2, lambda v, n: smoothstep(np.hypot(v[:, 0], v[:, 2]), .75 * R, .45 * R)).use('metal') for g in (f, b)]
    return out + [ball(.30 * R, 12, 7).paint('#fff3b0').use('glow:#ffd070')]


def tail_(L, R, cols, al=(.95, .85, 0)):
    """A comet's tail along +Y from the origin."""
    q = np.linspace(0, 1, 9)
    g = tube(np.stack([0 * q, q * L, 0 * q], 1), R * (1 - q ** 1.3) + .002, 14, 1, cap='none', sharp=180)
    k = np.repeat(q, 14)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], k); g.col[:, 3] = np.interp(k, (0, .5, 1), al)
    return g.use('fx')


def cloud(R, seed, n=5):
    """A round billow of steam."""
    rnd = np.random.default_rng(seed)
    out = [ball(R * .74, 12, 7)]
    for i, d in enumerate(fib(n, seed)):
        out.append(ball(R * rnd.uniform(.44, .58), 10, 6).move(*(d * R * .52 * [1, .8, .9])))
    g = many(out)
    g.col[:, :3] = ramp([(0, STEAM[0]), (1, STEAM[1])], smoothstep(g.v[:, 2], -.7 * R, .4 * R))
    return g.use('cloth')


def rays(n, L, W, cols, up=.0):
    """n round-tipped blades of light round the Z axis."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), sin(a), up)
        k = 1 if i % 2 == 0 else .68
        g = petal(d * .10 * L, d, UP, L * k, W, -14, bud(9, .75, .30, .42), .05 * W, 0, 10)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), (1, .95, .55))
        out.append(g.use('fx'))
    return out


for i, R in enumerate((.26, .26, .40)):
    fxnew(f'fx_shot{i}', copper_star(R))
    fxnew(f'fx_trail{i}', [tail_(1.0, R * .62, ('#fff6c8', '#ffb04a', '#ff7a2a')), tail_(.7, R * .30, ('#ffffff', '#fff2b8', '#ffd070'), (1, 1, 0))])
fxnew('fx_flash', rays(8, 1.0, .26, ('#ffffff', '#ffe9a0', '#ffab4a')) + [disc_ring(.72, .10, 40, '#ffffff', '#ffd070', 1, .2), ball(.20, 14, 9).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_boom', rays(16, 1.80, .36, ('#fff6c8', '#ffb347', '#f0672a'), .28))
fxnew('fx_boom2', rays(10, 1.05, .36, ('#ffffff', '#fff2b8', '#ffd070'), .75) + [ball(.34, 18, 12).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_ring', [disc_ring(1.0, .13, 64, '#ffffff', '#ffc46a', 1, .25), disc_ring(1.16, .045, 64, '#ffc46a', '#ffc46a', .95, .6)])
for i in range(6):
    fxnew(f'fx_spark{i}', copper_star(.13))
for i in range(4):
    fxnew(f'fx_puff{i}', [cloud(.34, 20 + i)])
BANK = []
for i in range(14):                                                       # a bank of steam: two rows, larger below
    row = i % 2
    x = -1.75 + 3.5 * (i // 2) / 6
    BANK.append(A(x * (1 - .10 * row), -1.28 - .30 * row + .16 * abs(x), .48 + .74 * row + .10 * cos(i * 2.1)))
    fxnew(f'fx_steam{i}', [cloud(.50 - .06 * row, 40 + i, 6)])
fxnew('fx_hit', rays(10, .95, .26, ('#ffffff', '#bffff8', TEAL)) + [ball(.20, 14, 9).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_wave', [disc_ring(1.0, .10, 56, '#ffffff', TEAL, 1, .2), disc_ring(1.22, .04, 56, TEAL, TEAL, .9, .5)])


# ================================================================ moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def touch(L, turns, ship=None, press=None):
    """What moves by itself in every clip: propellers, the needle, the shoulder guards, the ship on its arms."""
    def live(a, f):
        for b, w in pads(a.d).items():
            a.turn(b, w)
        for q, b in ((1, 'prop.L'), (-1, 'prop.R')):
            a._set(b, Quaternion(Vector((0, 1, 0)), q * 2 * pi * turns * f / L))
        pr = press(f) if press else 40 + 6 * sin(2 * pi * f / L * 3)
        s_ = m.bones['needle']
        a._set('needle', Quaternion(Vector(unit(np.cross(UP, A(1, 0, 0)))) * -1, math.radians(pr)))
        w = 2 * pi * f / L
        up_, loc, sc, tilt = ship(f) if ship else (0, None, 1, 0)
        base = a.at('chest', SH) + Vector((0, 0, .035 * sin(w * 2)))
        level = Quaternion(Vector((0, 1, 0)), math.radians(2.0 * sin(w) + tilt))      # the ship stays level while he leans
        p_ = base.lerp(Vector(loc), up_) if loc is not None else base
        a.put('ship', p_, level, sc)
    return live


BREATH = arms(m.stand(-1, 7, 1.15, 4, arms=.75), A(-.75, -.45, 1.375), (-.37, -.62, -.60), left=HIP + A(.03, -.02, .115) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)), out=.30)
BREATH['chest'] = (-7, -5, -3); BREATH['head'] = (6, 2, 4)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 70, shut=.2), touch(90, 6), loop=True, step=3)

ATT, HIT = 76, 40
FIRE = (26, 30, 35)


def aim_(deep, y, back, lift, out, lead=1):
    p = m.fight(lead, deep, 1.0, 32, -2, (0, y))
    g = A(-.26, -.58 + y * U + back, 2.13 - .75 * deep * U + .12 + lift)
    al = unit(A(.02, -1, .02 + lift * .55))
    arms(p, g, al, (1, 0, -.25), (-.8, .5, -.9), left=g + al * .92 * U - UP * .17 * U + A(.05, 0, 0), lpole=(.7, .1, -1), out=out)
    p['head'] = (p['head'][0] + 3, 0, p['head'][2])
    return p


RAISE = arms(m.fight(1, .10, .9, 20, -10, (0, .10)), A(-.42, -.40, 2.42), (-.10, -.55, .85), (1, -.2, 0), (-.9, .4, -.5), left=A(.52, -.42, 1.95), lpole=(.9, .5, -.5), out=0)
A0, A1 = aim_(.32, -.25, 0, 0, 0), aim_(.34, -.30, 0, 0, 1.0)
K1, K2 = aim_(.30, -.18, .16, .05, .86), aim_(.36, .02, .30, .12, .70)
END_ = arms(m.stand(-1, 6, 1.15, 10, arms=.75), A(-.62, -.40, 2.05), (-.25, -.40, .88), (1, -.2, 0), (-.9, .4, -.5), left=HIP + A(.02, -.02, .10) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)), out=.55)
K = m.blink({}, 60)
for j, f0 in enumerate(FIRE):
    MZ = A(-.23, -2.38, 2.19)
    e = END + A((-.45, .45, 0)[j], (.1, -.1, 0)[j], (.15, .25, 0)[j])
    n = 5
    at_ = lambda p: tuple(np.asarray(p, float) - FAR)
    show(K, f'fx_shot{j}', (f0, .7, at_(MZ), (0, 0, 0)), (f0 + 1, 1.0, at_(MZ + (e - MZ) * .2), (0, 90, 0)), (f0 + n, 1.15, at_(e), (0, 440, 0)))
    d = np.linalg.norm(e - MZ)
    dq = Vector((0, 1, 0)).rotation_difference(Vector(unit(MZ - e)))
    for f, k in ((f0 - 1, -1), (f0, 0), (f0 + 1, .2), (f0 + 2, .4), (f0 + 3, .6), (f0 + 4, .8), (f0 + 5, 1), (f0 + 7, 1), (f0 + 8, 1)):
        L_ = 0 if k <= 0 else min(d * k * .85, 2.3) * (1 if f <= f0 + 5 else .45 if f == f0 + 7 else 0)
        w_ = 1 if f <= f0 + 5 else .4
        K.setdefault(f, {})[f'fx_trail{j}'] = dict(scale=(w_, L_, w_) if L_ > 0 else HIDDEN, loc=at_(MZ + (e - MZ) * max(k, 0)), rot=deg(dq))
# the flash and the steam of every shot; the last one is the greatest
fl = {}
for j, f0 in enumerate(FIRE):
    k = (.62, .62, 1.0)[j]
    for f, v in ((f0 - 1, HIDDEN), (f0, .8 * k), (f0 + 1, 1.15 * k), (f0 + 3, .25 * k), (f0 + 4, HIDDEN)):
        fl.setdefault(f, {})['fx_flash'] = dict(scale=v, loc=tuple(A(-.23, -2.24 if f <= f0 else -1.98, 2.20 if f <= f0 else 2.27) - FAR), rot=(62, 0, 25 * j))
for f, v in fl.items():
    K.setdefault(f, {}).update(v)
for j, f0 in enumerate((*FIRE, FIRE[2] + 1)):
    q = (-1, 1, -1, 1)[j]
    p0, p1 = A(-.23, -2.25, 2.20), A(-.23 + q * (.55 + .1 * j), -2.10 + .1 * j, 2.55)
    show(K, f'fx_puff{j}', (f0, .15, tuple(p0 - FAR), (0, 0, 0)), (f0 + 5, .95 if j < 2 else 1.3, tuple(p0 * .5 + p1 * .5 - FAR), (0, 30 * q, 0)), (f0 + 13, .75, tuple(p1 - FAR), (0, 60 * q, 0)), (f0 + 19, 0, tuple(p1 + A(q * .1, 0, .25) - FAR), (0, 80 * q, 0)))
ed = tuple(END - FAR)
show(K, 'fx_boom', (HIT - 1, .2, ed, (0, 0, 0)), (HIT + 1, 1.0, ed, (0, 0, 10)), (HIT + 4, 1.22, ed, (0, 0, 22)), (HIT + 9, .85, ed, (0, 0, 34)), (HIT + 13, 0, ed, (0, 0, 44)))
show(K, 'fx_boom2', (HIT - 1, .5, ed, (0, 0, 0)), (HIT + 1, 1.35, ed, (0, 0, -14)), (HIT + 6, .9, ed, (0, 0, -30)), (HIT + 10, 0, ed, (0, 0, -40)))
gr = tuple(A(END[0], END[1], .04) - FAR)
show(K, 'fx_ring', (HIT, .3, gr), (HIT + 4, 1.4, gr), (HIT + 8, 1.75, gr), (HIT + 11, 0, gr))
for i in range(6):
    a = 2 * pi * i / 6 + .4
    d = A(cos(a), sin(a), .55)
    show(K, f'fx_spark{i}', (HIT, .4, ed, (0, 0, 0)), (HIT + 5, 1.2, tuple(END + d * .95 - FAR), (0, 200, 60 * i)), (HIT + 12, 1.0, tuple(END + d * 1.45 + A(0, 0, -.10) - FAR), (0, 420, 60 * i)), (HIT + 19, 0, tuple(END + d * 1.7 + A(0, 0, -.85) - FAR), (0, 620, 60 * i)))
press = lambda f: curve(f, {0: 40, 12: 60, 25: 118, 27: 90, 30: 112, 32: 80, 35: 120, 39: 20, 50: 10, ATT: 40})
kick = lambda f: (0, None, 1, curve(f, {0: 0, 35: 0, 38: -5, 44: 3, 52: 0, ATT: 0}))
m.play('attack', ATT, {9: RAISE, 16: A0, 21: A1, 25: A1, 27: K1, 29: A1, 31: K1, 34: A1, 37: K2, 44: K2, 54: END_, 60: END_}, K, touch(ATT, 9, kick, press), step=1, hit=HIT)

DEF, GA, GB = 72, 16, 50
GP = A(.0, -1.42, 1.74)
CMD = arms(m.fight(-1, .22, 1.0, 24, 2, (0, .15)), A(-.62, -.30, 1.25), (-.35, -.55, -.65), (.9, -.3, 0), left=A(.36, -.95, 2.42), lpole=(1, .2, -.4), out=.25)
BRACE = arms(m.fight(-1, .42, 1.1, 26, 8, (0, .32)), A(-.64, -.16, 1.12), (-.35, -.55, -.65), (.9, -.3, 0), left=A(.34, -.78, 2.14), lpole=(1, .2, -.4), out=.25)
HOLD_ = arms(m.fight(-1, .26, 1.0, 24, 3, (0, .20)), A(-.62, -.26, 1.22), (-.35, -.55, -.65), (.9, -.3, 0), left=A(.36, -.90, 2.36), lpole=(1, .2, -.4), out=.25)
K = m.blink({}, 29, 60, shut=.35)
for i, p_ in enumerate(BANK):
    t0 = GA - 4 + int(abs(p_[0]) * 2.2)
    q = np.sign(p_[0]) or 1
    show(K, f'fx_steam{i}', (t0, .1, tuple(p_ * [.55, 1, .8] - FAR), (0, 0, 0)), (t0 + 5, 1.08, tuple(p_ - FAR), (0, 20 * q, 0)), (28, 1.0, tuple(p_ + A(.05 * q, 0, .02) - FAR), (0, 34 * q, 0)), (31, 1.16, tuple(p_ + A(.16 * q, .08, .04) - FAR), (0, 40 * q, 0)),
         (GB, .98, tuple(p_ + A(.12 * q, 0, .06) - FAR), (0, 66 * q, 0)), (GB + 6, .55, tuple(p_ + A(.35 * q, 0, .25) - FAR), (0, 80 * q, 0)), (GB + 11, 0, tuple(p_ + A(.5 * q, 0, .45) - FAR), (0, 90 * q, 0)))
hp_ = tuple(GP + A(0, -.62, .10) - FAR)
show(K, 'fx_hit', (27, .4, hp_, (70, 0, 0)), (29, 1.15, hp_, (70, 0, 14)), (33, 0, hp_, (70, 0, 24)))
show(K, 'fx_wave', (28, .35, hp_, (80, 0, 0)), (32, 1.15, hp_, (80, 0, 0)), (35, 1.5, hp_, (80, 0, 0)), (37, 0, hp_, (80, 0, 0)))


def sail(f):
    """Over his hat and down in front, broadside to the rival; a blow pushes it back a little."""
    w = curve(f, {0: 0, 4: 0, GA: 1, GB + 1: 1, GB + 14: 0, DEF: 0})
    kn_ = curve(f, {0: 0, 27: 0, 30: 1, 38: -.15, 44: 0, DEF: 0})
    top_ = A(0, -.30, 4.75)
    a_ = SH * (1 - w) ** 2 + 2 * w * (1 - w) * top_ + GP * w ** 2
    return (float(smoothstep(w, 0, .12)), tuple(a_ + A(0, .30 * kn_, .06 * kn_)), 1 + .16 * w, 5 * kn_)


m.play('defend', DEF, {9: CMD, GA: HOLD_, 26: HOLD_, 30: BRACE, 38: HOLD_, GB: HOLD_, GB + 8: CMD}, K, touch(DEF, 9, sail, lambda f: curve(f, {0: 40, GA: 100, 28: 95, 30: 122, 40: 100, GB: 70, DEF: 40})), step=1, guard=(GA, GB))


# ================================================================ summon: head bowed, the ship docked low behind him; the boiler fires, the ship lifts to its place, the telescope salutes the sky
SUMN, LIFT, SAL = 62, 14, 40
fist_ = dict(left=HIP + A(.02, -.02, .10) * U, lpole=(1, .55, .05), W=quat((0, -62, -38)))
BOW = arms(m.stand(-1, 26, 1.15, 30, arms=.75), A(-.46, -.62, 1.16), (-.10, -.45, -.85), out=.0, **fist_)
BOW['head'] = (24, 0, 0)
WAKE = arms(m.stand(-1, 14, 1.15, 14, arms=.75), A(-.50, -.60, 1.26), (-.14, -.50, -.80), out=.0, **fist_)
WAKE['head'] = (-2, 0, 4)
SWING = arms(m.stand(-1, 2, 1.15, 10, arms=.75), A(-.70, -.62, 1.72), (-.45, -.85, .20), (1, -.2, 0), (-.9, .4, -.5), out=.10, **fist_)
SALUTE = arms(m.stand(-1, -6, 1.15, 10, arms=.75), A(-.58, -.44, 2.36), (-.16, -.40, .90), (1, -.2, 0), (-.9, .4, -.5), out=1.0, **fist_)
SALUTE['head'] = (-10, 0, 6)
SAL2 = arms(m.stand(-1, -4, 1.15, 10, arms=.75), A(-.58, -.42, 2.29), (-.15, -.38, .91), (1, -.2, 0), (-.9, .4, -.5), out=.86, **fist_)
SAL2['head'] = (-8, 0, 6)
K = m.blink({}, 16, shut=.4)
tipm = np.array(m._D(SALUTE, 'muzzle') @ Vector(m.bones['muzzle'][0]))
show(K, 'fx_flash', (SAL - 1, .3, tuple(tipm - FAR), (18, 0, 0)), (SAL + 1, 1.25, tuple(tipm - FAR), (18, 0, 16)), (SAL + 4, .7, tuple(tipm - FAR), (18, 0, 30)), (SAL + 7, 0, tuple(tipm - FAR), (18, 0, 40)))
for i in range(6):                                                        # copper stars spring from the muzzle and fall
    a = 2 * pi * i / 6
    d = A(cos(a), sin(a), .5)
    show(K, f'fx_spark{i}', (SAL, .3, tuple(tipm - FAR), (0, 0, 0)), (SAL + 5, 1.3, tuple(tipm + d * .75 - FAR), (0, 180, 60 * i)), (SAL + 11, 1.1, tuple(tipm + d * 1.15 + A(0, 0, -.25) - FAR), (0, 360, 60 * i)), (SAL + 17, 0, tuple(tipm + d * 1.35 + A(0, 0, -1.0) - FAR), (0, 540, 60 * i)))
for i in range(4):                                                        # the chimneys
    q = 1 if i % 2 else -1
    t0 = LIFT - 2 + 5 * (i // 2)
    p0 = A(q * .14, .35, 2.74)
    show(K, f'fx_puff{i}', (t0, .15, tuple(p0 - FAR), (0, 0, 0)), (t0 + 7, .80, tuple(p0 + A(q * .28, .12, .30) - FAR), (0, 40 * q, 0)), (t0 + 15, .70, tuple(p0 + A(q * .62, .25, .62) - FAR), (0, 70 * q, 0)), (t0 + 21, 0, tuple(p0 + A(q * .85, .35, .95) - FAR), (0, 90 * q, 0)))
for i, p_ in enumerate(BANK):                                             # steam rolls out along the ground on both sides
    a, R_ = 2 * pi * i / 14 + .3, (1.45, 1.20)[i % 2]
    o, e = A(.45 * sin(a), .45 * cos(a) + .1, .16), A(R_ * sin(a), R_ * cos(a) + .1, .24 + .10 * (i % 3))
    show(K, f'fx_steam{i}', (LIFT, .1, tuple(o - FAR), (0, 0, 0)), (LIFT + 6, .85, tuple(o * .3 + e * .7 - FAR), (0, 0, 40)), (LIFT + 14, .92, tuple(e - FAR), (0, 0, 70)), (LIFT + 24, 0, tuple(e * [1.15, 1.15, 1.8] - FAR), (0, 0, 90)))
gr = tuple(A(0, .1, .04) - FAR)
show(K, 'fx_ring', (LIFT, .4, gr), (LIFT + 5, 1.5, gr), (LIFT + 9, 1.9, gr), (LIFT + 12, 0, gr))
DOCK = SH + A(0, .55, -1.75)


def rise(f):
    w = curve(f, {0: 0, LIFT: 0, 32: 1.05, 38: .99, 44: 1, SUMN: 1})
    return (1 - float(smoothstep(f, 34, 50)), tuple(DOCK + (SH - DOCK) * w + A(0, .30 * sin(pi * min(max(w, 0), 1)), 0)), 1, curve(f, {0: 0, LIFT: 0, 22: -7, 34: 2, 42: 0, SUMN: 0}))


m.play('summon', SUMN, {0: BOW, LIFT - 3: BOW, 22: WAKE, 31: SWING, SAL - 1: SALUTE, SAL + 3: SAL2, SAL + 8: SAL2, SUMN: READY}, K, touch(SUMN, 10, rise, lambda f: curve(f, {0: -40, LIFT: -40, 26: 100, 32: 80, SAL: 120, 52: 40, SUMN: 40})), step=1)


def cull(near=.13, rays=20):
    """Leave out faces that lie close under other parts, whatever the pose: the dome under the hat, the suit under the plates. Cloth that swings,
    the ship and the weapon never count as cover."""
    from mathutils.bvhtree import BVHTree
    loose = ('sk', 'pn', 'cape', 'ship', 'prop', 'tel', 'hand', 'pad', 'plume', 'needle', 'fx')
    names = lambda g: list(g.w[1])
    still = lambda g: not g.fx and not any(b.startswith(loose) for b in names(g))
    V, F_, n = [], [], 0
    for g in m.parts:
        if still(g):
            V.append(g.v); F_ += [tuple(i + n for i in f) for f in g.f]; n += len(g.v)
    tree = BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], F_)
    D = fib(rays * 2)
    for g in m.parts:
        if not still(g) or g.mat.startswith('glow'):
            continue
        open_ = np.zeros(len(g.v), bool)
        N = g.normals()
        for i, (v, nn) in enumerate(zip(g.v, N)):
            o = Vector(v + nn * .004)
            for d in D[D @ nn > .12]:
                if tree.ray_cast(o, Vector(d), near)[0] is None:
                    open_[i] = True
                    break
        keep = [f for f in g.f if open_[list(f)].any()]
        if len(keep) == len(g.f) or not keep:
            continue
        use = np.unique(np.concatenate([list(f) for f in keep]))
        re_ = -np.ones(len(g.v), int); re_[use] = np.arange(len(use))
        g.p0 = g._p0()[use]
        g.f = [tuple(int(re_[i]) for i in f) for f in keep]
        g.v, g.col = g.v[use], g.col[use]
        if g.w[0] == 'map':
            g.w = ('map', {b: np.asarray(w)[use] for b, w in g.w[1].items()}, 0)


def thin(g, ratio):
    """Fewer triangles for a dense part, the form kept (Blender's edge collapse); colour and weights come from the nearest old point."""
    import bpy
    from mathutils.kdtree import KDTree
    me = bpy.data.meshes.new('thin')
    me.from_pydata([tuple(map(float, v)) for v in g.v], [], [list(map(int, f)) for f in g.f])
    ob = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio
    out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V, F_ = np.array([v.co[:] for v in out.vertices]), [tuple(p.vertices) for p in out.polygons]
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    kd = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        kd.insert(v, i)
    kd.balance()
    N, M = g.normals(), Geo(V, F_).normals()
    near = []
    for v, n in zip(V, M):                                                # the nearest point of the same side: thin cloth has two colours
        c = kd.find_n(v, 10)
        near.append(min(c, key=lambda x: x[2] + .06 * (1 - float(N[x[1]] @ n)))[1])
    near = np.array(near)
    g.p0 = g._p0()[near] + (V - g.v[near])
    g.v, g.f, g.col = V, F_, g.col[near]
    if g.w[0] == 'map':
        g.w = ('map', {b: np.asarray(w)[near] for b, w in g.w[1].items()}, 0)


def dress():
    """Everything the kit adds late, then the cuts that keep the count in budget."""
    m._dress()
    for f_ in m._forms:
        f_._dress()
    for g in m.parts:                                                     # a thick lining: the light web model merges points, and must not push it through the cloth
        if g.mat == 'cloth' and len(g.v) > 200 and all(b.startswith(('sk', 'pn', 'cape', 'hips', 'chest')) for b in g.w[1]) and any(b.startswith(('sk', 'pn', 'cape')) for b in g.w[1]):
            lin = np.abs(g.col[:, :3] - np.array(rgb(LIN))).max(1) < .02
            d = g.normals() * (.040 * lin)[:, None]
            g.p0 = g._p0() + d; g.v = g.v + d
    cull()
    for g in m.parts:
        b, n = list(g.w[1]), sum(len(f) - 2 for f in g.f)
        if g.fx or any(x.startswith(('fx', 'cape', 'sk')) for x in b) or n < 160 or (b[0] == 'head' and g.mat == 'metal' and 160 < n < 1200 and len(np.unique(np.round(g.col[:, :3], 2), axis=0)) > 40):
            continue
        thin(g, .60 if n > 6000 else .62 if n > 1500 else .72 if n > 400 else .80)


CARD = dict(clip='idle', frame=0, yaw=22, pitch=-6, zoom=1.15)

if __name__ == '__main__':
    if sys.argv[1:] and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        dress()
        v = (('body', 20, 3), ('body', -135, 58), ('body', 45, 58), ('head', 20, 2), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=480 if fr else 640)
    else:
        dress()
        m.finish(card=CARD, ao_tint='#4a2a18', ao=0 if '--draft' in sys.argv else .5)

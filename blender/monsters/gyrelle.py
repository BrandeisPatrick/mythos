"""Gyrelle, Orrery Dancer: a sorceress of clockwork behind a mask of porcelain. A high collar of enamelled gear teeth stands round her head, a bell of
overlapping teeth is her skirt, a glass music box beats in her chest. Three copper rings with their planets turn round her; over her open hand hangs a black sun.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('gyrelle', 'Gyrelle, Orrery Dancer', H=2.4, build='f', deck='Clockwork', attribute='DARK', type='Machine', level=5, atk=2100, defense=2100,
          accent='#b48cff', range='ranged',
          lore='Her makers wanted a clock that could foretell the night. She learned to dance instead, and now the night arrives when she stops.')
U = m.U
C0, C1, C2, C3 = '#4f1d0e', '#a94c25', '#e08650', '#ffc79c'            # copper, dark to light
B0, B1, B2 = '#6d4210', '#d39a35', '#ffe3a0'                            # brass
IV, IV2 = '#fff4e6', '#d8c4b4'                                          # porcelain
V0, V1, V2, V3 = '#1d0d3c', '#4b2792', '#b48cff', '#ecdfff'            # the night
INK, COAT, LIN = '#191322', ('#2f120b', '#7d3519'), '#22102e'

m.hands(left=22, right=34)
m.suit(INK, lines=False)


def gear(R, n=12, h=.05, tooth=.16):
    """A round-toothed wheel about +Z, front at +h."""
    a = np.linspace(0, 2 * pi, n * 4, endpoint=False) + pi / (n * 4)
    r = R * (1 + tooth * np.clip(1.6 * cos(a * n), -1, 1) * .5)
    return rings([np.stack([r * s_ * cos(a), r * s_ * sin(a), np.full(len(a), z)], 1) for s_, z in ((1.0, -h), (1.0, h * .7), (.94, h), (.66, h), (.60, h * .5))], True)


tooth = lambda n=11: bud(n, .12, .62, .56)                                # a gear tooth with a round end
plate_ = lambda g, cols=(C0, C1, C2), rim=GOLD, w=.11: tone(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])], cols[0], rim, w).use('metal')

# ================================================================ head: porcelain mask, copper cap, a crown that holds a dark star, a collar of teeth
F = m.mask((IV2, IV), eye=V2, trim=GOLD, slant=.52, holes=.86, side=1.05, muzzle=.018, keel=.065)
F.shell(lambda c: lo((c.aa - .98) * 9 + 1.7 * np.maximum(c.z - 158.0, 0), c.z - 143.2 + .5 * np.maximum(c.y, 0)), .062, lambda c: ramp([(0, C0), (.55, C1), (1, C2)], (c.z - 142) / 22), GOLD, mat='metal', trim_r=.012)
for q in (1, -1):                                                         # brows, tears and the seams of the porcelain, in gold
    F.draw([(q * 1.0, 151.4), (q * 2.6, 153.3), (q * 5.2, 155.2), (q * 8.0, 158.0)], off=.050, r=.016, col=GOLD)
    F.draw([(q * 4.6, 149.6), (q * 4.5, 147.2), (q * 3.7, 144.4), (q * 2.7, 142.6)], off=.040, r=.010, col=GOLD)
F.draw([(0, 146.4), (0, 144.4), (0, 141.2)], off=.040, r=.008, col=GOLD, taper=False)
F.draw([(-1.9, 145.2), (0, 144.7), (1.9, 145.2)], off=.042, r=.010, col='#7d3519')
p = F.spot(0, 156.6)
m.jewel((p[0] + p[1] * .055 * U, p[1], None), .052, V2, rays=0, tall=1.5, bone='head')
hp = lambda x, y, z: m.HC + A(x, y, z) * U
for k, a in enumerate((-1.25, -.75, -.25, .25, .75, 1.25)):                # hair of metal: smooth bands from the brow over the cap to the nape
    e = np.linspace(1.06, 3.35, 16)
    P = np.array([m.HC + A(sin(a) * .40 * sin(min(q * .9, pi / 2)) ** .5 * (.55 + .45 * sin(min(q, pi))), -.50 * cos(q), .585 * sin(q)) * U for q in e])
    w = .078 * U * np.sin(np.linspace(.06, pi - .12, 16)) ** .7
    g = sweep(P, P - (m.HC + A(0, 0, -.05 * U)), w, .020 * U, -.25, 10)
    m.add(tone(g, [(0, C1), (.35, C3), (.6, C1), (1, C0)], C0, None).use('metal'), 'head')
# the crown: a copper diadem, two curved prongs, a dark star between them
az = np.linspace(-1.25, 1.25, 29)
P = np.array([m.HC + A(sin(a) * .465, -cos(a) * .530, .285 + .13 * cos(a) ** 6) * U for a in az])
m.add(cord(P, P - m.HC, .040 * U, .55, False, None, GOLD, 10), 'head')
for q in (1, -1):
    for j, (r, L) in enumerate(((.30, 1.0), (.47, .72))):
        P = [hp(q * .05 * (1 + j), -.56, .44), hp(q * r * .85, -.55, .60), hp(q * r * 1.12, -.46, .60 + .34 * L), hp(q * r * .80, -.40, .60 + .62 * L)]
        P = spline(np.array(P), 7); k = np.linspace(0, 1, len(P))
        g = sweep(P, FRONT, .050 * U * np.sin(np.clip(k * .82 + .16, 0, 1) * pi) ** .55, .026 * U, -.1, 12)
        m.add(tone(g, [(0, C1), (.6, C2), (1, B2)], C0, GOLD, .16).use('metal'), 'head')
    for j in range(3):                                                    # swept fins at the temples
        o = hp(q * .44, -.04 + .05 * j, .20 - .15 * j)
        m.add(plate_(petal(o, unit(A(q * .45, 1, .75 - .5 * j)), A(q, -.1, .1), (.62 - .08 * j) * U, .20 * U, -18, bud(11, .8, .5, .42), .024 * U, -.2, 12, 20)), 'head')
    o, n = hp(q * .465, -.02, -.10), unit(A(q, -.10, 0))
    m.add(gear(.150 * U, 10, .032 * U).aim(o, n, UP).paint(B1).use('metal'), 'head')
    m.jewel((o + n * .03 * U, n, None), .056, V2, rays=0, bone='head')
o = hp(0, -.47, .98)
m.add(ball(.120 * U, 20, 14).move(*o).paint('#1b0b36').use('gem'), 'head')
m.add(ring(.165 * U, .013 * U, 32, 6, sharp=180).aim(o, unit(A(.1, -.35, 1)), FRONT).paint(GOLD).use('metal'), 'head')
m.add(ring(.150 * U, .010 * U, 32, 5, sharp=180).aim(o, FRONT, UP).paint(V2).use('glow:' + V2), 'head')
m.gorget((C0, C1), 2, high=140.4, wide=.98, point=2.8, mat='metal')
# the collar: a fan of enamelled teeth behind the head
for i in range(9):
    a = (i - 4) / 4 * 1.30
    o = A(sin(a) * .46 * U, m.P['neck'][1] + (.08 + .26 * cos(a)) * U, m.M(A(0, 0, 1.335))[2])
    d = unit(A(sin(a) * 1.05, .50, 1.05 * cos(a * .80)))
    L = (1.95 - .50 * abs(i - 4) / 4) * U
    nr = unit(A(sin(a) * .25, -1, .10))
    m.add(plate_(petal(o, d, nr, L, .60 * U, 4, tooth(12), .030 * U, .16, 14, -10)), 'chest')
    m.add(tone(petal(o + nr * .030 * U + d * .30 * U, d, nr, L * .64, .37 * U, 3, tooth(10), .016 * U, .16, 12, -4), [(0, V0), (.6, V1), (1, V2)], V0, None).use('metal'), 'chest')

# ================================================================ body: a cuirass like the case of a fine clock, the music box in the chest
bust = lambda c: 130.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 96 + .55 * np.maximum(9 - c.ax, 0) * (c.y < 0), bust(c), c.trunk + 1), .020, lambda c: ramp([(0, C0), (1, C1)], (c.z - 95) / 32), GOLD, mat='metal')
m.shell(lambda c: lo(bust(c) - 1.4, c.z - 111 + .10 * np.maximum(9 - c.ax, 0) ** 1.3, 13.2 - c.ax, -c.y + 1), .044, lambda c: ramp([(0, C0), (.6, C1), (1, C2)], (c.z - 109) / 24), GOLD, mat='metal', double=True, relax=14)
for k in range(2):
    m.shell(lambda c, k=k: lo(c.z - (97.5 + 4.6 * k) + .22 * np.maximum(9 - c.ax, 0) * (c.y < 2), (103.4 + 4.6 * k) - c.z - .22 * np.maximum(9 - c.ax, 0) * (c.y < 2), c.trunk + 2), .034 + .006 * k,
            lambda c: ramp([(0, C0), (1, C2)], .5 - c.y / 30), GOLD, mat='metal', trim_r=.007, relax=6)
p, nn, _ = m.spot(0, 120.0)
o, n = p + nn * .055 * U, unit(nn + A(0, 0, .12))
m.add(lathe([(0, -.04 * U), (.215 * U, -.04 * U), (.240 * U, 0), (.225 * U, .050 * U), (.190 * U, .055 * U), (.180 * U, .02 * U)], 32, 2, 180).aim(o, n, UP).paint(GOLD).use('metal'), 'chest')
m.add(lathe([(.186 * U, .024 * U), (0, .030 * U)], 28, 1, 180).aim(o, n, UP).paint(V0).use('gem'), 'chest')
m.bone('drum', o, o + n * .1 * U, 'chest')
m.add(gear(.125 * U, 10, .014 * U, .24).move(0, 0, .045 * U).aim(o, n, UP).paint(V2).use('glow:' + V2), 'drum')
m.add(ball(.050 * U, 14, 9).move(0, 0, .055 * U).aim(o, n, UP).paint(V3).use('glow:' + V3), 'drum')
m.scroll(4.6, 104.5, 1.7, 120, 1.1, 1, mirror=True, off=.056, r=.007)

# ================================================================ limbs
m.shell(lambda c: lo((c.up - .36) * 29, (.88 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, C2), (1, C0)], c.up), GOLD, mat='metal', double=True)
m.shell(lambda c: lo((c.fo - .20) * 24, (1.02 - c.fo) * 24, c.arm), .034, lambda c: ramp([(0, C2), (1, C0)], (c.fo - .2) / .8), GOLD, mat='metal', lift=lambda c: .10 * smoothstep(c.fo, .60, .20), double=True)
m.shell(lambda c: lo((c.th - .30) * 40, (.90 - c.th) * 40, c.leg + 3), .028, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], c.th), GOLD, mat='metal')
m.shoes(C1, '#3a1a10', heel=.16, shaft=.18, trim=GOLD)
m.shell(lambda c: lo((c.sh - .06) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.93 - c.sh) * 37, c.leg), .044, lambda c: ramp([(0, C2), (1, C0)], c.sh), GOLD, mat='metal', double=True)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.02]), np.array([0.]), np.array([.05 * U]))[0]
    m.add(gear(.125 * U, 10, .03 * U).aim(o + FRONT * .05 * U, FRONT + UP * .12, UP).paint(B1).use('metal'), 'shin' + n_)
    m.jewel((o + FRONT * .075 * U, unit(FRONT + UP * .12), None), .046, V2, bone='shin' + n_)
    o = m.limb('fore' + n_, np.array([.0]), np.array([pi]), np.array([.03 * U]))[0]
    m.add(gear(.115 * U, 10, .035 * U).aim(o, unit(o - m.P['elbow'] * [q, 1, 1]), UP).paint(B1).use('metal'), 'fore' + n_)
    m.pauldron(q, .50, (C0, C2), 3, GOLD, None, 'metal', .82)
    c = m.P['shoulder'] * [q, 1, 1] + A(q * .10, -.02, .33) * U
    m.add(gear(.150 * U, 10, .028 * U).aim(c, unit(A(q * .55, -.1, .8)), FRONT).paint(B1).use('metal'), 'upper' + n_)
    m.jewel((c + unit(A(q * .55, -.1, .8)) * .03 * U, unit(A(q * .55, -.1, .8)), None), .058, V2, bone='upper' + n_)

# ================================================================ the skirt: a dark bell under three rows of teeth
SK = dict(z0=101, length=3.35, flare=1.55, off=.07)
m.skirt(gap=1.05, pleats=10, col=COAT, inside=LIN, deep=.05, nb=12, seg=84, hem=lambda a: .80 + .20 * float(smoothstep(abs(a), .5, 1.6)), **SK)


def bell(a, q, o):
    r = A(sin(a), -cos(a), 0)
    return m.torso(np.array([a]), SK['z0'], np.array([(SK['off'] + o) * U]))[0] + (r * SK['flare'] * (1 - (1 - q) ** 1.65) * 1.03 - UP * SK['length'] * q) * U


for row, (q0, q1, n) in enumerate(((.52, .86, 11), (.27, .60, 11), (.0, .34, 11))):
    for i in range(1, 12):
        a = 2 * pi * i / 12
        hem_ = .80 + .20 * float(smoothstep(min(a, 2 * pi - a), .5, 1.6))
        a_, b_ = bell(a, q0 * hem_, .045 + .03 * row), bell(a, q1 * hem_, .085 + .03 * row)
        r = A(sin(a), -cos(a), 0)
        d = b_ - a_
        nr = unit(r * abs(d[2]) + UP * (d @ r))
        R_ = np.linalg.norm((b_ * [1, 1, 0]))
        W = 2 * pi * R_ / 12 * (1.04 if row < 2 else 1.16)
        g = petal(a_, d, nr, np.linalg.norm(d) * 1.03, W, -9, tooth(11), .030 * U, -.16, 14, 10)
        m.add(plate_(g, ((C0, C1, C2), (C0, C1, C1), (C0, C2, C3))[row], GOLD, .10), f'sk{i}' + ('b' if row == 0 else ''))
        if row == 1:
            c = a_ + d * .74 + nr * .030 * U
            m.add(ball((.040 * U, .040 * U, .022 * U), 10, 6).aim(c, nr, UP).paint(V2).use('gem'), f'sk{i}')
m.belt(101.0, .11, .100, INK, tilt=0, thick=.035)
f_ = m.torso(np.zeros(1), 101.0, np.array([.17 * U]))[0]
m.add(gear(.200 * U, 12, .035 * U).aim(f_, FRONT, UP).paint(B1).use('metal'), 'hips')
m.jewel((f_ + FRONT * .03 * U, FRONT, None), .090, V2, bone='hips')

# ================================================================ the orrery: three rings, three planets, the black sun
MID = A(0, .02, 1.28)
RR = (1.16, 1.01, .86)
for i, R in enumerate(RR):
    nm = f'ring{i}'
    m.bone(nm, MID, MID + UP * .3, 'root')
    w, t = .046 - .006 * i, .016
    a = np.linspace(0, 2 * pi, 96, endpoint=False)
    prof = ((-t, -w * .7), (0, -w), (t, -w * .7), (t, w * .7), (0, w), (-t, w * .7))
    g = rings([np.stack([(R + x) * cos(a), (R + x) * sin(a), np.full(96, z)], 1) for x, z in (*prof, prof[0])])
    g.col[:, :3] = np.repeat([rgb(C1), rgb(C2), rgb(C2), rgb(C2), rgb(C2), rgb(C1), rgb(C1)], 96, 0)
    m.add(g.move(*MID).use('metal'), nm)
    for s_ in (1, -1):
        m.add(ring(R, .009, 72, 5, sharp=180).move(0, 0, s_ * w).move(*MID).paint(GOLD).use('metal'), nm)
    m.add(ring(R + t, .0065, 72, 5, sharp=180).move(*MID).paint(V2).use('glow:' + V2), nm)      # a line of light round it
    for j in range(12):                                                   # hour marks
        b = 2 * pi * j / 12 + .13
        m.add(ball((.013, .013, .030) if j % 3 else (.020, .020, .044), 8, 6).move((R + t + .004) * cos(b), (R + t + .004) * sin(b), 0).move(*MID).paint(V2 if j % 3 == 0 else B2).use(('glow:' + V2) if j % 3 == 0 else 'metal'), nm)
PLA = (-2.45, .35, 2.25)                                                  # where each planet sits on its ring (angle; -pi/2 is the front)
PR = (.135, .100, .115)
PL = []
for i, (R, a) in enumerate(zip(RR, PLA)):
    o = MID + A(R * cos(a), R * sin(a), 0)
    PL.append(o)
    m.bone(f'pl{i}', o, o + UP * .1, f'ring{i}')
    r = PR[i]
    g = ball(r, 28, 18)
    lat = g.v[:, 2] / r
    if i == 0:                                                            # a banded giant with a copper ring
        g.col[:, :3] = ramp([(-1, V0), (-.55, V1), (-.3, V2), (-.05, V1), (.2, V3), (.45, V1), (.8, V2), (1, V1)], lat + .06 * sin(np.arctan2(g.v[:, 1], g.v[:, 0]) * 3))
        t_ = quat((24, 14, 0))
        h = rings([np.stack([x * r * cos(np.linspace(0, 2 * pi, 40, endpoint=False)), x * r * sin(np.linspace(0, 2 * pi, 40, endpoint=False)), np.full(40, z * r)], 1) for x, z in ((1.35, 0), (1.5, .05), (1.85, .03), (1.9, 0), (1.85, -.03), (1.5, -.05), (1.35, 0))])
        h.v = np.array([t_ @ Vector(v) for v in h.v])
        m.add(h.move(*o).paint(GOLD).use('metal'), 'pl0')
    elif i == 1:                                                          # a pale moon
        g.col[:, :3] = ramp([(-1, IV2), (1, IV)], lat)
        for d in fib(9, 1.3):
            g.tint(IV2, smoothstep(np.linalg.norm(g.v / r - d, axis=1), .34, .24) * .8)
    else:                                                                 # a molten one
        g.col[:, :3] = ramp([(-1, C0), (0, C2), (1, C3)], lat + .3 * sin(g.v[:, 0] / r * 5 + 1) * cos(g.v[:, 1] / r * 4))
    m.add(g.move(*o).use('gem' if i != 1 else 'bone'), f'pl{i}')
    m.add(ring(r * .55, .012, 24, 5, sharp=180).move(0, 0, -r * .92).move(*o).paint(GOLD).use('metal'), f'pl{i}')
SUN0 = A(0, 0, 1.9)
m.bone('sun', SUN0, SUN0 + UP * .1, 'root')
m.add(ball(.088, 26, 16).move(*SUN0).paint('#07040f').use('gem'), 'sun')
for k, (r, c, w) in enumerate(((.104, V2, .010), (.122, '#7a4ae0', .005))):
    m.add(ring(r, w, 40, 6, sharp=180).aim(SUN0, FRONT, UP).paint(c).use('glow:' + c), 'sun')
for i in range(10):
    b = 2 * pi * i / 10
    d = A(sin(b), 0, cos(b))
    m.add(petal(SUN0 + d * .108, d, FRONT, .075 if i % 2 else .045, .030, 0, bud(7, .8, .4, .42), .008, 0, 8).paint(V2).use('glow:' + V2), 'sun')


# ================================================================ posture
def palm(p, q, at, d, n, pole=None):
    """A hand at a point with the fingers along d and the palm looking to n."""
    return m.hold(p, q, at, np.cross(d, n) if q < 0 else np.cross(n, d), n, pole)


TOE = Vector(m.P['toe'] - m.P['ankle'])


def pointe(p, q, x, y, up, pole, yaw=0):
    """Stand on the toes: the heel lifted by `up` degrees."""
    W = quat((up, 0, yaw))
    a = A(x, y, m.P['toe'][2]) - np.array(W @ TOE)
    return m.place(p, 'leg.L' if q > 0 else 'leg.R', a, pole, W)


def lift(p, z, y=0.0, x=0.0):
    h = p['hips']
    p['hips'] = dict(rot=h['rot'], loc=tuple(np.array(h['loc']) + A(x, y, z)))
    return p


def ready(turn=0, d=0.0):
    p = m.stand(1, turn, 1.05, 6, arms=.8)
    palm(p, -1, A(-.50, -.40, 1.42 + d), (-.72, -.68, .10), (.10, .10, 1), (-.7, .5, -.9))
    palm(p, 1, A(.62, .02, 1.16 + d), (.86, -.35, -.35), (-.25, -.35, -.9), (.7, .8, -.4))
    p['head'] = (4, 2, 10)
    return p


READY = ready()
m.stance(READY)

# ================================================================ effects
FAR = A(0, 0, 1.2)
END = A(0, -6.30, 1.45)
at_ = lambda p: tuple(np.asarray(p, float) - FAR)


def fxnew(n, parts):
    m.bone(n, FAR, FAR + UP * .4, 'root')
    for g in parts:
        m.add(g.move(*FAR), n)


def tail_(L, R, cols, al=(.95, .85, 0)):
    q = np.linspace(0, 1, 9)
    g = tube(np.stack([0 * q, q * L, 0 * q], 1), R * (1 - q ** 1.3) + .002, 14, 1, cap='none', sharp=180)
    k = np.repeat(q, 14)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], k); g.col[:, 3] = np.interp(k, (0, .5, 1), al)
    return g.use('fx')


def rays(n, L, W, cols, up=.0):
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), sin(a), up)
        g = petal(d * .10 * L, d, UP, L * (1 if i % 2 == 0 else .66), W, -14, bud(9, .75, .30, .42), .05 * W, 0, 10)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), (1, .95, .55))
        out.append(g.use('fx'))
    return out


for i in range(3):
    fxnew(f'fx_trail{i}', [tail_(1.0, PR[i] * .95, ((V3, V2, V1), (V3, V2, V1), ('#ffe9c8', '#ff9a5a', V1))[i]), tail_(.6, PR[i] * .5, ('#ffffff', V3, V2), (1, 1, 0))])
    fxnew(f'fx_pop{i}', rays(8, .62, .17, ('#ffffff', V3, V2)) + [ball(.17, 14, 9).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_boom', rays(16, 1.75, .34, (V3, V2, '#5a2fc8'), .26))
fxnew('fx_boom2', rays(12, 1.0, .28, ('#ffffff', V3, V2), .75))
fxnew('fx_core', [ball(.46, 26, 16).paint('#12062a').use('gem')])
fxnew('fx_halo', [disc_ring(.74, .20, 56, '#ffffff', V2, 1, .0), disc_ring(.86, .035, 56, V2, V2, .95, .6)])
fxnew('fx_ring', [disc_ring(1.0, .13, 60, '#ffffff', V2, 1, .15), disc_ring(1.16, .045, 60, V2, V2, .95, .6)])
fxnew('fx_dial', [disc_ring(1.30, .05, 60, V2, V2, .95, .5), disc_ring(1.12, .02, 60, V3, V3, .9, .9)] + [
    petal(A(cos(b), sin(b), 0) * 1.13, A(cos(b), sin(b), 0), UP, .13, .05 if j % 3 else .09, 0, bud(5, .3, .5, .5), .004, 0, 6).paint(V3 if j % 3 == 0 else V2, alpha=.95).use('fx') for j, b in enumerate(np.linspace(0, 2 * pi, 12, endpoint=False))])
for i in range(6):
    fxnew(f'fx_spark{i}', [gear(.10, 8, .022, .3).paint(C2).use('metal')])
g = ball(1.62, 40, 24)
g.col[:, :3] = rgb(V2); g.col[:, 3] = .13 + .16 * smoothstep(np.abs(g.v[:, 2]) / 1.62, .2, 1)
fxnew('fx_dome', [g.use('fx')])
fxnew('fx_hit', rays(10, .85, .24, ('#ffffff', V3, V2)) + [ball(.19, 14, 9).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_wave', [disc_ring(1.0, .10, 52, '#ffffff', V2, 1, .2), disc_ring(1.22, .04, 52, V2, V2, .9, .5)])


# ================================================================ moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


TILT = (17, 25, 32)
PH = (.4, 2.6, 4.6)


def tilt(i, ph, deg_, spin):
    ax = Vector((cos(PH[i] + ph), sin(PH[i] + ph), 0))
    return Quaternion(ax, math.radians(deg_)) @ Quaternion(Vector((0, 0, 1)), spin)


GR = Vector(m.grip[-1][0])


def orrery(L, turns=(1, -1, 1), prec=1, root=None, ring_=None, fly=None, sun=None):
    """What turns by itself in every clip: the rings with their planets, the drum of the music box, the black sun over her hand."""
    def live(a, f):
        w = f / L
        if root:
            a.turn('root', quat((0, 0, root(f))))
        a._set('drum', Quaternion(Vector(n_drum), 2 * pi * 3 * w))
        hz = (a.at('hips', m.P['hips']).z - Z0) * .5
        for i in range(3):
            sp = 2 * pi * turns[i] * w
            c, W, sc = MID + A(0, 0, hz + .022 * sin(2 * pi * w + i * 2.1) - .022 * sin(i * 2.1)), tilt(i, 2 * pi * prec * w, TILT[i], sp), 1
            if ring_:
                c, W, sc = ring_(i, f, c, W)
            a.put(f'ring{i}', c, W, sc)
            a._set(f'pl{i}', Quaternion(Vector((0, 0, 1)), -2 * sp))
        s0, up_ = (sun(f) if sun else (1, .0))
        a.put('sun', a.at('hand.R', GR) + Vector((0, 0, .195 + up_ + .018 * sin(4 * pi * w))), Quaternion(Vector((0, 1, 0)), 2 * pi * w), max(s0, 1e-3))
        if fly:
            fly(a, f)
    return live


n_drum = unit(nn + A(0, 0, .12))
Z0 = (m._D(READY, 'hips') @ Vector(m.P['hips'])).z
BREATH = ready(0, .035)
BREATH['chest'] = (-3, 5, 8); BREATH['head'] = (6, -1, 4)
IDLE = 120
m.play('idle', IDLE, {0: READY, IDLE // 2: BREATH}, m.blink({}, 40, 96, shut=.12), orrery(IDLE), loop=True, step=3)

# ---- attack: she sinks, whirls on one toe, and throws the planets
ATT, HIT = 80, 44


def coil():
    p = m.fight(-1, .22, .75, 20, 10)
    palm(p, -1, A(-.12, -.42, 1.28), (.80, -.45, .25), (-.2, .3, .9), (-.9, .2, -.4))
    palm(p, 1, A(.14, -.36, 1.42), (-.80, -.45, .25), (.1, .4, .9), (.9, .2, -.4))
    p['head'] = (10, 0, 6)
    return p


def whirl(k=0.0):
    p = m.stand(1, 0, 1.0, 0, arms=.6)
    lift(p, .115)
    pointe(p, 1, .035, 0, 58, (.1, -1, 0))
    m.place(p, 'leg.R', A(-.10, -.10, .66), (-.95, -.8, .1), quat((62, 0, -20)))
    palm(p, -1, A(-.17, -.10, 2.46), (.45, .0, .9), (.1, -.2, 1), (-1, .1, .1))
    palm(p, 1, A(.17, -.10, 2.42), (-.45, .0, .9), (-.1, -.2, 1), (1, .1, .1))
    p['head'] = (-6, 0, 0)
    return p


def throw(k):
    p = m.fight(-1, .34 + .08 * k, 1.0, 34, 6 + 5 * k, (0, -.25))
    palm(p, -1, A(-.10, -.86 - .10 * k, 1.44 + .03 * k), (.05, -1, .12), (.05, -.12, 1), (-.8, .3, -.8))
    palm(p, 1, A(.58, .42, 1.62), (.55, .75, .35), (.3, .1, -.9), (.8, .6, -.2))
    return p


W0, W1, T0, T1 = whirl(), whirl(), throw(0), throw(1)
SET = ready(0, -.02)
SPINR = lambda f: curve(f, {0: 0, 7: 0, 12: -110, 22: -610, 27: -720, ATT: -720})
REL, ARR = (24, 28, 32), (35, 39, 44)
fast = lambda f: curve(f, {0: 0, 8: .02, 26: .55, 44: .80, ATT: 1})


def ring_att(i, f, c, W):
    k = curve(f, {0: 0, 12: .7, 24: 1, 40: .8, 62: 0, ATT: 0})
    n = (4, -5, 6)[i]
    return c + A(0, 0, (.10, .16, .22)[i] * k), tilt(i, 2 * pi * fast(f), TILT[i] * (1 - .55 * k), 2 * pi * n * fast(f)), 1 + .06 * k


TGT = [END + A(-.55, .20, .30), END + A(.60, .05, -.10), END]
SIDE = (A(-1.25, 0, .55), A(1.35, 0, .75), A(-.45, 0, 1.55))
last = {}


def fly(a, f):
    for i in range(3):
        r, e = REL[i], ARR[i]
        nm = f'pl{i}'
        base = np.array(a.at(nm, PL[i]))
        if r <= f <= e:
            t = (f - r) / (e - r)
            k = float(t ** 1.35)
            p = base * (1 - k) + TGT[i] * k + SIDE[i] * sin(pi * t) * (1 - .25 * t)
            a.put(nm, p, quat((f * 23, f * 31, 0)), 1 + .5 * smoothstep(t, 0, .5))
            q = last.get(i, base)
            d = p - q
            if f > r:
                a.put(f'fx_trail{i}', p, Vector((0, 1, 0)).rotation_difference(Vector(unit(-d))), (1.3, float(np.clip(np.linalg.norm(d) * 2.6, .3, 2.2)), 1.3))
            last[i] = p
        elif e < f < 58:
            a.put(nm, TGT[i], None, 1e-4)
        elif f >= 58:                                                     # they come home as light and are whole again
            a._set(nm, None, None, float(smoothstep(f, 57, 66)) + 1e-4)


K = m.blink({}, 60)
for i in range(2):
    show(K, f'fx_pop{i}', (ARR[i], .7, at_(TGT[i]), (70, 0, 0)), (ARR[i] + 2, 1.45, at_(TGT[i]), (70, 0, 20)), (ARR[i] + 7, 0, at_(TGT[i]), (70, 0, 40)))
ed = at_(END)
show(K, 'fx_core', (HIT - 1, .2, ed), (HIT + 2, 1.15, ed), (HIT + 9, 1.0, ed), (HIT + 14, 0, ed))
show(K, 'fx_halo', (HIT, .5, ed, (62, 0, 0)), (HIT + 3, 1.15, ed, (62, 0, 0)), (HIT + 9, 1.05, ed, (62, 0, 0)), (HIT + 14, 0, ed, (62, 0, 0)))
show(K, 'fx_boom', (HIT - 1, .2, ed, (0, 0, 0)), (HIT + 1, 1.0, ed, (0, 0, 14)), (HIT + 5, 1.25, ed, (0, 0, 34)), (HIT + 10, .85, ed, (0, 0, 52)), (HIT + 14, 0, ed, (0, 0, 66)))
show(K, 'fx_boom2', (HIT - 1, .5, ed, (0, 0, 0)), (HIT + 2, 1.4, ed, (0, 0, -20)), (HIT + 7, .9, ed, (0, 0, -40)), (HIT + 11, 0, ed, (0, 0, -52)))
gr = at_(A(END[0], END[1], .04))
show(K, 'fx_ring', (HIT, .3, gr), (HIT + 4, 1.4, gr), (HIT + 8, 1.8, gr), (HIT + 11, 0, gr))
for i in range(6):
    a = 2 * pi * i / 6 + .4
    d = A(cos(a), sin(a), .55)
    show(K, f'fx_spark{i}', (HIT, .4, ed, (0, 0, 0)), (HIT + 5, 1.2, at_(END + d * .95), (200, 100, 60 * i)), (HIT + 12, 1.0, at_(END + d * 1.45 + A(0, 0, -.10)), (420, 200, 60 * i)), (HIT + 19, 0, at_(END + d * 1.7 + A(0, 0, -.85)), (620, 300, 60 * i)))
gd = at_(A(0, 0, .03))
show(K, 'fx_dial', (8, .4, gd, (0, 0, 0)), (13, 1.0, gd, (0, 0, -90)), (27, 1.08, gd, (0, 0, -330)), (36, 1.0, gd, (0, 0, -400)), (44, 0, gd, (0, 0, -440)))
m.play('attack', ATT, {7: coil(), 13: W0, 21: W1, 27: T0, 31: T1, 34: T0, 37: T1, 46: T1, 62: SET}, K,
       orrery(ATT, root=SPINR, ring_=ring_att, fly=fly, sun=lambda f: (curve(f, {0: 1, 12: 1.2, 27: 1.8, 38: 2.1, 48: 1.5, 62: 1, ATT: 1}), curve(f, {0: 0, 12: .05, 27: .10, 48: .06, 62: 0, ATT: 0}))), step=1, hit=HIT)

# ---- defend: the rings open wide and tumble round her as a sphere
DEF, GA, GB = 74, 14, 50
BIG = (1.40, 1.55, 1.75)


def ring_def(i, f, c, W):
    k = curve(f, {0: 0, 9: 1, GB + 2: 1, GB + 14: 0, DEF: 0})
    t = curve(f, {0: 0, 6: 0, GA: .10, 28: .34, 34: .50, GB: .92, GB + 6: 1, DEF: 1})
    ax = Vector(((1, .15, 0), (.2, 1, 0), (.75, -.7, 0))[i]).normalized()
    j = 5 * math.exp(-((f - 29) / 2.2) ** 2)
    return c * (1 - k) + (A(0, .02, 1.44) + A(0, .035 * j, 0)) * k, Quaternion(ax, math.radians((360, 360, -360)[i] * t + j)) @ W, 1 + (BIG[i] - 1) * k


def guard(deep, back=0.0):
    p = m.fight(-1, deep, .8, 14, 2, (0, back))
    palm(p, -1, A(-.32, -.50, 1.66), (-.25, -.10, 1), (-.10, -1, 0), (-.9, .3, -.7))
    palm(p, 1, A(.32, -.46, 1.62), (.25, -.10, 1), (.10, -1, 0), (.9, .3, -.7))
    p['head'] = (4, 0, 4)
    return p


G0_, G1_ = guard(.10), guard(.30, .28)
K = m.blink({}, 29, 60, shut=.35)
dm = at_(A(0, .02, 1.44))
show(K, 'fx_dome', (GA - 4, .3, dm, (0, 0, 0)), (GA + 1, 1.02, dm, (0, 0, 20)), (28, 1.0, dm, (0, 0, 40)), (30, 1.08, dm, (0, 0, 44)), (34, 1.0, dm, (0, 0, 50)), (GB, 1.0, dm, (0, 0, 80)), (GB + 6, 0, dm, (0, 0, 90)))
h_ = at_(A(0, -1.68, 1.55))
show(K, 'fx_hit', (27, .4, h_, (70, 0, 0)), (29, 1.15, h_, (70, 0, 14)), (33, 0, h_, (70, 0, 24)))
show(K, 'fx_wave', (28, .35, h_, (80, 0, 0)), (32, 1.15, h_, (80, 0, 0)), (35, 1.5, h_, (80, 0, 0)), (37, 0, h_, (80, 0, 0)))
show(K, 'fx_dial', (6, .4, gd, (0, 0, 0)), (12, 1.22, gd, (0, 0, 60)), (GB, 1.22, gd, (0, 0, 260)), (GB + 7, 0, gd, (0, 0, 300)))
m.play('defend', DEF, {GA - 2: G0_, 26: G0_, 30: G1_, 38: G0_, GB: G0_}, K, orrery(DEF, turns=(2, -2, 2), ring_=ring_def, sun=lambda f: (1, 0)), step=1, guard=(GA, GB))

# ---- summon: folded in a deep bow among rings that lie on the ground; the rings rise, she unwinds in one turn and lights the black sun
SUMN = 64


def bow(z):
    p = m.fight(-1, .50 - z * .08, .46, 16, 34)
    palm(p, -1, A(-.52, -.36, .74 + .05 * z), (-.7, -.5, -.35), (.1, .1, 1), (-.8, .6, .1))
    palm(p, 1, A(.56, -.10, .78 + .05 * z), (.8, -.2, -.35), (-.1, .1, 1), (.8, .6, .1))
    p['head'] = (22, 0, 4)
    return p


LAID = tuple(MID + A(0, 0, -1.28 + .06 + .055 * i) for i in range(3))


def ring_sum(i, f, c, W):
    s_ = 8 + 4 * (2 - i)
    k = curve(f, {0: 0, s_: 0, s_ + 17: 1.06, s_ + 24: 1, SUMN: 1})
    t = float(np.clip(k, 0, 1.1))
    return LAID[i] * (1 - k) + c * k, tilt(i, 2 * pi * curve(f, {0: 0, s_: 0, SUMN: 1}), TILT[i] * t, 2 * pi * (2, -2, 2)[i] * curve(f, {0: 0, s_: 0, 34: .7, SUMN: 1})), 1


OPEN = whirl()
PRES = ready(0, .10)
palm(PRES, 1, A(.60, .02, 1.78), (.72, -.1, .72), (-.4, -.3, .8), (.8, .5, -.4))
palm(PRES, -1, A(-.52, -.42, 1.62), (-.66, -.62, .45), (.10, .10, 1), (-.7, .5, -.9))
PRES['head'] = (-6, 0, 8)
K = m.blink({}, 14, shut=.3)
show(K, 'fx_dial', (4, .5, gd, (0, 0, 0)), (12, .95, gd, (0, 0, 60)), (34, 1.0, gd, (0, 0, 300)), (44, 0, gd, (0, 0, 360)))
sp_ = A(*(m._D(PRES, 'hand.R') @ GR)) + A(0, 0, .24)
show(K, 'fx_hit', (43, .3, at_(sp_), (75, 0, 0)), (46, .85, at_(sp_), (75, 0, 16)), (52, 0, at_(sp_), (75, 0, 34)))
show(K, 'fx_wave', (43, .15, at_(sp_), (75, 0, 0)), (48, .55, at_(sp_), (75, 0, 0)), (53, 0, at_(sp_), (75, 0, 0)))
m.play('summon', SUMN, {0: bow(0), 9: bow(1), 24: OPEN, 32: OPEN, 41: PRES, 48: PRES, SUMN: READY}, K,
       orrery(SUMN, root=lambda f: curve(f, {0: 0, 14: 0, 24: -150, 34: -340, 39: -360, SUMN: -360}), ring_=ring_sum, sun=lambda f: (curve(f, {0: 0, 41: 0, 46: 1.6, 54: 1, SUMN: 1}), .0)), step=1)


def cull(near=.13, rays=20):
    """Leave out faces that lie close under other parts, whatever the pose: the dome under the hat, the suit under the plates. Cloth that swings,
    the ship and the weapon never count as cover."""
    from mathutils.bvhtree import BVHTree
    loose = ('sk', 'pn', 'cape', 'hand', 'pad', 'drum', 'ring', 'pl', 'sun', 'fx')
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
    """Everything the kit adds late, a thick lining, and the cuts that keep the count in budget."""
    m._dress()
    for f_ in m._forms:
        f_._dress()
    for g in m.parts:                                                     # a thick lining: the light web model merges points, and must not push it through the cloth
        if g.mat == 'cloth' and len(g.v) > 200 and any(b.startswith(('sk', 'pn', 'cape')) for b in g.w[1]):
            lin = np.abs(g.col[:, :3] - np.array(rgb(LIN))).max(1) < .02
            d = g.normals() * (.035 * lin)[:, None]
            g.p0 = g._p0() + d; g.v = g.v + d
    cull()
    for g in m.parts:
        b, n = list(g.w[1]), sum(len(f) - 2 for f in g.f)
        if g.fx or any(x.startswith(('fx', 'cape')) for x in b) or n < 160 or (b[0].startswith('sk') and g.mat == 'cloth') or b[0].startswith(('pl', 'ring')):
            continue
        if n > 2500:
            thin(g, .60)


CARD = dict(clip='idle', frame=0, yaw=24, pitch=-6, zoom=1.30, shift=(-.03, .0))

if __name__ == '__main__':
    dress()
    if sys.argv[1:] and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 24, 3), ('body', -135, 50), ('body', 45, 50), ('head', 22, 2), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=480 if fr else 640)
    else:
        m.finish(card=CARD, ao_tint='#3a1c2a', ao=0 if '--draft' in sys.argv else .5)

"""Hollowmere, Knight Without a Grave: a tall, weary nobleman sealed in old jade plate. Cold fire burns inside his crowned helmet, long white
hair falls from under it, his torn cape thins into mist. The greatsword broke long ago; its missing half is jade flame.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape


class Knight(Human):
    """The card has a pose of its own, made after the export: card_pose() defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Knight('hollowmere', 'Hollowmere, Knight Without a Grave', H=2.6, build='m', deck='Undead', attribute='DARK', type='Warrior', level=6, role='medium',
           atk=2400, defense=1800, accent='#6dffc6', range='melee', reach=3.9,
           lore='He fell guarding a road that no longer leads anywhere, and no one was left to bury him. '
                'Half his sword lies under the hill; the other half still remembers the blow it owed.')
U = m.U
J0, J1, J2, J3 = '#0e2f29', '#2c6f60', '#5fae98', '#b4ead6'            # jade plate, dark to light
C0, C1 = '#103a31', '#327c69'                                          # cloth
OLD, OLD2 = '#d8b566', '#8a6a34'                                       # old gold, the trim
HAIR = ('#6f8f90', '#cfdfdd', '#ffffff')
FIRE, PALE, GEM = '#4dffb4', '#eafff6', '#54ffc0'
GLOW = 'glow:#4dffb4'
plate = lambda k0, k1, f: (lambda c: ramp([(0, k0), (1, k1)], f(c)))
m.hands(left=196, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U + _a * .08 * U, _a, _p)       # the shaft lies where the closed fingers really meet
_g, _a, _p = m.grip[1]
m.grip[1] = (_g - np.cross(_a, _p) * .145 * U - _p * .150 * U + _a * .08 * U, _a, _p)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, hi(c.arm + 3, 98.5 - c.z, c.z - 127)), .006, '#0b1715', None, mat='skin', relax=1)      # the dark suit, left out where the cuirass is closed


def flame(P, w, nrm=(0, -1, 0), c=((0, PALE), (.35, '#a4ffd9'), (1, '#2fdc9c')), sides=8, thick=.62):
    """A round lick of cold fire along a path: full near its foot, a soft point at the end."""
    P = spline(np.asarray(P, float), 5)
    q = np.linspace(0, 1, len(P))
    k = (np.sin(pi * np.clip(q, 0, 1) ** .62) ** .8 * .98 + .02) * (1 - .25 * q)
    k = np.maximum(k, .03)
    g = sweep(P, nrm, w * k, w * k * thick, 0, sides)
    g.col[:, :3] = ramp(c, g.t)
    return g.use(GLOW)


def gem(p, n, r=.05, tall=1.0, rays=0, bone='head', up=None, W=None):
    """A jade cabochon in a rolled setting, light enough to use many of."""
    n, R = unit(n), r * U
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    put = (lambda g: m.add(g, bone)) if W is None else (lambda g: m._put(g, np.tile(W, (len(g.v), 1))))
    s = 18 if r > .05 else 12
    put(lathe([(0, -.4 * R), (1.18 * R, -.4 * R), (1.32 * R, 0), (1.20 * R, .22 * R), (1.0 * R, .12 * R)], s, 1, 180).scale(1, tall, 1).aim(p, n, up).paint(OLD).use('metal'))
    g = lathe([(1.02 * R, .06 * R), (.92 * R, .32 * R), (.62 * R, .54 * R), (0, .66 * R)], s, 1, 180).scale(1, tall, 1)
    g.grad(tuple(np.array(rgb(GEM)) * .40), tuple(mix(GEM, '#ffffff', .35)), 'y')
    put(g.aim(p, n, up).use('gem'))
    put(ball((R * .16, R * .22, R * .05), 8, 4).move(-R * .30, R * .38 * tall, R * .54).aim(p, n, up).paint('#ffffff').use('glow:#ffffff'))
    for i in range(rays):
        a = 2 * pi * i / rays
        put(ball(R * .17, 8, 5).move(1.55 * R * cos(a), 1.55 * R * tall * sin(a), 0).aim(p, n, up).paint(OLD).use('metal'))


def line(srf, pts, off=.03, r=.008, back=False, mirror=False, taper=True, n=26, col=OLD):
    """Fine raised line work: a smooth curve through [(x, z)] in cm on a surface (the body m or a helmet F), evenly sampled."""
    q = spline(np.array(pts, float), 14)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    q = np.stack([np.interp(np.linspace(0, d[-1], n), d, q[:, j]) for j in (0, 1)], 1)
    for sx in ((1, -1) if mirror else (1,)):
        h = [srf.spot(sx * x, z, back) for x, z in q]
        h = [x for x in h if x is not None]
        P, N, W = (np.array([x[i] for x in h]) for i in range(3))
        for _ in range(4):
            N[1:-1] = (N[:-2] + N[2:] + 2 * N[1:-1]) / 4
            P[1:-1] = (P[:-2] + P[2:] + 2 * P[1:-1]) / 4
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        k = np.linspace(0, 1, len(P))
        g = cord(P + N * off * U, N, r * U * (np.minimum(1, .30 + 5 * np.minimum(k, 1 - k)) if taper else 1), .8, False, W, col, 6, 'metal')
        m._put(g, g.cordw)


def tendril(x, z, size, turn, coils=1.2, flip=1, lead=1.4):
    """Points of a tendril that rolls into a spiral at x, z; its stem leaves in the direction `turn`."""
    a = np.linspace(0, 2 * pi * coils, 20)
    R = size * (.16 + .84 * (a / a[-1]) ** 1.15)
    t = math.radians(turn) + flip * (a - a[-1])
    P = [(x + R[i] * cos(t[i]), z + R[i] * sin(t[i])) for i in range(20)]
    e, d = np.array(P[-1]), np.array([-sin(t[-1]), cos(t[-1])]) * flip
    return P + [tuple(e + d * size * lead * k + np.array([cos(t[-1]), sin(t[-1])]) * size * .5 * lead * k * k) for k in (.35, .7, 1.0)]


def ride(g, host):
    """A part that lies on another one moves exactly with it."""
    kd = KDTree(len(host.v))
    for i, v in enumerate(host.v):
        kd.insert(v, i)
    kd.balance()
    at = [kd.find(v)[1] for v in g.v]
    g.w = ('map', {k: np.broadcast_to(v, len(host.v))[at] for k, v in host.w[1].items()}, 0)
    m.add(g)


# ================================================================ helmet: a crown with cold fire burning inside
SH = dict(keel=.075, muzzle=.050, wide=.97, brow=.030, top=.52, jaw=.24)
F = m.helm((J0, J1, J2), eye=FIRE, trim=OLD, slant=.50, slit=1.05, brow_=(J1, J3), crest=False, holes=True, gem=None, **SH)
HS = _helm_shape(m, **SH)
line(F, [(0, 150.2), (0, 147.5), (0, 144.5), (0, 141.4)], .082, .012, n=16)
az = np.linspace(-pi, pi, 72, endpoint=False)
cel = lambda a: .44 - .10 * cos(a)                                      # the crown sits lower in the back
R_ = lambda a: np.stack([sin(a), -cos(a), 0 * a], -1)
B0, B1 = HS(az, cel(az)), HS(az, cel(az) + .24)
band = rings([B0 + R_(az) * .035 * U, B0 + R_(az) * .085 * U, (B0 + B1) / 2 + R_(az) * .098 * U, B1 + R_(az) * .095 * U + UP * .01 * U, B1 + R_(az) * .040 * U], False)
m.add(band.paint(J1).tint(J3, lambda v, n: smoothstep(n[:, 2], -.2, .9) * .7).use('bone'), 'head')
for P, r in ((B0 + R_(az) * .082 * U, .015), (B1 + R_(az) * .092 * U, .013)):
    m.add(cord(P, R_(az) + UP * .2, r * U, 1, True, None, OLD), 'head')
N_T = 11
for i in range(N_T):                                                    # tines: round-tipped spear leaves, tallest in front
    a = 2 * pi * i / N_T
    c_ = .5 + .5 * cos(a)
    o = HS(np.array(a), np.array(cel(a) + .12)) + R_(np.array(a)) * .088 * U
    r = R_(np.array(a))
    L = (.40 + .40 * c_ ** 2 - .10 * (i % 2)) * U
    d = unit(UP + r * (.26 - .10 * c_) + A(0, .10, 0))
    m.add(tone(petal(o, d, r, L, .185 * U, -10, bud(12, .6, .62, .40, .06), .030 * U, -.18, 10, 10, .014 * U), [(0, J1), (.55, J2), (1, J3)], J0, OLD, .15, J3, .07).use('bone'), 'head')
    gem(o + r * .030 * U + UP * .02 * U, r + UP * .25, .034 if i else .066, 1.45)
m.bone('blaze', m.HC + A(0, .02, .30) * U, m.HC + A(0, .06, 1.0) * U, 'head')
rnd = np.random.default_rng(3)
for i in range(8):                                                      # the fire inside
    a = 2 * pi * i / 7 + .3
    k = 0 if i == 7 else .20 + .05 * (i % 2)
    o = m.HC + (A(sin(a), -cos(a), 0) * k + A(0, .03, .40)) * U
    h = (.66 + .16 * (i % 3) if k else 1.05) * U
    lean = A(sin(a) * .10, .16 + .05 * (i % 2), 0) * U
    m.add(flame([o, o + UP * h * .33 + lean * .1, o + UP * h * .68 + lean * .9, o + UP * h + lean * 1.2], (.105 if k else .15) * U, (sin(a), -cos(a), .1)), 'blaze')
for q in (1, -1):                                                       # broad wings of plate swept back from the temples
    for k, (up1, L, wd, y0, z0) in enumerate(((.62, 1.18, .25, .02, .08), (.26, 1.02, .24, .06, -.03), (-.10, .80, .21, .09, -.14))):
        o = m.HC + A(q * .425, y0, z0) * U
        d, nr = unit(A(q * .22, 1, up1)), unit(A(q, .10, .22))
        m.add(tone(petal(o, d, nr, L * U, wd * U, -16, bud(10, .6, .7, .36, .06), .034 * U, -.20, 10, 16, .020 * U), [(0, J0), (.5, J1), (1, J2)], J0, OLD, .13, J3, .06).use('bone'), 'head')
    a_ = m.HC + A(q * .475, -.03, -.03) * U
    gem(a_, A(q, -.25, .1), .082, 1, 8)
# long white hair from under the helmet: a heavy fall down the back, a lock over each shoulder
nk = m.HC + A(0, .36, -.30) * U
m._tail('tail', [nk, nk + A(0, .20, -.28) * U, nk + A(.02, .38, -.95) * U, nk + A(-.05, .46, -1.75) * U, nk + A(.06, .60, -2.55) * U, nk + A(-.02, .86, -3.25) * U], .30 * U, HAIR, 4, 7)
for q in (1, -1):
    s_ = m.HC + A(q * .33, .18, -.36) * U
    m._tail('side' + ('L' if q > 0 else 'R'), [s_, s_ + A(q * .10, -.06, -.30) * U, s_ + A(q * .04, -.68, -.60) * U, s_ + A(q * -.02, -.98, -1.15) * U, s_ + A(q * .02, -1.02, -1.80) * U], .125 * U, HAIR, 11 + q, 4)

# ================================================================ body: a deep cuirass, ribbed waist, layered limbs
m.gorget((J0, J2), 2, OLD, high=140.8, wide=1.12, point=4.2)
bust = lambda c: 131 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 97, bust(c), c.trunk + 1, hi(c.ax - 11.5, 112 - c.z, c.z - 126)), .022, plate(J0, J1, lambda c: (c.z - 97) / 32), None, mat='bone')
m.shell(lambda c: lo(bust(c) - 2.0, c.z - 111.5 + .16 * np.maximum(8 - c.ax, 0) ** 1.35, 14.0 - c.ax, -c.y + 1), .078, lambda c: ramp([(0, J0), (.55, J1), (1, J2)], (c.z - 107) / 24), OLD, mat='bone', relax=16, trim_r=.013, hides=False)
m.shell(lambda c: lo(bust(c) - 2.0, c.z - 109.5, 14.0 - c.ax, c.y - 1), .070, lambda c: ramp([(0, J0), (.55, J1), (1, J2)], (c.z - 109) / 22), OLD, mat='bone', relax=16, trim_r=.013, hides=False)
dipf = lambda c: 2.6 * np.exp(-(c.ax / 6.5) ** 2) * smoothstep(-c.y, -2, 5)
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (98.0 + 4.7 * k) + dipf(c), (104.2 + 4.7 * k) - c.z - dipf(c), c.trunk + 2), .026 + .007 * k,
            plate(J0, J1, lambda c: .75 - c.y / 26), OLD, mat='bone', trim_r=.008, relax=6, hides=False)
# the sign: an empty arch, open below
arch_ = lambda s, z0, z1: [(s, z0), (s, (z0 + z1) / 2), (s, z1), (s * .72, z1 + s * .72), (0, z1 + s * 1.02), (-s * .72, z1 + s * .72), (-s, z1), (-s, (z0 + z1) / 2), (-s, z0)]
line(m, arch_(3.5, 113.4, 119.3), .104, .014, taper=False, n=30)
line(m, arch_(2.3, 113.6, 119.0), .102, .007, taper=False, n=30)
p, nn, w = m.spot(0, 117.0)
gem(p + nn * .090 * U, nn + A(0, 0, .15), .070, 1.55, W=w)
line(m, tendril(8.6, 118.6, 2.1, -60, 1.2, 1, 1.5), .094, .0085, mirror=True)
line(m, arch_(4.4, 113.0, 121.0), .094, .013, True, taper=False, n=30)
line(m, tendril(9.4, 119.5, 1.8, -60, 1.2, 1, 1.5), .090, .008, True, True)
p, nn, w = m.spot(0, 120.0, True)
gem(p + nn * .080 * U, nn, .080, 1.4, 10, W=w)
# arms
m.shell(lambda c: lo((c.up - .30) * 29, (.84 - c.up) * 29, c.arm + 1.5), .034, plate(J2, J0, lambda c: c.up), OLD, mat='bone', double=True)
m.shell(lambda c: lo((c.fo - .24) * 24, (1.02 - c.fo) * 24, c.arm), .030, plate(J2, J0, lambda c: (c.fo - .2) / .8), OLD, mat='bone', lift=lambda c: .060 * smoothstep(c.fo, .70, .26), double=True)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.P['elbow'] * [q, 1, 1]
    ow = unit(A(q * .55, 1, .10))
    g = lathe([(0, .175 * U), (.075 * U, .160 * U), (.145 * U, .100 * U), (.175 * U, .020 * U), (.160 * U, -.01 * U), (0, .03 * U)], 32, 2, 180)
    m.add(g.aim(o + ow * .02 * U, ow, UP).paint(J1).tint(J3, lambda v, n: smoothstep(n[:, 2], 0, 1) * .6).use('bone'), 'fore' + n_)
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    m.add(cord(np.stack([.176 * U * cos(t), .176 * U * sin(t), 0 * t + .015 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), .013 * U, 1, True, None, OLD).aim(o + ow * .02 * U, ow, UP), 'fore' + n_)
    gem(o + ow * .195 * U, ow, .042, bone='fore' + n_)
    for k, aa in enumerate((-.8, .8, 0)):                               # flared leaves on the gauntlet
        a0 = m.limb('fore' + n_, np.array([.92]), np.array([aa + pi / 2]), np.array([.055 * U + .012 * U * (k == 2)]))[0]
        a1 = m.limb('fore' + n_, np.array([.10]), np.array([aa + pi / 2]), np.array([.15 * U]))[0]
        nr = unit(a0 - (m.P['wrist'] * [q, 1, 1] * .85 + m.P['elbow'] * [q, 1, 1] * .15))
        m.add(tone(petal(a0, a1 - a0, nr, (.66 + .16 * (k == 2)) * U, .30 * U, 2, bud(10, .6, .45, .45, .05), .024 * U, -.22, 10, 14, .012 * U), [(0, J0), (.6, J1), (1, J2)], J0, OLD, .13, J3, .05).use('bone'), 'fore' + n_)
# legs
m.shoes(J1, '#0b1715', shaft=.22, trim=OLD)
m.shell(lambda c: lo((c.th - .16) * 40, (.84 - c.th) * 40, c.leg + 3), .034, plate(J2, J0, lambda c: c.th), OLD, mat='bone', double=True)
m.shell(lambda c: lo((c.sh - .05) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.94 - c.sh) * 37, c.leg), .048, plate(J2, J0, lambda c: c.sh), OLD, mat='bone', double=True)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.15]), np.array([0.]), np.array([.060 * U]))[0]
    for k, (aa, L, up_) in enumerate(((-.75, .46, 1), (.75, .46, 1), (0, .66, 1), (0, .74, -1))):
        d = (UP * cos(aa) + A(1, 0, 0) * sin(aa)) * up_
        m.add(tone(petal(o - UP * .05 * U * up_ - FRONT * (.014 * (k < 2)), d, FRONT, L * U, (.34 if up_ > 0 else .26) * U, -8 if up_ > 0 else 10, bud(10, .6, .5, .42, .05), .026 * U, -.24, 14, 26 if up_ > 0 else 0, .012 * U),
                   [(0, J0), (.6, J1), (1, J2)], J0, OLD, .13, J3, .05).use('bone'), 'shin' + n_)
    gem(o + FRONT * .050 * U, FRONT + UP * .1, .060, 1.2, bone='shin' + n_)

for q in (1, -1):                                                       # a gold ridge down each greave and thigh, with a tendril beside it
    n_ = '.L' if q > 0 else '.R'
    for nm, t0, t1, of in (('shin', .36, .88, .066), ('thigh', .30, .78, .050)):
        for a0, a1, r_ in ((0, 0, .010), (-.42, -.10, .006), (.42, .10, .006)):
            t = np.linspace(t0 + (.04 if a0 else 0), t1 - (.08 if a0 else 0), 9)
            P = m.limb(nm + n_, t, np.linspace(a0, a1, 9), np.full(9, of * U))
            for _ in range(2):
                P[1:-1] = (P[:-2] + P[2:] + 2 * P[1:-1]) / 4
            k = np.linspace(0, 1, 9)
            m.add(cord(P, FRONT, r_ * U * np.minimum(1, .35 + 5 * np.minimum(k, 1 - k)), .8, False, None, OLD), nm + n_)

# ================================================================ cloth: a split coat, a tabard with the empty arch, plates at the hip, the cape
torn = lambda x, n, d: 1 - d * (.5 + .5 * sin(x * n) * cos(x * n * .37 + 1.1))
m.skirt(100.5, 3.75, .80, gap=1.5, pleats=8, col=(C0, C1), inside='#0a211d', trim=OLD, off=.08, deep=.060, nb=12, seg=71,
        hem=lambda a: (.74 + .28 * float(smoothstep(abs(a), .8, 1.6)) - .34 * float(smoothstep(abs(a), 1.9, 2.7))) * torn(a, 6.5, .13))
n0 = len(m.parts)
m.panel(0, 99.5, 2.75, .74, (C0, C1), trim=OLD, inside='#0a211d', off=.14, tip=.8)
host = m.parts[n0]
po = m.torso(np.zeros(1), 99.5, np.array([.14 * U]))[0]
py = lambda q: po[1] - .18 * U * (1 - (1 - q) ** 1.7) - .028 * U
for s, r_, z0, z1 in ((.20, .014, 1.62, .98), (.125, .008, 1.60, .98)):
    pts = spline(np.array([(s, z0), (s, (z0 + z1) / 2), (s, z1), (s * .72, z1 - s * .72), (0, z1 - s * 1.02), (-s * .72, z1 - s * .72), (-s, z1), (-s, (z0 + z1) / 2), (-s, z0)]), 4)
    P = np.array([(x * U, py(d / 2.75) + .05 * U * (x / .37) ** 2, po[2] - d * U) for x, d in pts])
    ride(cord(P, FRONT, r_ * U, .8, False, None, OLD), host)
for i, (aa, L, W_) in enumerate(((-.95, .84, .60), (.95, .84, .60), (-1.65, 1.0, .62), (1.65, 1.0, .62), (-2.4, .84, .60), (2.4, .84, .60))):
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    for k in (1, 0):
        o = m.torso(np.array([aa]), 101.0, np.array([(.13 + .035 * (1 - k)) * U]))[0]
        m.add(tone(petal(o - UP * .30 * U * k + r_ * .10 * U * k, -UP + r_ * .40, r_, L * U * (.80 if k else .72), W_ * U, 8, bud(10, .75, .50, .45, .05), .028 * U, -.20, 10, 14, .012 * U),
                   [(0, J0), (.75, J1), (1, '#4a9482')], J0, OLD, .10, J2, .05).use('bone'), b)
    gem(o - UP * .13 * U + r_ * .062 * U, r_ + UP * .3, .038, bone=b)
m.belt(101.0, .105, .080, '#12352e', trim=OLD, tilt=0, thick=.034, mat='bone')
f_ = m.torso(np.zeros(1), 101.0, np.array([.150 * U]))[0]
gem(f_, FRONT, .105, 1.2, 10, 'hips')
MIST = '#c4f7e4'
tongues = lambda u: 1.0 - .13 * (.5 - .5 * cos(u * pi * 5))
n0 = len(m.parts)
m.cape((C0, C1), 5.20, 1.30, 1.30, 5, MIST, 132, inside='#0c2a25', bones=5, hem=tongues, off=.42,
       pattern=lambda u, q: float(smoothstep(q, .58 + .08 * sin(u * 9), 1.02)) * .85)
host = m.parts[n0]
hem_ = host.v[-2 - 148 * 1:-2][:73]                                       # its lowest outer row
for i in range(9):                                                      # the hem goes on as broad licks of mist, all drifting one way
    k_ = int(4 + 64 * i / 8)
    e = hem_[k_]
    L = (.55 + .20 * ((i * 5) % 4) / 3) * U
    dx = .13 * U
    P = spline([e + UP * .95 * U - A(0, .06, 0) * U, e + UP * .30 * U + A(0, .02, 0) * U, e + A(dx * .2, .07 * U, -L * .30), e + A(dx * .9, .16 * U, -L * .70), e + A(dx * 2.2, .22 * U, -L)], 4)
    q = np.linspace(0, 1, len(P))
    P[:, 2] = np.maximum(P[:, 2], .06 * U)
    k = np.maximum(sin(pi * q ** 1.15) ** .8, .03)
    g = sweep(P, A(0, 1, .25), .20 * U * k, .024 * U * k, 0, 8)
    g.col[:, :3] = ramp([(0, '#4f9c88'), (.45, '#8fd6bd'), (1, '#d9fff0')], g.t)
    ride(g.use('cloth'), host)


# ================================================================ shoulders: great layered guards on bones of their own, modelled over a hanging arm
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    c = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n_, c, c + A(q * .3, 0, 0) * U, 'chest')
    prev = None
    for k in (3, 2, 1, 0):                                              # lames from the lowest to the great dome
        R = (.60 - .055 * k) * U
        e = unit(A(q * (.70 + .16 * k), -.05, .72 - .20 * k))
        o = c + A(q * (.03 + .055 * k), 0, -.02 - .165 * k) * U
        a1 = 1.30
        v = np.linspace(0 if k == 0 else .62, a1, 9 if k == 0 else 7)
        pf = [(R * sin(x), R * .80 * cos(x)) for x in v] + [((R - .035 * U) * sin(x), (R - .035 * U) * .80 * cos(x)) for x in v[::-1][:4]]
        g = lathe(pf, 30, 1, 180)
        h = smoothstep(g.v[:, 2], R * .8 * cos(a1), R * .8)
        g.col[:, :3] = ramp([(0, J0), (.45, J1), (1, J2)], h)
        m.add(g.aim(o, e, FRONT).use('bone'), pad)
        t = np.linspace(0, 2 * pi, 30, endpoint=False)
        for x, w_ in ((a1, .018),) + (((1.08, .007),) if k == 0 else ()):
            P = np.stack([R * sin(x) * cos(t), R * sin(x) * sin(t), np.full(30, R * .80 * cos(x))], 1)
            m.add(cord(P, np.stack([cos(t), sin(t), 0 * t + .5], 1), w_ * U, 1, True, None, OLD).aim(o, e, FRONT), pad)
        if k == 0:
            top = o + e * R * .80
            for yaw in (-1, 1):                                         # a sickle of plate either side of the stone, and one broad blade that sweeps out and up
                d = unit(A(q * .75, yaw * .85, .10))
                m.add(tone(petal(top - e * .03 * U + d * .08 * U, d, e, .66 * U, .30 * U, 72, bud(10, .55, .45, .45, .05), .034 * U, -.20, 10, 0, .016 * U), [(0, J1), (.6, J2), (1, J3)], J0, OLD, .14, J3, .05).use('bone'), pad)
            d = unit(A(q, .10, .22))
            m.add(tone(petal(top - e * .04 * U - d * .08 * U, d, unit(UP - A(q, 0, 0) * .35), 1.22 * U, .50 * U, 20, bud(10, .5, .46, .42, .05), .044 * U, -.26, 10, 34, .026 * U), [(0, J0), (.5, J1), (1, J2)], J0, OLD, .12, J3, .05).use('bone'), pad)
            gem(top + e * .045 * U, e, .098, 1.0, 10, pad)

# ================================================================ the greatsword, built along the grip of the right hand
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Q = lambda *q: np.array([B(*x) for x in q])
m.bone('sword', B(0, 0, .30), B(0, 0, 2.6), 'hand.R')
m.bone('fire', B(0, 0, 2.75), B(0, 0, 5.5), 'sword')
one = lambda g, b='sword': m.add(g, b)
one(rod(Q((0, 0, -.98), (0, 0, .34)), .046 * U).paint('#12352e').use('skin'), 'hand.R')
h = np.linspace(0, 1, 70)
one(cord(g_ + np.outer(.049 * U * cos(h * 46), side) + np.outer(.049 * U * sin(h * 46), pn) + np.outer((-.92 + 1.18 * h) * U, ax), np.outer(cos(h * 46), side) + np.outer(sin(h * 46), pn), .009 * U, 1, False, None, OLD), 'hand.R')
one(lathe([(0, .10 * U), (.07 * U, .09 * U), (.125 * U, .03 * U), (.135 * U, -.03 * U), (.095 * U, -.10 * U), (.05 * U, -.13 * U), (0, -.14 * U)], 28, 2, 180).aim(B(0, 0, -1.02), ax, side).paint(OLD).tint(OLD2, lambda v, n: smoothstep(-(n @ ax), 0, 1) * .6).use('metal'), 'hand.R')
for s_ in (1, -1):
    gem(B(0, s_ * .125, -1.05), pn * s_, .052, bone='hand.R', up=ax)
for s_ in (1, -1):                                                      # the guard: two wings that sweep towards the blade
    for k, (L, W_, dz, zz) in enumerate(((1.12, .27, .16, .38), (.62, .17, 1.9, .46))):
        d = unit(side * s_ + ax * dz)
        one(tone(petal(B(s_ * .05, 0, zz), d, pn, L * U, W_ * U, 0, bud(10, .5, .4, .55, .06), .070 * U, 0, 14, 0, .012 * U), [(0, J0), (.5, J1), (1, J2)], None, OLD, .18, J3, .07).use('bone'))
one(lathe([(0, .0), (.10 * U, .0), (.155 * U, .05 * U), (.165 * U, .12 * U), (.12 * U, .20 * U), (0, .22 * U)], 28, 2, 180).aim(B(0, 0, .28), ax, side).paint(OLD).use('metal'))
for s_ in (1, -1):
    gem(B(0, s_ * .155, .40), pn * s_, .082, 1.3, 8, 'sword', ax)
# the steel half: broad, with a raised spine, a groove of runes and a round-toothed break
zb = 3.0
z = np.linspace(0, 1, 16)
wd = lambda z_: .245 + .035 * (1 - z_) ** 3 - .012 * sin(pi * z_)
rows = []
teeth = lambda x: zb + .20 * sin(x * 9 + .6) * (1 - .3 * abs(x)) - .16 * x
xs = np.linspace(-1, 1, 21)
prof = lambda x: .012 + .042 * (1 - abs(x) ** 1.7) ** .8
front, back = [], []
for t in z:
    zz = [.42 + (teeth(x) - .42) * t for x in xs]
    front.append(np.array([B(x * wd(t), prof(x), v) for x, v in zip(xs, zz)])); back.append(np.array([B(x * wd(t), -prof(x), v) for x, v in zip(xs, zz)]))
steel = rings([np.vstack([a, b[::-1]]) for a, b in zip(front, back)], True)
x_ = (steel.v - g_) @ side / U
steel.col[:, :3] = ramp([(0, '#f4fffb'), (.16, '#d3efe6'), (.26, '#8cc7b7'), (1, '#4f9c8a')], (1 - np.abs(x_) / .245))
one(steel.tint('#aaffdd', smoothstep((steel.v - g_) @ ax / U, 2.3, 3.05) * .75).use('bone'))
for s_ in (1, -1):
    one(cord(Q(*[(0, s_ * .054, v) for v in np.linspace(.62, 2.62, 16)]), pn * s_, .012 * U, 1, False, None, OLD))
    for k in range(4):                                                  # links along the spine, even and clean
        t = np.linspace(0, 2 * pi, 18, endpoint=False)
        zc = .95 + .46 * k
        one(cord(np.array([B(.060 * cos(a), s_ * .060, zc + .17 * sin(a)) for a in t]), pn * s_, .010 * U, 1, True, None, '#8dffd2' if k % 2 else OLD, mat='metal'))
# the missing half: one broad flame in the shape of the blade, licks that leave its edges
def blade_fire(w0, z0, z1, th, cols, sway=0.0):
    t = np.linspace(0, 1, 30)
    c_ = np.array([B(sway * sin(v * 6) * v, 0, z0 + (z1 - z0) * v) for v in t])
    tip = np.clip((t - .70) / .30, 0, 1)
    w = w0 * U * np.maximum(1 - tip ** 1.7, .03) * np.minimum(1, .55 + t * 5) * (1 + .035 * sin(t * 15))
    g = sweep(c_, pn, w, th * U * np.minimum(1, w / (w0 * U) + .1), 0, 14)
    g.col[:, :3] = ramp(cols, np.abs(g.u) * .80 + .20 * g.t)
    return g.use(GLOW)
m.add(blade_fire(.240, 2.78, 5.75, .058, [(0, '#ffffff'), (.30, PALE), (.72, '#7fffd0'), (1, FIRE)], .05), 'fire')
for i in range(6):                                                      # long licks that leave the edges and lean back towards the tip
    s_ = 1 if i % 2 else -1
    v = 2.72 + .40 * i
    k = 1 - .07 * i
    m.add(flame([B(s_ * .15, 0, v), B(s_ * .30 * k, .02 * s_, v + .30), B(s_ * .35 * k, 0, v + .66), B(s_ * .25 * k, 0, v + 1.10)], .085 * k * U, pn, ((0, '#b4ffe2'), (.4, '#6affc6'), (1, '#2fd79a')), 10, .5), 'fire')

# ================================================================ posture
def arms(p, at, along, palm=(1, 0, 0), left=None, lp=(.9, .5, -.6), rp=(-.9, .6, -.7), two=None):
    """The sword hand at `at`, the blade along `along`. left: the free hand; two: how far down the grip the left hand holds."""
    m.hold(p, -1, at, along, palm, rp)
    if two is not None:
        m.hold(p, 1, np.asarray(at, float) - unit(along) * two * U, along, tuple(-np.asarray(palm, float)), lp)
    elif left is not None:
        m.place(p, 'arm.L', left, lp)
    return p


READY = arms(m.stand(1, 4, 1.10, -14), A(-.56, -.36, 1.22), (-.30, -.62, -.72), (.9, -.35, 0), A(.44, -.20, 1.22))
READY['head'] = (-15, -3, -10)                                           # chin up: the eyes show from above
m.stance(READY)
REST = {n: m._D(READY, 'chest').to_quaternion().inverted() @ m._D(READY, 'upper' + n).to_quaternion() for n in ('.L', '.R')}


def pads(a, f):
    """The shoulder guards take a part of the turn of the arm under them."""
    for n in ('.L', '.R'):
        q = a.d('chest').to_quaternion().inverted() @ a.d('upper' + n).to_quaternion() @ REST[n].inverted()
        a._set('pad' + n, Quaternion().slerp(q if q.w > 0 else -q, .42))


# ================================================================ effects
def tongue(P, w, sides=8):
    """Fire that stands on the ground: broad at its foot, a soft point at the top."""
    P = spline(np.asarray(P, float), 4)
    q = np.linspace(0, 1, len(P))
    k = np.maximum((1 - q ** 1.5) ** .85 * (1 + .16 * sin(q * 9)), .03)
    g = sweep(P, (0, -1, .1), w * k, w * k * .6, 0, sides)
    g.col[:, :3] = ramp([(0, '#1fae7c'), (.30, '#6dffc6'), (.65, '#eafff6'), (1, FIRE)], g.t)
    g.col[:, 3] = .95 * smoothstep(g.t, -.05, .16)
    return g.use('fx')


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


S0, S1 = unit(A(-.80, -.30, -.52)), unit(A(.28, -.88, .40))               # the blade at the start of the cut and at the blow
E2 = unit(S1 - S0 * (S1 @ S0))


def slash(C, R, w, a0, a1, cols, al=.95, n=44):
    """A crescent of cold fire along the path of the blade about C: thin at both ends, the bright edge outside, a soft wave along its back."""
    v, f, c = [], [], []
    for i, t in enumerate(np.linspace(0, 1, n + 1)):
        a = math.radians(a0 + (a1 - a0) * t)
        d = S0 * cos(a) + E2 * sin(a)
        k = max(sin(pi * t ** 1.25), 0) ** .75 * (1 + .14 * sin(t * 30))
        for r, cc, x in ((R - w * k, cols[2], 0), (R - w * k * .62, cols[2], .62), (R - w * k * .24, cols[1], .92), (R - w * k * .06, cols[0], 1), (R, cols[1], .9)):
            v.append(C + d * r); c.append((*rgb(cc), x * al * min(1, .12 + 2.4 * t)))
    for i in range(n):
        for j in range(4):
            q = i * 5 + j
            f.append((q, q + 5, q + 6, q + 1))
    return Geo(np.array(v, float), f, np.array(c), mat='fx', sharp=180)


CUT = A(.05, -1.72, 1.42)                                                # the hands, about which the sword turns
for k, (R, w, al, a0, a1) in enumerate(((2.02, .92, .97, -6, 168), (1.50, .30, .85, 6, 150), (2.24, .20, .9, 14, 176))):
    n = fxb(f'fx_cut{k}', CUT)
    m.add(slash(CUT, R, w, a0, a1, ('#ffffff', '#9dffdc', '#25c98f'), al), n)
END = A(.10, -3.90, 1.35)
fxb('fx_star', END)
m.add(star(1.45, 6, .11, '#ffffff', '#6dffc6').aim(END, (0, .6, 1), UP), 'fx_star')
for k, r in enumerate((1.0, .72)):
    fxb(f'fx_ring{k}', A(END[0], END[1], .05))
    m.add(disc_ring(r, .20, 48, '#eafff6', '#2fd79a', .95, 0).move(END[0], END[1], .05 + .01 * k), f'fx_ring{k}')
WALL = []
for i in range(7):                                                      # tongues of fire that stand up along the path of the sword
    y = -1.70 - .42 * i
    n = fxb(f'fx_fire{i}', A(.10 * sin(i * 2.1), y, .02))
    h = 1.20 - .10 * abs(i - 4)
    o = A(.10 * sin(i * 2.1), y, .0)
    for j, (x, s_) in enumerate(((0, 1.0), (-.20, .60), (.21, .70))):
        m.add(tongue([o + A(x * .8, 0, 0), o + A(x * 1.2, .02, h * s_ * .35), o + A(x * 1.25 + .06, .07, h * s_ * .70), o + A(x * 1.6, .20, h * s_)], .15 * s_ + .02), n)
    WALL.append(n)
# defence: an arch of cold light, the grave he never had, and bands of mist that take him from the feet up
ARC = A(0, -1.18, 0)
fxb('fx_arch', ARC)
ap = lambda s, h, n=26: np.array([(s, 0, .03), (s, 0, h * .5)] + [(s * cos(t), 0, h + s * 1.15 * sin(t)) for t in np.linspace(0, pi, n)] + [(-s, 0, h * .5), (-s, 0, .03)])
for s_, w_, al in ((1.18, .20, .97), (.90, .07, .9)):
    P = ap(s_, 1.62 if s_ > 1 else 1.58)
    c_ = A(0, 0, 1.1)
    d = unit(P - c_) if False else (P - c_) / np.linalg.norm(P - c_, axis=1, keepdims=True)
    v = np.vstack([P - d * w_ / 2, P - d * w_ * .2, P + d * w_ * .2, P + d * w_ / 2]) + ARC
    k = len(P)
    c = np.vstack([np.tile([*rgb(x), y * al], (k, 1)) for x, y in (('#2fd79a', .8), ('#f2fffa', 1), ('#f2fffa', 1), ('#2fd79a', .8))])
    m.add(Geo(v, [(r * k + i, r * k + i + 1, (r + 1) * k + i + 1, (r + 1) * k + i) for r in range(3) for i in range(k - 1)], c, mat='fx', sharp=180), 'fx_arch')
an_ = np.linspace(0, pi, 40)                                               # its face: a clear pane, brighter towards the edge
X, Z = .88 * cos(an_), 1.58 + .88 * 1.15 * sin(an_)
v, c = [], []
for q, cc, al in ((0, '#1d9c76', .10), (.45, '#1d9c76', .22), (.80, '#2fd79a', .40), (1, '#8dffd6', .66)):
    v.append(np.stack([X, 0 * X, .03 + (Z - .03) * q], 1) + ARC); c.append(np.column_stack([np.tile(rgb(cc), (40, 1)), np.maximum(al, .60 * np.abs(cos(an_)) ** 5)]))
m.add(Geo(np.vstack(v), [(r * 40 + i, r * 40 + i + 1, (r + 1) * 40 + i + 1, (r + 1) * 40 + i) for r in range(3) for i in range(39)], np.vstack(c), mat='fx', sharp=180), 'fx_arch')
BAND = []
for i in range(4):
    n = fxb(f'fx_mist{i}', A(0, 0, .02))
    t = np.linspace(0, 1, 64)
    an = 2 * pi * (.92 * t + i * .27)
    r_ = (.88 - .10 * i) * (1 - .18 * t)
    P = np.stack([r_ * sin(an), -r_ * cos(an) + .02, .14 + .33 * i + .42 * t + .06 * sin(an * 2 + i)], 1)
    O_ = np.stack([sin(an), -cos(an), 0 * an], 1)
    k = np.maximum(sin(pi * t ** .8), 0) ** .8 * (1 + .14 * sin(t * 26 + i)) * .15 + .003
    v, c = [], []
    for u, cc, al in ((-1, '#2fd79a', 0), (-.45, '#2fd79a', .62), (.25, '#b8ffe4', .85), (.62, '#ffffff', .95), (.82, '#8dffd6', .9), (1, '#2fd79a', .75)):
        v.append(P + np.outer(k * u, UP * .85) - O_ * (k * u * .5)[:, None] + O_ * (.03 * (1 - u * u)))
        c.append(np.column_stack([np.tile(rgb(cc), (64, 1)), al * np.clip(np.minimum(t, 1 - t) * 7, 0, 1)]))
    m.add(Geo(np.vstack(v), [(r * 64 + j, r * 64 + j + 1, (r + 1) * 64 + j + 1, (r + 1) * 64 + j) for r in range(5) for j in range(63)], np.vstack(c), mat='fx', sharp=180), n)
    BAND.append(n)
fxb('fx_ward', A(0, 0, .03))
m.add(disc_ring(1.35, .24, 52, '#eafff6', '#2fd79a', .95, 0).move(0, 0, .03), 'fx_ward')

# ================================================================ moves
BREATH = arms(m.stand(1, 6, 1.10, -4), A(-.57, -.37, 1.245), (-.32, -.60, -.70), (.9, -.35, 0), A(.45, -.21, 1.25))
BREATH['hips']['loc'] = (.11 * U, 0, -.040 * U); BREATH['chest'] = (-1.5, 5, 7); BREATH['head'] = (-17, -2, 0)
flick = lambda L: {f: dict(rot=(0, 0, 0), scale=(1 + .06 * math.sin(2 * pi * f / 15), 1 + .13 * math.sin(2 * pi * f / 15 + 1), 1 + .06 * math.sin(2 * pi * f / 15))) for f in range(0, L + 1, 3)}


def burn(K, L, base=None):
    for f, v in flick(L).items():
        K.setdefault(f, {})['blaze'] = v
        w = 1 if base is None else float(pchip(sorted(base), [base[k] for k in sorted(base)], float(f)))
        g = 1 + .07 * math.sin(2 * pi * f / 15 + 2)
        K[f]['fire'] = dict(scale=(w * g, w * (1 + .05 * math.sin(2 * pi * f / 15)), w * g))
    return K


m.play('idle', 90, {0: READY, 45: BREATH}, burn(m.blink({}, 34, 76), 90), pads, loop=True, step=3)

ATT, HIT = 70, 32
DRAG = arms(m.fight(1, .30, .90, 30, 10, (0, .15)), A(-.62, .34, 1.02), (-.42, .82, -.42), (0, -.3, -1), A(.42, -.52, 1.42), (.8, .2, -.8), (-1, .4, -.3))
RUN = arms(m.fight(1, .42, 1.10, 40, 16, (0, -1.10)), A(-.66, -.10, .98), (-.42, .84, -.34), (0, -.3, -1), A(.46, -.92, 1.40), (.8, .2, -.8), (-1, .4, -.3))
LOW = arms(m.fight(-1, .72, 1.25, -8, 18, (0, -3.10)), A(-.46, -1.36, .92), (-.72, -.40, -.56), (.5, -.9, 0), None, (.9, .3, -.7), (-1, .3, -.4), .62)
RISE = arms(m.fight(-1, .42, 1.30, 26, 2, (0, -3.70)), A(.12, -1.90, 1.62), (.30, -.86, .46), (.9, .3, .1), None, (.9, .1, -.7), (-1, .2, 0), .62)
HIGH = arms(m.fight(-1, .26, 1.25, 40, -6, (0, -3.72)), A(.34, -1.42, 2.12), (.52, .22, .84), (.8, .1, -.5), None, (.9, -.2, -.5), (-1, .2, 0), .62)
KEEP = arms(m.fight(-1, .30, 1.25, 38, -4, (0, -3.70)), A(.34, -1.44, 2.08), (.55, .16, .82), (.8, .1, -.5), None, (.9, -.2, -.5), (-1, .2, 0), .62)
BACK = arms(m.fight(1, .22, .80, 20, 4, (0, -1.0)), A(-.52, -.72, 1.26), (-.35, -.62, -.62), (.9, -.35, 0), A(.46, -.56, 1.30))
K = m.blink({}, 60)
for k in range(3):
    show(K, f'fx_cut{k}', (HIT - 4 + k, .55, (0, 0, -.35), (0, 0, 0)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 7 + k, 1.10, (0, -.12, .10), (0, 0, 0)), (HIT + 12 + k, .02, (0, -.2, .3), (0, 0, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.1), (HIT + 8, .02))
show(K, 'fx_ring0', (HIT, .2), (HIT + 6, 1.5), (HIT + 12, 2.0), (HIT + 15, .02))
show(K, 'fx_ring1', (HIT + 3, .2), (HIT + 10, 1.5), (HIT + 17, .02))
for i, n in enumerate(WALL):
    t0 = HIT - 6 + i
    show(K, n, (t0, (.3, .3, .1)), (t0 + 4, (1.05, 1.05, 1.20)), (t0 + 10, (.95, .95, 1.0)), (t0 + 17, (.05, .05, .02)))
m.play('attack', ATT, {9: DRAG, 13: DRAG, 21: RUN, 27: LOW, HIT: RISE, HIT + 5: HIGH, HIT + 15: KEEP, 59: BACK}, burn(K, ATT, {0: 1, 12: .9, 24: 1.12, HIT: 1.25, HIT + 14: 1.1, ATT: 1}), pads, hit=HIT)

DEF, GA, GB = 66, 14, 47
LIFT = arms(m.stand(1, 0, 1.15, 0), A(-.02, -.56, 1.92), (0, .04, -1), (1, .2, 0), None, (.9, .4, -.3), (-.9, .4, -.3), -.38)
PLANT = arms(m.stand(1, 0, 1.45, 0, at=(0, .15)), A(0, -.56, 1.66), (0, -.04, -1), (1, .2, 0), None, (.9, .5, -.3), (-.9, .5, -.3), -.38)
PLANT['chest'] = (6, 3, 2); PLANT['head'] = (8, -2, 0); PLANT['hips']['loc'] = (.10 * U, .15 * U, -.16 * U)
PLANT = arms(PLANT, A(0, -.56, 1.66), (0, -.04, -1), (1, .2, 0), None, (.9, .5, -.3), (-.9, .5, -.3), -.38)
SHOVE = arms(m.stand(1, 0, 1.45, 0, at=(0, .15)), A(0, -.54, 1.64), (0, -.08, -1), (1, .2, 0), None, (.9, .5, -.3), (-.9, .5, -.3), -.38)
SHOVE['chest'] = (11, 3, 2); SHOVE['head'] = (12, -2, 0); SHOVE['hips']['loc'] = (.10 * U, .30 * U, -.24 * U)
SHOVE = arms(SHOVE, A(0, -.54, 1.64), (0, -.08, -1), (1, .2, 0), None, (.9, .5, -.3), (-.9, .5, -.3), -.38)
K = m.blink({}, 27, 57, shut=.35)
show(K, 'fx_arch', (GA - 3, (.9, .9, .05)), (GA + 4, (1.02, 1.02, 1.06)), (GA + 8, 1.0), (27, .97), (32, 1.06), (GB, 1.0), (GB + 7, (.9, .9, .02)))
show(K, 'fx_ward', (GA - 2, .1), (GA + 4, 1.05), (27, 1.0), (32, 1.18), (GB, 1.0), (GB + 6, .02))
for i, n in enumerate(BAND):
    show(K, n, (GA - 3 + 2 * i, .5, (0, 0, -.2), (0, 0, -60)), (GA + 4 + 2 * i, 1.04, (0, 0, 0), (0, 0, 0)), (30, 1.08, (0, 0, .03), (0, 0, 60 + 14 * i)), (GB, 1.0, (0, 0, 0), (0, 0, 130 + 14 * i)), (GB + 8, .04, (0, 0, .3), (0, 0, 190)))
m.play('defend', DEF, {6: LIFT, GA - 2: PLANT, 25: PLANT, 29: SHOVE, 35: PLANT, GB: PLANT}, burn(K, DEF, {0: 1, GA: .35, GB: .35, DEF: 1}), pads, guard=(GA, GB))


# ================================================================ summon: he kneels at the broken blade; the crown catches fire, he rises, and the lost half burns again
def kneel(head):
    p = m.stand(1, 0, 1.1, 0)
    p['hips'] = dict(rot=(10, 0, 4), loc=(0, .10 * U, -1.62 * U))
    p['spine'] = (8, 0, -2); p['chest'] = (8, 0, -2); p['neck'] = (head * .4, 0, 0); p['head'] = (head * .6, 0, 0)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.40 * U, -.62 * U, an), (.25, -1, .5), 10)
    m.place(p, 'leg.R', (-.36 * U, 1.42 * U, an + .16 * U), (-.15, -1, -.35), quat((58, 0, -8)))
    return arms(p, A(0, -.62, 1.05), (0, .06, -1), (1, .2, 0), None, (.9, .5, -.2), (-.9, .5, -.2), -.38)


BOW, LOOK = kneel(34), kneel(-16)
DRAWN = arms(m.stand(1, 2, 1.10, -6), A(-.44, -.62, 1.62), (-.22, -.30, .93), (.9, -.35, .1), A(.48, -.34, 1.26))
DRAWN['head'] = (-14, -3, -6); DRAWN['chest'] = (-5, 5, 3)
K, SUM = {}, 60
for f in (0, 13):
    for e in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e] = dict(scale=(1, .05, 1))
for f, k in ((19, 1.5), (28, 1.0), (SUM, 1.0)):
    for e in ('eye.L', 'eye.R'):
        K.setdefault(f, {})[e] = dict(scale=(1, k, 1))
burn(K, SUM, {0: .02, 24: .02, 34: .55, 40: 1.25, 48: 1.05, SUM: 1})
for f in list(K):
    if 'blaze' in K[f]:
        k = float(pchip([0, 12, 21, 30, SUM], [.05, .05, 1.35, 1.1, 1.0], float(f)))
        K[f]['blaze'] = dict(rot=(0, 0, 0), scale=tuple(k * x for x in K[f]['blaze']['scale']))
show(K, 'fx_ward', (14, .1), (22, .95), (40, 1.05), (46, 1.22), (51, .02))
for i, n in enumerate(WALL):
    a_ = 2 * pi * (i + .5) / 7
    at_ = tuple(A(1.22 * sin(a_), -1.22 * cos(a_), .02) - m.bones[n][0])
    show(K, n, (18 + i, (.3, .3, .05), at_), (25 + i, (.60, .60, .62), at_), (40, (.66, .66, .72), at_), (49, (.05, .05, .02), at_))
m.play('summon', SUM, {0: BOW, 13: BOW, 20: LOOK, 24: LOOK, 37: DRAWN, 43: DRAWN, SUM: READY}, K, pads)


def card():
    """Sword up beside him, the wind in cloak and hair."""
    p = arms(m.fight(1, .24, .95, 26, 3), A(-.62, -.52, 1.50), (-.50, -.22, .86), (.9, -.45, .1), A(.56, -.62, 1.16), (.9, .5, -.5), (-.9, .5, -.6))
    p['head'] = (-1, 3, 12)
    K = {4: {}}
    for n, a_ in (('capeL', 9), ('capeM', 8), ('capeR', 7)):
        for i in range(5):
            K[4][f'{n}{i + 1}'] = (7 - i, -a_ + (3 if i % 2 else -3), 0)
    for i in range(3):
        K[4][f'tail{i + 1}'] = (10, -16 + 9 * i, 0)
    for f in (0, 8):
        K.setdefault(f, {})
    for f in (0, 4, 8):
        K[f]['fx_ward'] = dict(scale=1.02, loc=(0, 0, 0))
        for i, n in enumerate(WALL[:5]):
            x, y, s_ = ((-1.02, -.10, .62), (1.12, .05, .72), (.66, .98, .85), (-.55, 1.02, .78), (-.95, -.62, .42))[i]
            K[f][n] = dict(scale=s_, loc=tuple(A(x, y, .02) - m.bones[n][0]))
    m.play('card', 8, {0: p, 4: p, 8: p}, K, pads, soft=[])


m.card_pose = card

if __name__ == '__main__':
    if os.environ.get('COUNT'):
        m._dress()
        t = {}
        for g in m.parts:
            k = (g.mat[:6], list(g.w[1])[0], len(g.f))
            t[k] = t.get(k, 0) + sum(len(f) - 2 for f in g.f)
        print(sorted(((v, k) for k, v in t.items()), reverse=True)[:45]); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 3), ('body', 160, 8), ('head', 22, 1), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 760)
    else:
        m.finish(card=dict(clip='card', frame=4, yaw=16, pitch=-3, zoom=1.12), ao_tint='#23554a', ao=0 if '--draft' in sys.argv else .5)

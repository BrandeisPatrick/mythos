"""Petasyr, Runner of the Four Winds: a messenger of the temples who stands on one toe on the wind. A broad round hat with small wings carries the
compass of the four winds, a smooth closed mask lies in its shade; white and gold armour, winged greaves, a short cloak, and a staff whose long
ribbon always streams with the wind and never touches the ground.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('petasyr', 'Petasyr, Runner of the Four Winds', H=1.72, build=dict(BUILD['m'], mix=.72, wide=.90, heads=7.6, legs=1.11, arm=.95), deck='Myth', role='small', attribute='WIND', type='Warrior', level=4,
          atk=1700, defense=1200, accent='#a9dcff', range='melee', reach=3.6,
          lore='He was sent with a letter in the reign of a king whose name is only known from the envelope. '
               'The four winds have offered to carry it for him, one after another, and each has been told that it is nearly there.')
m.budget = 120000
THIN = .60
U = m.U
A0, A1, A2, A3 = '#94651a', '#dfaa34', '#f8cf5c', '#fff0b8'               # gold
I0, I1, I2 = '#c9bfa8', '#f1e9d6', '#fffdf6'                              # white enamel
S0, S1, S2 = '#2f6fa8', '#7cc0f0', '#dff3ff'                              # the sky: ribbon, lining, light
EDGE = '#ffdd80'
SUIT = '#4b5a78'
GL = '#a9dcff'
gs = lambda q, s: np.exp(-(q / s) ** 2)
gold = lambda t: ramp([(0, A0), (.35, A1), (.75, A2), (1, A3)], np.clip(t, 0, 1))
white = lambda t: ramp([(0, I0), (.5, I1), (1, I2)], np.clip(t, 0, 1))


def strip(P, N, w, col=A2, h=.35, mat='metal', bone=None, taper=True):
    """An engraved line: a low open ridge on a surface, no closed cord, so nothing dark is left under it."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    T, S, N = frame_along(P, N)
    k = np.linspace(0, 1, len(P)); ww = w * (np.minimum(1, .15 + 5 * np.minimum(k, 1 - k)) if taper else np.ones(len(P)))
    x = np.array([-1, -.55, 0, .55, 1]); y = np.array([-.25, .75, 1, .75, -.25]) * h
    v = np.array([P[i] + np.outer(x * ww[i], S[i]) + np.outer(y * ww[i], N[i]) for i in range(len(P))])
    n = len(P); f = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n - 1) for j in range(4)]
    g = Geo(v.reshape(-1, 3), f, sharp=181)
    if (g.normals()[2::5] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.paint(col).use(mat)
    return m.add(g, bone) if bone else g


m.hands(left=34, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.suit(SUIT, lines=False)

# ---------------------------------------------------------------- the mask: one smooth shell of white enamel with a keel, two slits of sky
MF = Form(m, lambda az, el: (lambda x, y, z, low, fr: m.HC + np.stack([x * .425 * (1 - .30 * low ** 1.3), y * np.where(y < 0, .475, .47) , z * .525], -1) * U
             - np.stack([0 * x, U * fr * (.075 * np.exp(-(np.asarray(az) / .16) ** 2) * smoothstep(np.asarray(el), -1.1, -.2) + .035 * np.exp(-((np.asarray(el) + .75) / .30) ** 2)), 0 * x], -1))(
    sin(az) * cos(el), -cos(az) * cos(el), sin(np.broadcast_arrays(np.asarray(el, float), np.asarray(az, float))[0]), smoothstep(-sin(np.broadcast_arrays(np.asarray(el, float), np.asarray(az, float))[0]), .0, 1.0), smoothstep(cos(az) * cos(el), .0, .7)), 144, 84)
EZ = lambda c: 151.5 + .26 * (c.ax - 4.6)
hole = lambda c: (np.sqrt(((c.ax - 4.9) / 3.45) ** 2 + ((c.z - EZ(c)) / 1.30) ** 2) - 1) * 1.1
MF.shell(lambda c: lo(hole(c), (1.36 - c.aa) * 9, c.z - 139.0 - .06 * c.ax ** 1.4, 163 - c.z), .040, lambda c: white(.55 + .5 * (c.z - 140) / 20), A2, mat='bone', trim_r=.013, relax=1)
g = ball((.405 * U, .43 * U, .50 * U), 30, 18).move(*(m.HC + A(0, .015, 0) * U)).paint('#1b2740'); m.add(g.use('cloth').surface('smooth', 0, 0), 'head')
m.eyes(GL, x=.215, z=(151.5 - 153.08) / 22.16, w=.158, h=.060, slant=.26, lift=.066)
for q in (1, -1):                                                          # three fine lines sweep from the slit to the temple, like wind
    for i in range(3):
        X = [MF.spot(q * x, z) for x, z in spline(np.array([(2.0 + .4 * i, 147.4 - 1.7 * i, 0), (4.6, 147.5 - 1.8 * i, 0), (7.4, 149.6 - 1.6 * i, 0), (8.6 - .2 * i, 152.6 - 1.4 * i, 0)]), 6)[:, :2]]
        X = [a for a in X if a is not None]
        strip(np.array([a[0] + a[1] * .044 * U for a in X]), np.array([a[1] for a in X]), .013 * U, (A1, S1, A1)[i], .6, bone='head')
X = [MF.spot(0.001, z) for z in np.linspace(142.5, 158, 14)]
strip(np.array([a[0] + a[1] * .044 * U for a in X]), np.array([a[1] for a in X]), .020 * U, A2, .5, bone='head')
# the back of the helmet
hb = lathe([(.02 * U, .53 * U), (.25 * U, .49 * U), (.42 * U, .30 * U), (.475 * U, .02 * U), (.465 * U, -.22 * U), (.49 * U, -.40 * U), (.55 * U, -.52 * U), (.52 * U, -.535 * U), (.42 * U, -.40 * U)], 44, 3, 180)
hb.v[:, 1] *= 1.04
az_ = np.arctan2(hb.v[:, 0], -hb.v[:, 1])
hb.f = [f for f in hb.f if np.mean(np.abs(az_[list(f)])) > 1.20 or np.mean(hb.v[list(f), 2]) > .32 * U]
hb.col[:, :3] = gold(.30 + .6 * (hb.v[:, 2] / U + .5))
m.add(hb.move(*(m.HC + A(0, .02, 0) * U)).use('metal'), 'head')

# ---------------------------------------------------------------- the hat: a broad round brim, on it the compass of the four winds, at its sides two small wings
HA = m.HC + A(0, .03, .235) * U
TILT = Matrix.Rotation(math.radians(-7), 3, 'X')
PR = np.array([(0, .400), (.10, .396), (.24, .370), (.36, .300), (.435, .200), (.475, .110), (.53, .055), (.62, .030), (.72, .020), (.84, .006), (.96, -.020), (1.07, -.055), (1.13, -.085)])


def hat(r, a, o=0.0):
    """Point on the upper side of the hat, r in heads from its middle, a round it (0 front)."""
    r, a = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float))
    z = pchip(PR[:, 0], PR[:, 1], np.clip(r, 0, 1.13).ravel()).reshape(r.shape) + .045 * cos(2 * a) * -1 * np.clip((r - .45) / .68, 0, 1) ** 1.6 + o
    p = np.stack([r * sin(a), -r * cos(a) * 1.02, z], -1) * U
    return HA + p @ np.array(TILT).T


def hatn(r, a):
    e = 1e-3
    d1, d2 = hat(r + e, a) - hat(np.maximum(r - e, 0), a), hat(r, a + e) - hat(r, a - e)
    n = np.cross(d1, d2); n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
    return n * np.where(n[..., 2:3] < 0, -1, 1)


a_ = np.linspace(0, 2 * pi, 72, endpoint=False)
rr = [.0005, .10, .22, .34, .42, .47, .485, .50, .56, .64, .70, .705, .80, .90, .905, .98, 1.06, 1.12]
top = [hat(r, a_) for r in rr]
under = [hat(r, a_, -o) for r, o in ((1.135, .020), (1.115, .042), (.98, .045), (.80, .045), (.60, .045), (.47, .06))]
g = _stitch(top + under, False, 180)
if g.normals()[73][2] < 0:
    g.f = [f[::-1] for f in g.f]
kr = np.repeat(np.array(rr + [2] * 6), 72)
g.col[:, :3] = gold(.35 + .5 * smoothstep(kr, .5, 0) + .25 * smoothstep(kr, .9, 1.1))
g.tint(S0, (kr > .702) * (kr < .902) * 1.0); g.tint(S1, (kr > .702) * (kr < .902) * .35)
g.tint(I1, (kr > 1.5) * 1.0)
m.add(g.use('metal'), 'head')
for r, w in ((.702, .016), (.902, .016)):
    aa = np.linspace(0, 2 * pi, 73); strip(hat(r, aa, .003), hatn(r, aa), w * U, A3, .8, bone='head', taper=False)
P = hat(1.125, a_, -.012); m.add(cord(P, hatn(np.full(72, 1.10), a_), .034 * U, .9, True, None, A2, 8), 'head')
P = hat(.485, a_, .012); m.add(cord(P, hatn(np.full(72, .50), a_), .032 * U, .8, True, None, I2, 8, 'bone'), 'head')
for i in range(8):                                                         # four great winds, four small ones between them
    a = 2 * pi * i / 8; big = i % 2 == 0
    r = np.linspace(.525, 1.075 if big else .86, 14); k = np.linspace(0, 1, 14)
    n_ = hatn(r, np.full(14, a))
    P = hat(r, np.full(14, a)) + n_ * .012 * U
    w = (.170 if big else .115) * U * np.interp(k, (0, .22, .60, .88, .97, 1), (.80, 1, .58, .24, .13, .04))
    g = sweep(P, n_, w, .022 * U, 0, 12, .020 * U)
    m.add(tone(g, [(0, I1), (1, I2)] if big else [(0, A1), (1, A3)], None, A2 if big else None, .16, A2 if big else None, .06).use('bone' if big else 'metal'), 'head')
for i in range(8):                                                         # a curl of wind between them on the blue band
    a0 = 2 * pi * (i + .5) / 8; q = np.linspace(0, 2 * pi * 1.1, 20)
    rad = .070 - .048 * q / q[-1]
    rq, aq = .80 + rad * cos(q), a0 + rad * sin(q) / .80
    strip(hat(rq, aq, .004), hatn(rq, aq), .013 * U, S2, .7, 'bone', 'head')
for i in range(8):                                                         # eight low ridges run up the dome to the stone
    a = 2 * pi * (i + .5) / 8; r = np.linspace(.12, .46, 10)
    strip(hat(r, np.full(10, a), .002), hatn(r, np.full(10, a)), .017 * U, A3, .7, bone='head')
m.jewel((hat(0., 0., .012), hatn(np.array(.01), np.array(0.)), None), .085, '#5cb8ff', A3, bone='head')
FC = [(0, A1), (.35, A2), (.62, I1), (1, I2)]


def wing(at, out, d0, L, W, n, spread, bone, up=UP, layers=2):
    """A small folded wing: n feathers fan from d0 by spread degrees, a second shorter row and a round shoulder on top. out: where it faces."""
    out = unit(out); d0 = unit(np.asarray(d0, float) - out * np.dot(d0, out)); s = np.cross(out, d0)
    for j in range(layers):
        for i in range(n - j):
            t = (i + .5 * j) / (n - 1)
            b = math.radians(spread * t)
            d = d0 * cos(b) + s * sin(b)
            l = L * (1 - .52 * t ** 1.1) * (1 if j == 0 else .52)
            g = petal(at + d * .02 * L + out * (.045 * j + .010 * i) * L, d, out, l, W * (1 if j == 0 else .92), 12 - 4 * j, bud(9, .18, .55, .66), .045 * W, -.14, 10, 0, .03 * W)
            m.add(tone(g, FC if j == 0 else [(0, A0), (.6, A1), (1, A2)], None, EDGE, .12, A2 if j == 0 else A3, .07).use('bone' if j == 0 else 'metal'), bone)
    b = math.radians(spread * .30); d = d0 * cos(b) + s * sin(b)
    m.add(ball((W * .52, W * .52, W * .34), 18, 10).aim(at + out * .10 * L, out, d).paint(A2).use('metal'), bone)


for q, nm in ((1, '.L'), (-1, '.R')):
    o = hat(np.array(.60), np.array(q * 1.78), .03)
    m.bone('hw' + nm, o, o + A(q * .2, .5, .5) * U, 'head')
    wing(o, A(q * .90, -.25, .30), A(q * .30, .50, .90), 1.12 * U, .24 * U, 5, -q * 52, 'hw' + nm)

# ---------------------------------------------------------------- armour, light enough to run in
muscle = lambda c: np.where(c.y < 1, .034 * np.exp(-((c.ax - 7) / 6) ** 2 - ((c.z - 121) / 5) ** 2), 0)
m.shell(lambda c: lo(134.6 - c.z - .10 * np.maximum(c.ax - 8, 0) ** 1.3, c.z - 108.6 + .12 * np.maximum(9 - c.ax, 0) ** 1.2 * (c.y < 0), c.trunk + 1.2), .046, lambda c: white(.30 + .65 * (c.z - 106) / 28), A2, mat='bone', lift=muscle, relax=14, trim_r=.015)
m.shell(lambda c: lo(134.9 - c.z - .10 * np.maximum(c.ax - 8, 0) ** 1.3, c.z - 113.8 - .62 * c.ax * (c.y < 0) - .30 * c.ax * (c.y > 0) - 4 * (c.y > 0), c.trunk + 1.4), .068, lambda c: gold(.35 + .5 * (c.z - 118) / 16), A3, mat='metal', lift=muscle, relax=6, trim_r=.012, hides=False)
m.shell(lambda c: lo(112.5 - c.z, c.z - 96.8, c.trunk + 1.2), .030, lambda c: gold(.35 + .45 * np.exp(-(c.ax / 9) ** 2) * (c.y < 2)), None, mat='metal', relax=10)
for z in (107.6, 103.6):
    m.seam(lambda c, z=z: c.z - z + .10 * np.maximum(9 - c.ax, 0) ** 1.1 * (c.y < 0), lambda c: c.trunk + 1, .038, A3, .010)
p, nn, w = m.spot(0, 118.4)
put = lambda g: m._put(g, np.tile(w, (len(g.v), 1)))
nn = unit(nn); up0 = unit(UP - nn * nn[2]); x0 = np.cross(up0, nn)
put(lathe([(0, .050 * U), (.12 * U, .045 * U), (.185 * U, .012 * U), (.195 * U, -.02 * U), (.18 * U, -.07 * U)], 32, 3, 180).aim(p + nn * .085 * U, nn, UP).paint(S0).use('metal'))
put(ring(.190 * U, .020 * U, 36, 8, sharp=180).aim(p + nn * .092 * U, nn, UP).paint(A3).use('metal'))
for i in range(8):
    a = 2 * pi * i / 8; d = x0 * sin(a) + up0 * cos(a); big = i % 2 == 0
    g = petal(p + nn * .128 * U, d, nn, (.33 if big else .20) * U, (.095 if big else .075) * U, 4, bud(8, .8, .5, .3), .022 * U, 0, 10)
    put(tone(g, [(0, I2), (1, I2)] if big else [(0, A2), (1, A3)], None, A2, .14).use('bone' if big else 'metal'))
m.jewel((p + nn * .135 * U, nn, w), .050, '#5cb8ff', A3)

# ---- shoulders, arms
for q, nm in ((1, '.L'), (-1, '.R')):
    m.pauldron(q, .47, (I0, I2), 2, A2, None, 'bone', .82)
    c = m.P['shoulder'] * [q, 1, 1] + A(q * .05, 0, .24) * U
    m.jewel((c, unit(A(q * .55, -.1, .85)), None), .060, '#5cb8ff', A3, bone='upper' + nm)
m.shell(lambda c: lo((c.up + .10) * 29, (.62 - c.up) * 29, c.arm + 3), .034, lambda c: white(.9 - .7 * c.up), A2, mat='cloth', lift=lambda c: .045 * smoothstep(c.up, .3, .66) + .020 * cos(np.arctan2(c.y, c.x * c.q - 20) * 7) * smoothstep(c.up, .3, .6), trim_r=.012)
m.shell(lambda c: lo((c.fo - .16) * 24, (1.00 - c.fo) * 24, c.arm), .036, lambda c: gold(.85 - .5 * c.fo), A3, mat='metal', lift=lambda c: .030 * smoothstep(c.fo, .45, .16), trim_r=.012, relax=8)
for q, nm in ((1, '.L'), (-1, '.R')):                                      # a small wing of plates on each bracer
    o = m.limb('fore' + nm, np.array([.46]), np.array([1.5]), np.array([.050 * U]))[0]; e = m.limb('fore' + nm, np.array([.06]), np.array([1.5]), np.array([.16 * U]))[0]
    n_ = unit(o - (m.P['wrist'] * [q, 1, 1] * .46 + m.P['elbow'] * [q, 1, 1] * .54))
    wing(o, n_, e - o, .46 * U, .15 * U, 4, q * 42, 'fore' + nm)

# ---------------------------------------------------------------- legs: white cuisses, golden greaves with wings
m.shoes(I1, A0, shaft=None, toe=A2, trim=A2)
m.shell(lambda c: lo((c.th - .47) * 40, (.89 - c.th) * 40, c.leg + 6), .036, lambda c: gold(.35 + .5 * c.th), A3, mat='metal', relax=4, trim_r=.016)
m.shell(lambda c: lo((c.sh + .03) * 37 + 4.8 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.985 - c.sh) * 37, c.leg), .044, lambda c: gold(.95 - .62 * c.sh), A3, mat='metal', trim_r=.014, relax=10)
for q, nm in ((1, '.L'), (-1, '.R')):
    o = m.limb('shin' + nm, np.array([.07]), np.array([0.]), np.array([.055 * U]))[0]
    m.add(lathe([(0, .070 * U), (.09 * U, .060 * U), (.145 * U, .022 * U), (.155 * U, 0), (.13 * U, -.05 * U)], 28, 3, 180).aim(o, FRONT, UP).paint(I2).use('bone'), 'shin' + nm)
    m.add(ring(.150 * U, .016 * U, 32, 8, sharp=180).aim(o + FRONT * .004 * U, FRONT, UP).paint(A2).use('metal'), 'shin' + nm)
    X = [m.limb('shin' + nm, np.array([t]), np.array([0.]), np.array([.052 * U]))[0] for t in np.linspace(.24, .84, 12)]
    strip(np.array(X), np.tile(FRONT, (12, 1)), .022 * U, I2, .6, 'bone', 'shin' + nm)
    o = m.limb('shin' + nm, np.array([.74]), np.array([1.75]), np.array([.055 * U]))[0]
    m.bone('gw' + nm, o, o + A(q * .1, .5, .5) * U, 'shin' + nm)
    wing(o, A(q * .93, .28, .05), A(q * .20, .62, .85), .98 * U, .27 * U, 5, -q * 70, 'gw' + nm)
    o = m.limb('shin' + nm, np.array([.74]), np.array([-1.75]), np.array([.050 * U]))[0]
    wing(o, A(-q * .9, .35, .05), A(-q * .10, .62, .85), .62 * U, .20 * U, 4, q * 62, 'gw' + nm, layers=1)

# ---------------------------------------------------------------- tunic, plates, belt with the message case
m.skirt(100.5, 1.18, .52, pleats=18, col=(I0, I2), inside=S1, trim=A2, off=.050, deep=.045, nb=12, seg=76)
for i in range(9):
    a = 2 * pi * (i + .5) / 9; a = a if a <= pi else a - 2 * pi
    o = m.torso(np.array([a]), 100.2, np.array([.175 * U]))[0]; r_ = A(sin(a), -cos(a), 0)
    g = petal(o, -UP + r_ * .52, r_, .98 * U, .44 * U, 0, bud(9, .30, .85, .45), .034 * U, -.14, 12, 0)
    m.add(tone(g, [(0, A0), (.5, A1), (1, A2)], None, EDGE, .13, A3, .06).use('metal'), f'sk{int(round((a % (2 * pi)) / (2 * pi) * 12)) % 12}')
m.belt(101.6, .10, .095, '#7a5630', A2, thick=.030)
f_ = m.torso(np.zeros(1), 101.5, np.array([.140 * U]))[0]
m.add(lathe([(0, .045 * U), (.11 * U, .040 * U), (.165 * U, .010 * U), (.155 * U, -.03 * U)], 28, 3, 180).aim(f_, FRONT, UP).paint(A2).use('metal'), 'hips')
m.jewel((f_ + FRONT * .036 * U, FRONT, None), .060, '#5cb8ff', A3, bone='hips')
bk = m.torso(np.array([pi]), 103.0, np.array([.30 * U]))[0]                # the case with the letter lies across his back
cd = unit(A(1, 0, .22))
CS = lambda prof, seg=26: lathe([(r * U, z * U) for r, z in prof], seg, 2, 180).aim(bk, cd, UP)
m.add(CS([(.135, -.56), (.140, -.50), (.135, 0), (.140, .50), (.135, .56)]).paint(I1).use('bone'), 'spine')
for s in (1, -1):
    m.add(CS([(0, s * .74), (.07, s * .73), (.125, s * .69), (.165, s * .62), (.170, s * .54), (.150, s * .50)]).paint(A1).use('metal'), 'spine')
    m.jewel((bk + cd * s * .74 * U, cd * s, None), .062, '#5cb8ff', A3, bone='spine')
m.add(CS([(.150, -.15), (.168, -.12), (.172, 0), (.168, .12), (.150, .15)]).paint(A2).use('metal'), 'spine')
m.jewel((bk + A(0, .172, 0) * U, A(0, 1, 0), None), .075, '#5cb8ff', A3, rays=8, bone='spine')

# ---------------------------------------------------------------- the short cloak and its roll at the neck
m.cape((A0, '#eebb4a'), 2.45, .98, .92, 5, A3, 132.5, inside=S1, bones=3, off=.22, hem=lambda u: 1 - .10 * abs(sin(u * pi * 1.5)), pattern=lambda u, q: .9 * float(.80 < q < .865))
a = np.linspace(0, 2 * pi, 60, endpoint=False)
for k, (r0, z, th, c) in enumerate(((.46, 137.4, .105, (I0, I2)), (.38, 140.2, .085, (I0, I2)))):
    zc = z - 3.0 * np.maximum(cos(a), 0) ** 2 * (1 - .4 * k) + .5 * np.maximum(-cos(a), 0)
    P = np.stack([r0 * 1.12 * sin(a) * U, m.P['neck'][1] - r0 * cos(a) * U * np.where(cos(a) > 0, 1.0, .95), m.M(np.stack([0 * a, 0 * a, zc / 100], 1))[:, 2]], 1)
    N = np.stack([sin(a), -cos(a), 0 * a + .4], 1)
    g = cord(P, N, th * U * (1 + .10 * cos(a * 7 + k)), 1, True, None, I1, 12, 'cloth')
    g.col[:, :3] = white(.5 + .5 * np.repeat(cos(a * 7 + k * 2), 12) * .6 + .2)
    g.w = ('map', {'chest': np.full(len(g.v), .75 - .4 * k), 'neck': np.full(len(g.v), .25 + .4 * k)}, 0); m.add(g)
p, nn, w = m.spot(8.0, 129.5)
m.jewel((p + nn * .20 * U, unit(nn + A(0, -.3, .3)), w), .085, '#5cb8ff', A3, rays=8)

# ---------------------------------------------------------------- the staff of the herald
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('staff', B(0, 0, 0), B(0, 0, 2.0), 'hand.R')
S_ = lambda g: m.add(g, 'staff')
SD = lambda prof, sg=22: lathe([(r * U, z * U) for r, z in prof], sg, 2, 180).aim(g_, ax, side)
SB, ST = 3.1, 3.5
S_(SD([(.036, -SB), (.044, -SB + .3), (.040, 0), (.044, 2.4), (.050, ST)], 16).paint(I1).use('bone'))
q = np.linspace(0, 1, 90)
for ph in (0, pi):                                                         # two golden vines of wind wind up the upper half
    b = q * 2 * pi * 3.0 + ph
    P = g_ + np.outer(.060 * U * cos(b), side) + np.outer(.060 * U * sin(b), pn) + np.outer((1.15 + 2.1 * q) * U, ax)
    S_(cord(P, np.outer(cos(b), side) + np.outer(sin(b), pn), .017 * U, 1, False, None, A2, 6))
for z in (-SB + .32, -.55, .55, 1.05, ST - .05):
    S_(SD([(.044, z - .10), (.078, z - .07), (.088, z), (.078, z + .07), (.044, z + .10)]).paint(A2).use('metal'))
S_(SD([(0, -SB - .10), (.030, -SB - .06), (.066, -SB + .06), (.070, -SB + .18), (.044, -SB + .30)]).paint(A1).use('metal'))
c = B(0, 0, ST + .42)
P = c + (np.outer(cos(a_), side) + np.outer(sin(a_), ax)) * .32 * U
S_(cord(P, np.tile(pn, (72, 1)), .040 * U, .9, True, None, A2, 8))
P = c + (np.outer(cos(a_), pn) + np.outer(sin(a_), ax)) * .24 * U
S_(cord(P, np.tile(side, (72, 1)), .026 * U, .9, True, None, A3, 8))
S_(ball((.130 * U,) * 3, 20, 14).move(*c).grad(S1, '#ffffff', tuple(ax)).use('glow:' + GL))
for s in (1, -1):
    wing(c + side * s * .30 * U - ax * .10 * U, pn, side * s * 1.0 + ax * .55, .88 * U, .23 * U, 5, -s * 62, 'staff')
    wing(c + side * s * .30 * U - ax * .10 * U - pn * .02 * U, -pn, side * s * 1.0 + ax * .55, .84 * U, .22 * U, 5, s * 62, 'staff', layers=1)

# ---- the ribbon: it is laid out along the wind (backwards, +Y); live() keeps it there however the staff turns
RT = B(0, 0, ST - .18)
NRB, RL = 8, 2.55
yy = np.linspace(0, 1, 46)
RP = RT + np.column_stack([.16 * sin(yy * 7.0) * yy ** .7, yy * RL, .20 * sin(yy * 9.0 + .3) * yy ** .8 + .30 * yy ** 1.4])
RB = m.chain('rib', [RP[int(i)] for i in np.linspace(0, 45, NRB + 1)], 'staff')


def ribbon(off, w0, ph, L=1.0):
    k = int(45 * L) + 1
    P = RP[:k] + np.column_stack([off * yy[:k], 0 * yy[:k], off * .7 * yy[:k]])
    q = np.linspace(0, 1, k)
    tw = .55 * sin(q * 8 + ph)
    N = np.column_stack([sin(tw) * .9 + .25, 0 * q, cos(tw)])
    w = w0 * np.interp(q, (0, .06, .75, .93, 1), (.45, 1, 1, .72, .10))
    g = sweep(P, N, w, .0055, 0, 12, 0, True, .8)
    g.col[:, :3] = ramp([(0, S0), (.35, S1), (1, S2)], g.t)
    g.tint(A2, smoothstep(np.abs(g.u), .74, .82))
    f = np.clip(g.t * L, 0, 1) * NRB
    W_ = {}
    for i, b in enumerate(RB):
        a = 1 if i == 0 else smoothstep(f, i - .5, i + .5); z = smoothstep(f, i + .5, i + 1.5) if i < NRB - 1 else 0
        W_[b] = a * (1 - z) * np.ones(len(g.v))
    t = sum(W_.values()); g.w = ('map', {b: v / t for b, v in W_.items()}, 0)
    m.add(g.use('cloth'))


ribbon(0, .062, 0); ribbon(.16, .040, 2.0, .72)
S_(ball((.085 * U,) * 3, 16, 10).move(*RT).paint(S1).use('cloth'))


# ---------------------------------------------------------------- posture and moves
HZ = m.bones['hips'][0][2]
AN = m.P['ankle'][2]


def cloak(p, lift=1.0, side=0.0):
    """The wind holds the cloak up."""
    for nm in ('capeL', 'capeM', 'capeR'):
        for i, k in enumerate((20, 16, 12)):
            p[f'{nm}{i + 1}'] = (k * lift, 0, side)
    return p


def staff(p, at, along, palm=(1, -.3, 0), pole=(-.8, .5, -.7), left=None, lpole=(.8, .7, -.4), W=None):
    m.hold(p, -1, at, along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole, W)
    return p


def toe(z=0.0, turn=8, head=-8, breath=0.0):
    """He stands on the toes of his left foot; the right leg trails behind him, the wind does the rest."""
    p = m.stand(1, turn, 1.0, head)
    p['hips'] = dict(rot=(7, -4, turn - 4), loc=(.10 * U, -.05 * U, (.30 + z) * U))
    p['spine'] = (-2 - breath, 3, 2); p['chest'] = (-3 - breath, 4, 3); p['neck'] = (3, 0, head * .4); p['head'] = (-5, -2, head * .5)
    m.place(p, 'leg.L', (.10 * U, .06 * U, AN + .42 * U + z * .0), (.12, -1, 0), quat((38, 0, 8)))
    m.place(p, 'leg.R', (-.16 * U, 1.30 * U, AN + 1.62 * U + z * U), (-.20, -1, -.25), quat((66, 0, -10)))
    return cloak(p)


READY = staff(toe(), A(-.42, -.02, 1.10), (-.34, -.42, .84), (.9, -.4, 0), left=A(.44, -.30, 1.02), W=quat((-20, 25, -30)))
m.stance(READY)
BREATH = staff(toe(.055, 9, 0, 1.5), A(-.43, -.03, 1.165), (-.35, -.40, .84), (.9, -.4, 0), left=A(.46, -.32, 1.09), W=quat((-24, 25, -30)))


def wind(a, f, amp=1.0, cycles=2, yaw=0.0):
    """The ribbon streams with the wind, whatever the staff does; a wave runs down it."""
    t = 2 * pi * cycles * f / a.L
    a.turn(RB[0], quat((5 * amp * sin(t), 0, yaw + 4 * amp * cos(t))))
    for i, b in enumerate(RB[1:], 1):
        a._set(b, quat(((4 + 1.5 * i) * amp * sin(t - .75 * i), 0, (3 + 1.0 * i) * amp * sin(t * 1 - .9 * i + 1.0))))


# ---------------------------------------------------------------- effects: all of the clear stuff of wind
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


W0_, W1_, W2_ = '#ffffff', '#d3ecff', '#6fb7ee'


def curl(R0, R1, a0, a1, w, n=44, h=0.0, al=.95):
    """A streak of wind in the plane x, y: from radius R0 to R1, bright in the middle, thin at both ends."""
    a = np.radians(np.linspace(a0, a1, n)); k = np.linspace(0, 1, n); R = R0 + (R1 - R0) * k
    ww = w * sin(pi * np.clip(k, .004, .996) ** .8) ** .8
    v, c = [], []
    for q, col, e in ((-1, W2_, .15), (-.35, W1_, .8), (.15, W0_, 1), (1, W2_, .05)):
        v.append(np.stack([(R + q * ww) * sin(a), -(R + q * ww) * cos(a), np.full(n, h) + 0 * k], 1)); c.append(np.tile(np.append(rgb(col), al * e), (n, 1)))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def place(g, o, n, up):
    n = unit(n); up = unit(np.asarray(up, float) - n * np.dot(n, up)); x = np.cross(up, n)
    g.v = g.v @ np.array([x, up, n]) + np.asarray(o, float)
    return g


for i in range(4):                                                         # the step on the air: a small whirl under the foot
    o = A(0, 0, .02); n = fxb(f'fx_step{i}', o)
    for k in range(3):
        m.add(curl(.10, .34, 120 * k, 120 * k + 250, .045).move(*o), n)
    m.add(disc_ring(.40, .035, 48, W0_, W1_, .9, .3).move(*o), n)
END = A(0, -3.15, 1.15); LOOK = unit(A(0, .22, 1)); LUP = unit(FRONT - LOOK * (FRONT @ LOOK))
fxb('fx_cut', END, LOOK)                                                   # the blow: a great crescent and what it drags along
m.add(place(crescent(1.35, -100, 100, .42, ('#ffffff', '#cfeaff', '#4f9fe0'), 56, 1.0), END + A(0, .55, 0), LOOK, FRONT), 'fx_cut')
m.add(place(crescent(1.05, -80, 85, .16, ('#ffffff', '#e8f6ff', '#8cc8f2'), 44, .9), END + A(0, .50, .10), LOOK, FRONT), 'fx_cut')
for i in range(3):                                                         # a whirl that opens from the point of the blow
    n = fxb(f'fx_whirl{i}', END, LOOK)
    for k in range(4):
        m.add(place(curl(.22 + .1 * i, 1.0 + .22 * i, 90 * k + 30 * i, 90 * k + 30 * i + 190, .095 - .015 * i, 40), END + LOOK * (.16 * i), LOOK, LUP), n)
fxb('fx_star', END, LOOK)
m.add(star(1.3, 8, .11, '#ffffff', '#cfeaff').aim(END + LOOK * .12, LOOK, LUP), 'fx_star')
FLY = []
for i in range(10):                                                        # small feathers torn off by the wind
    a = 2 * pi * i / 10 + .25
    FLY.append(unit(A(cos(a), sin(a) * .8, .30 + .4 * (i % 3))))
    n = fxb(f'fx_fea{i}', END)
    g = petal(END - FLY[-1] * .10, FLY[-1], unit(np.cross(FLY[-1], A(.3, 1, .2))), .22, .075, 30, bud(8, .4, .5, .6), .010, -.2, 8, 20)
    m.add(tone(g, FC, None, None).use('bone'), n)
GC = A(0, -.78, 1.12)                                                      # the disc of wind before him
GN = unit(A(0, -1, .20))
for i in range(3):
    n = fxb(f'fx_disc{i}', GC, GN)
    R = (1.02, .78, .52)[i]
    for k in range((5, 4, 3)[i]):
        q = 360 / (5, 4, 3)[i]
        m.add(place(curl(R * .62, R, q * k, q * k + 165, (.125, .105, .085)[i], 40), GC - GN * .05 * i, GN, UP), n)
    m.add(place(disc_ring(R + .06, .05, 72, W0_, W1_, .95, .25), GC - GN * .05 * i, GN, UP), n)
fxb('fx_wave', GC, GN)
m.add(place(disc_ring(1.1, .14, 72, '#ffffff', W2_, 1, .1), GC + GN * .1, GN, UP), 'fx_wave')
CC = A(.46, -.36, 1.42)                                                    # the letter of light he brings (a card for his master)
fxb('fx_letter', CC)
for sx, sz, a0_, y in ((.150, .215, .95, 0), (.118, .180, 1.0, -.004)):
    t = np.linspace(0, 2 * pi, 40, endpoint=False)
    o = np.column_stack([np.sign(cos(t)) * np.abs(cos(t)) ** .35 * sx, np.sign(sin(t)) * np.abs(sin(t)) ** .35 * sz])
    v = np.vstack([[0, y, 0], np.column_stack([o[:, 0], np.full(40, y), o[:, 1]])]) + CC
    c = np.vstack([[*rgb('#ffffff'), a0_], np.tile([*rgb(W2_ if y == 0 else W1_), a0_], (40, 1))])
    m.add(Geo(v, [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)], c, mat='fx', sharp=180), 'fx_letter')
m.add(star(.42, 8, .10, '#ffffff', '#cfeaff').aim(CC + A(0, .01, 0), FRONT, UP), 'fx_letter')

# ---------------------------------------------------------------- idle: he hovers a hand above the ground
K = m.blink({}, 34, 72)
for i, (f0, f1) in enumerate(((0, 90),)):
    pt_ = tuple(A(.10 * U, -.02, .015))
    for f, rz, sc in ((0, 0, .72), (45, -180, .62), (90, -360, .72)):
        K.setdefault(f, {})['fx_step0'] = dict(scale=sc, loc=pt_)
m.play('idle', 90, {0: READY, 45: BREATH}, K, lambda a, f: (wind(a, f, 1.0, 2), a._set('fx_step0', quat((0, 0, -360 * f / 90 * 1)))), loop=True, step=2)
HIDE0 = {f: {'fx_step0': dict(scale=sc, loc=tuple(A(.10 * U, -.02, .015)))} for f, sc in ((0, .72),)}


def rest0(K, L, off, on):
    """The little whirl under his foot is there when a clip begins and ends."""
    at = tuple(A(.10 * U, -.02, .015))
    for f, sc in ((0, .72), (off, HIDDEN), (on, HIDDEN), (L, .72)):
        K.setdefault(f, {}).setdefault('fx_step0', {}).update(scale=sc, loc=at)
    return K


# ---------------------------------------------------------------- running on the air
TH = m.P['thigh'][2]


def run(lead, y, z, lean=16, reach_=1.0, yaw=None, x=0.0):
    """One long stride: the lead knee high in front, the other leg stretched out behind."""
    p = m.fight(lead, 0, .5, 10, lean, (0, 0))
    p['hips'] = dict(rot=(lean * .8, 0, (-lead * 10) if yaw is None else yaw), loc=(x, y, z))
    m.place(p, 'leg.L' if lead > 0 else 'leg.R', A(lead * .075 + x, y - .46 * reach_, TH + z - .47), (lead * .1, -1, .5), quat((-14, 0, 0)))
    m.place(p, 'leg.R' if lead > 0 else 'leg.L', A(-lead * .085 + x, y + .62 * reach_, TH + z - .46), (-lead * .1, -1, -.6), quat((78, 0, 0)))
    return cloak(p, 1.15 + lean / 60)


def off(v, y, z, x=0.0):
    return A(v[0] + x, v[1] + y, v[2] + z)


ATT, HIT = 78, 35
LW = quat((-10, 20, -40))
CROUCH = staff(cloak(m.fight(-1, .52, .75, 24, 18, (0, .3)), 1.1), A(-.50, .22, 1.02), (-.30, .55, .70), (.9, -.2, .1), left=A(.40, -.46, 1.16), W=LW)
S1 = staff(run(1, -.55, .26, 20), off(A(-.46, .22, 1.18), -.55, .26), (-.20, .80, .50), (1, 0, .1), (-1, .6, .1), off(A(.34, .30, 1.08), -.55, .26), W=LW)
S2 = staff(run(-1, -1.25, .52, 20), off(A(-.52, .12, 1.22), -1.25, .52), (-.30, .85, .42), (1, 0, .1), (-1, .6, .1), off(A(.36, -.44, 1.18), -1.25, .52), W=LW)
S3 = staff(run(1, -1.95, .46, 18), off(A(-.54, .20, 1.36), -1.95, .46), (-.62, .74, .24), (.8, .4, .1), (-1, .5, .3), off(A(.40, -.36, 1.24), -1.95, .46), W=LW)
CUT = staff(run(1, -2.45, .16, 24, .9, 26), off(A(-.02, -.62, 1.10), -2.45, .16), (.42, -.90, .06), (.2, -.2, -1), (-1, .1, -.5), off(A(.48, .26, 1.04), -2.45, .16), W=LW)
PASS = staff(run(-1, -3.05, .06, 14, .9, 48), off(A(.34, -.40, 1.06), -3.05, .06), (.92, .30, .16), (.2, -.2, -1), (-.6, -.3, -.8), off(A(.46, .30, 1.10), -3.05, .06), W=LW)
SKID = staff(cloak(m.fight(-1, .72, 1.15, 52, 6, (0, -3.05 / U + .2)), 1.2), off(A(.10, -.42, 1.02), -3.05, -.12), (.86, -.30, .40), (.2, -.3, -.9), (-.7, 0, -.8), off(A(.44, .30, 1.02), -3.05, -.10), W=LW)
BACK1 = staff(run(1, -1.75, .85, -6, .75), off(A(-.46, -.22, 1.20), -1.75, .85), (-.10, -.10, 1), (1, -.2, 0), (-1, .5, -.4), off(A(.46, -.28, 1.20), -1.75, .85), W=LW)
BACK2 = staff(run(-1, -.50, .55, -4, .6), off(A(-.44, -.12, 1.14), -.50, .55), (-.24, -.24, .94), (1, -.3, 0), (-1, .5, -.4), off(A(.46, -.28, 1.12), -.50, .55), W=LW)
K = rest0(m.blink({}, 70), ATT, 9, ATT - 9)
for i, (f, y, z, x) in enumerate(((14, -.98, .30, .07), (20, -1.70, .56, -.07), (26, -2.38, .48, .07))):
    n = f'fx_step{i + 1}'
    show(K, n, (f - 2, .3, (x, y, z), (0, 0, 0)), (f + 2, 1.35, (x, y, z), (0, 0, -90)), (f + 7, 1.6, (x, y, z - .03), (0, 0, -170)), (f + 12, 0, (x, y, z - .05), (0, 0, -230)))
show(K, 'fx_cut', (HIT - 3, .35, (0, .35, .05), (0, 0, 80)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.18, (0, -.18, 0), (0, 0, -34)), (HIT + 9, 1.28, (0, -.30, 0), (0, 0, -52)), (HIT + 12, 0, (0, -.34, 0), (0, 0, -60)))
for i in range(3):
    show(K, f'fx_whirl{i}', (HIT - 1 + i, .25, (0, 0, 0), (0, 0, 0)), (HIT + 5 + i, 1.05, (0, 0, .04), (0, 0, -120)), (HIT + 13 + i, 1.30, (0, 0, .12), (0, 0, -235)), (HIT + 19 + i, .2, (0, 0, .3), (0, 0, -330)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.1), (HIT + 7, 0))
for i, d in enumerate(FLY):
    s_ = 1.1 + .35 * (i % 3)
    show(K, f'fx_fea{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.3, tuple(d * .9 * s_), (70, 30 * i, 60)), (HIT + 18, 1.2, tuple(d * 1.3 * s_ + A(0, 0, .1)), (140, 30 * i, 150)), (HIT + 28, 0, tuple(d * 1.5 * s_), (210, 30 * i, 240)))
m.play('attack', ATT, {8: CROUCH, 10: CROUCH, 15: S1, 21: S2, 28: S3, 31: S3, HIT: CUT, 40: PASS, 45: SKID, 49: SKID, 58: BACK1, 67: BACK2}, K, lambda a, f: wind(a, f, 1.0 + .7 * sin(pi * f / ATT), 4), step=1, hit=HIT)

# ---------------------------------------------------------------- defend: the staff whirls to a disc of wind
DEF, GA, GB = 68, 14, 48
SET = staff(cloak(m.fight(1, .40, .95, 26, 6, (0, .35)), 1.5), A(-.02, -.46, 1.14), (-.95, .05, .30), (0, -1, 0), (-1, .1, -.7), A(.40, -.30, 1.26), W=quat((-50, 10, -40)))
PUSH = staff(cloak(m.fight(1, .56, 1.0, 28, 12, (0, .55)), 1.9), A(-.02, -.38, 1.08), (-.95, .05, .30), (0, -1, 0), (-1, .1, -.7), A(.40, -.22, 1.20), W=quat((-50, 10, -40)))
AXW = Vector(unit(A(0, -1, .20)))


def spin(a, f):
    """Between the guard times the staff turns in the open hand, 5 full turns."""
    k = float(pchip([0, GA - 4, GA + 4, GB - 6, GB + 5, DEF], [0, 0, .7, 4.3, 5, 5], float(f)))
    if 1e-4 < k < 4.9999:
        a.turn('staff', Quaternion(AXW, 2 * pi * k) @ a.d('staff').to_quaternion())
    wind(a, f, 1.0 + .6 * sin(pi * f / DEF), 3)


K = rest0(m.blink({}, 30, 60, shut=.4), DEF, 9, DEF - 9)
for i in range(3):
    s_ = (-1, 1, -1)[i]
    show(K, f'fx_disc{i}', (GA - 5 + i, .2, (0, 0, 0), (0, 0, 0)), (GA + 2 + i, 1.06, (0, 0, 0), (0, s_ * 130, 0)), (23, 1.0, (0, 0, 0), (0, s_ * 250, 0)), (31, 1.10, (0, .08, 0), (0, s_ * 380, 0)), (39, 1.0, (0, 0, 0), (0, s_ * 510, 0)), (GB, 1.0, (0, 0, 0), (0, s_ * 640, 0)), (GB + 7 - i, .1, (0, 0, 0), (0, s_ * 740, 0)))
show(K, 'fx_wave', (30, .4), (36, 1.3), (41, 1.65), (44, 0))
for i, d in enumerate(FLY):
    b_ = GC - END
    show(K, f'fx_fea{i}', (30, .4, tuple(b_), (0, 0, 0)), (38, 1.1, tuple(b_ + d * A(1, .5, .9) * .9), (70, 30 * i, 60)), (50, 0, tuple(b_ + d * A(1, .6, .9) * 1.4), (160, 30 * i, 170)))
m.play('defend', DEF, {11: SET, 27: SET, 31: PUSH, 38: SET, GB: SET}, K, spin, step=1, guard=(GA, GB))

# ---------------------------------------------------------------- summon: he comes running down the wind and holds up the letter
SUM = 60
D1 = staff(run(1, 1.30, 1.10, 8, .9), off(A(-.48, .10, 1.24), 1.30, 1.10), (-.30, .50, .80), (1, 0, .1), (-1, .5, -.1), off(A(.38, .24, 1.10), 1.30, 1.10), W=LW)
D2 = staff(run(-1, .85, .80, 8, .9), off(A(-.48, .02, 1.22), .85, .80), (-.30, .45, .82), (1, 0, .1), (-1, .5, -.1), off(A(.38, -.40, 1.20), .85, .80), W=LW)
D3 = staff(run(1, .38, .42, 6, .85), off(A(-.48, -.02, 1.18), .38, .42), (-.32, .20, .90), (1, 0, .1), (-1, .5, -.1), off(A(.40, .10, 1.10), .38, .42), W=LW)
LAND = staff(toe(-.10, 6, 0, -5), A(-.44, -.06, 1.00), (-.36, -.42, .84), (.9, -.4, 0), left=A(.44, -.30, 1.05), W=quat((-60, 0, -20)))
SHOW = staff(toe(.06, 4, 6, 5), A(-.46, -.02, 1.16), (-.42, -.40, .82), (.9, -.4, 0), left=A(.40, -.34, 1.34), lpole=(1, .3, -.6), W=quat((-150, 0, -10)))
SHOW['head'] = (-6, 0, 14)
K = rest0(m.blink({}, 52), SUM, 1, 29)
K[0]['fx_step0'] = dict(scale=HIDDEN, loc=(0, 0, .5))
for i, (f, x, y, z) in enumerate(((3, .07, .87, 1.12), (11, -.08, .43, .82), (19, .07, -.04, .44))):
    show(K, f'fx_step{i + 1}', (f, .4, (x, y, z), (0, 0, 0)), (f + 5, 1.4, (x, y, z), (0, 0, -90)), (f + 11, 1.65, (x, y, z - .02), (0, 0, -170)), (f + 16, 0, (x, y, z - .04), (0, 0, -230)))
show(K, 'fx_letter', (31, .1, (0, 0, -.10), (0, 0, 120)), (36, 1.15, (0, 0, .02), (0, 0, 0)), (40, 1.0, (0, 0, .04), (0, 0, -8)), (47, 1.05, (0, 0, .14), (0, 0, 10)), (53, 0, (0, .1, .75), (0, 0, 190)))
for i, d in enumerate(FLY):
    b_ = A(0, 0, .55) - END
    show(K, f'fx_fea{i}', (25, .4, tuple(b_), (0, 0, 0)), (33, 1.0, tuple(b_ + d * .7), (70, 30 * i, 60)), (46, 0, tuple(b_ + d * 1.05), (160, 30 * i, 170)))
m.play('summon', SUM, {0: D1, 4: D1, 11: D2, 19: D3, 27: LAND, 36: SHOW, 46: SHOW, SUM: READY}, K, lambda a, f: wind(a, f, 1.0 + .5 * sin(pi * f / SUM), 3))


# ---------------------------------------------------------------- leave out what can never be seen
def lighten(rays=22):
    """Rigid parts of one bone hide each other for good: drop the faces that are closed in on every side, and thin the densest pieces."""
    from mathutils.bvhtree import BVHTree
    m._dress()
    for f in m._forms:
        f._dress()
    m._forms.clear(); m._dress = lambda: None
    count = lambda: sum(len(q) - 2 for g in m.parts for q in g.f)
    k = np.arange(rays) + .5
    ph, th_ = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([cos(th_) * sin(ph), sin(th_) * sin(ph), cos(ph)], 1)]
    n0, groups = count(), {}
    for g in m.parts:
        if g.fx:
            continue
        if g.w[0] == 'map' and max(v.max() for v in g.w[1].values()) > .985 and max(np.ptp(v) for v in g.w[1].values()) < .02:
            g.w = ('rigid', [max(g.w[1], key=lambda q: g.w[1][q].max())], 0)
        if g.w[0] == 'rigid':
            groups.setdefault(g.w[1][0], []).append(g)
    def thin(g, n):
        """Fewer triangles for a soft part, its weights carried over from the nearest old points."""
        if sum(len(q) - 2 for q in g.f) <= n:
            return
        if g.w[0] == 'map':
            v0, w0_ = g.v.copy(), g.w[1]
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            g.decimate(n)
            near = [kd.find_n(p, 3) for p in g.v]
            ix = np.array([[x[1] for x in q] for q in near]); ds = np.array([[1 / (x[2] + 1e-5) for x in q] for q in near]); ds /= ds.sum(1, keepdims=True)
            g.w = ('map', {b: (np.asarray(v)[ix] * ds).sum(1) for b, v in w0_.items()}, 0)
        else:
            g.decimate(n)

    dense = lambda g: sum(len(q) - 2 for q in g.f)
    for g in m.parts:
        if g.fx or getattr(g, 'keep', False):
            continue
        c_ = dense(g)
        if g.mat == 'skin' and c_ > 5000:
            thin(g, 5200)
        elif g.mat == 'skin' and c_ > 3000:
            thin(g, 1700)
        elif c_ > 900 and g.w[0] == 'map' and g.mat in ('cloth', 'metal') and 'thigh.L' not in g.w[1]:
            thin(g, int(c_ * THIN))
    for gs_ in groups.values():
        v, f, n = [], [], 0
        for g in gs_:
            v.append(g.v); f += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
        tr = BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)
        for g in gs_:
            keep = []
            for q in g.f:
                p = g.v[list(q)]; c = p.mean(0)
                nn_ = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l = np.linalg.norm(nn_)
                if l < 1e-13:
                    continue
                nn_ = Vector(nn_ / l)
                if not all(tr.ray_cast(Vector(x) + nn_ * .0012, d, 4)[0] is not None for x in (c, *(c + (p - c) * .8)) for d in dirs if d.dot(nn_) > .08):
                    keep.append(q)
            if 0 < len(keep) < len(g.f):
                ids = sorted({i for q in keep for i in q}); mp_ = {i: j for j, i in enumerate(ids)}
                p0_ = g._p0()[ids]
                g.v, g.col, g.f = g.v[ids], g.col[ids], [tuple(mp_[i] for i in q) for q in keep]
                g.p0 = p0_
    print('  hidden triangles left out:', n0 - count())
    if '--count' in sys.argv:
        by = {}
        for g in m.parts:
            k_ = (g.mat, list(g.w[1])[0] if g.w[0] == 'rigid' else '*' + list(g.w[1])[0]); by[k_] = by.get(k_, 0) + sum(len(q) - 2 for q in g.f)
        print('   ', sorted(((v, k_) for k_, v in by.items()), reverse=True)[:22])
        for g in sorted(m.parts, key=lambda g: -len(g.f))[:28]:
            print('   ', sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[:3], np.round(g.v.mean(0), 2))
        for mt in ('hair', 'metal', 'bone', 'cloth', 'skin'):
            print('   ', mt, sum(len(q) - 2 for g in m.parts if g.mat == mt for q in g.f))




if '--draft' not in sys.argv or '--count' in sys.argv:
    lighten()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = [x for x in sys.argv[2:] if x[:2] != '--'] or ['']
        v = (('body', 30, 5), ('body', 150, 10), ((m.HC, .60), 20, -8), ((A(0, 0, 1.25), 1.0), 15, 5), ((A(0, 0, 1.5), 1.6), -135, 55))
        m.preview(sys.argv[1], [('body', 28, 2)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='attack', frame=22, yaw=-38, pitch=-3, zoom=1.22, shift=(.10, -.03)), ao_tint='#4a4a6a', ao=0 if '--draft' in sys.argv else .5, soft=1)

"""Kaizuro, White Circuit Samurai: a calm swordsman sealed in smooth white plates over a black suit. A wide helmet with a neck guard of
four white bands and a broken crescent of light, a dark war mask with two lights, one machine arm, split armoured skirts, and a sheath almost
as long as he is. The blade stays hidden until the one moment it is needed.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *

m = Human('kaizuro', 'Kaizuro, White Circuit Samurai', H=2.6, build='m', attribute='LIGHT', type='Machine Warrior', deck='Tech', level=6, atk=2500, defense=1600,
          range='melee', reach=3.6, accent='#5fe9ff',
          lore='He has drawn his sword nine times. Witnesses describe nine clicks of the sheath, and nothing before them.')
U = m.U
W0, W1, W2 = '#aab3c2', '#e6eaf0', '#ffffff'                             # white plates, shaded to lit
K0, K1, K2 = '#0b0d12', '#1b1f29', '#3b4353'                             # suit, mask, lacquer
STEEL, CY, CORE = '#7f8ba0', '#35dcff', '#d8fbff'
GL = 'glow:' + CY
white = lambda c, a, b: ramp([(0, W0), (.45, W1), (1, W2)], (c.z - a) / (b - a))

m.hands(left=95, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U + _a * .08 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(K1)


# ---------------------------------------------------------------- plates of our own
def lame(P, nrm, h, t=.022, cols=(W0, W1, W2), cup=.10, sq=.55, trim=STEEL, light=False, ends=1.0):
    """One long curved band of armour along the points P: h high, rolled edges, a fine rim on the lower side. -> parts"""
    P = np.asarray(P, float)
    n = len(P)
    k = np.linspace(-1, 1, n)
    w = h / 2 * U * (1 - (1 - ends) * np.abs(k) ** 6) * np.sqrt(np.clip(1.012 - np.abs(k) ** 14, .02, 1))
    g = sweep(P, nrm, w, t * U, cup, 14, 0, True, sq)
    T, S, N = frame_along(P, nrm)
    dn = 1 if S[n // 2][2] < 0 else -1                                    # which side of the band hangs down
    g.col[:, :3] = ramp([(0, cols[2]), (.55, cols[1]), (1, cols[0])], .5 + .5 * g.u * dn)
    g.tint(K1, (~g.top) * .9)
    out = [g.use('bone')]
    i = np.arange(1, n - 1)
    for u, r, c, mt in ((.96, .0085, trim, 'metal'), *(((.62, .0075, CY, GL),) if light else ())):
        q = P[i] + S[i] * (dn * u * w[i])[:, None] + N[i] * (t * U * (.55 if u > .9 else 1.0) + cup * w[i] * (u * u - .5))[:, None]
        out.append(cord(q, N[i], r * U, .8, False, None, c, 4, mt))
    return out


def arc(c, r, a0, a1, z=0.0, n=30, ry=1.0):
    """Points and outward normals of an arc round a standing axis; angles: 0 front, + her left. Lengths in heads."""
    a = np.linspace(a0, a1, n)
    d = np.stack([sin(a), -cos(a) * ry, 0 * a], 1)
    return np.asarray(c) + d * r * U + UP * z * U, np.stack([sin(a), -cos(a), 0 * a], 1)


def put(parts, bone):
    for g in parts:
        m.add(g, bone)


def bolt(p, n, r, bone, light=True):
    """A round joint cover with a ring of light."""
    pf = [(0, -.5), (.98, -.5), (1.04, -.1), (.98, .22), (.80, .30), (.70, .24), (.60, .24), (.52, .34), (0, .42)]
    m.add(lathe([(a * r * U, b * r * U) for a, b in pf], 32, 3, 180).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(W1).use('bone'), bone)
    if light:
        m.add(ring(.65 * r * U, .060 * r * U, 32, 8).move(0, 0, .27 * r * U).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(CY).use(GL), bone)


# ---------------------------------------------------------------- the helmet
F = m.helm((W0, W1, W2), eye=CY, trim=STEEL, slant=.50, slit=1.05, crest=False, holes=False, brow_=(W1, W2),
           visor=lambda c: ramp([(0, K0), (.7, K1), (1, K2)], (c.z - 139) / 12), muzzle=.085, keel=.035)
fn = human._helm_shape(m, muzzle=.085, keel=.035)
for k in range(9):                                                      # ribs of the dome, gathered under a cap
    az = pi + (k - 4) * .56
    e = np.linspace(.12, 1.36, 16)
    P = fn(np.full(16, az), e)
    N = unit(P - m.HC)
    m.add(cord(P + N * .036 * U, N, .0105 * U * np.minimum(1, .4 + 4 * np.linspace(0, 1, 16)), .9, False, None, STEEL), 'head')
top_ = fn(np.array(0.), np.array(pi / 2 - 1e-3))
m.add(lathe([(0, .02 * U), (.150 * U, .012 * U), (.160 * U, .040 * U), (.110 * U, .062 * U), (.060 * U, .075 * U), (0, .080 * U)], 28, 2, 180).move(*top_).paint(W1).use('bone'), 'head')
m.add(ring(.108 * U, .010 * U, 28, 8).move(0, 0, .064 * U).move(*top_).paint(CY).use(GL), 'head')
for q_ in (1, -1):                                                       # one line of light a side runs from the eye down the war mask
    F.draw([(q_ * 5.6, 149.2), (q_ * 4.9, 147.2), (q_ * 3.7, 145.0), (q_ * 2.5, 143.0), (q_ * 1.9, 141.0)], off=.066, r=.0095, col=CY, mat=GL)
H = m.HC
for i in range(4):                                                      # the neck guard: four bands that open like a wide hat
    a0 = .98 + .07 * i
    P, N = arc(H + A(0, .02, 0) * U, .575 + .150 * i, a0, 2 * pi - a0, .02 - .125 * i, 34, .98)
    lift = np.abs(np.linspace(-1, 1, 34)) ** 3                          # the front ends rise a little
    P = P + np.outer(lift * (.05 + .035 * i) * U, UP)
    put(lame(P, N * .62 + UP * .88, .265, .020, light=i == 3), 'head')
for q_ in (1, -1):                                                       # the front ends of the neck guard turn back in a long swept plate
    o = H + A(q_ * .44, -.20, -.13) * U
    g = petal(o, A(q_ * .95, .10, .30), A(q_ * -.05, -1, .35), .56 * U, .25 * U, 26, bud(16, .55, .85, .40), .034 * U, -.12, 18, -20)
    m.add(tone(g, [(0, W1), (1, W2)], K1, STEEL, .10).use('bone'), 'head')
    bolt(H + A(q_ * .465, -.10, .02) * U, A(q_, -.35, .10), .088, 'head')
C0 = H + A(0, -.47, .27) * U                                             # crest: a broken crescent of light in a white socket
for q_ in (1, -1):
    for a0, a1, w0, w1 in ((9, 48, .070, .096), (52, 92, .092, .074), (96, 142, .070, .024)):
        a = np.radians((a0 + a1) / 2 + (a1 - a0) / 2 * sin(np.linspace(-pi / 2, pi / 2, 22)))
        R = .66
        P = C0 + A(0, -.03, R + .06) * U + np.stack([q_ * R * sin(a) * U, .10 * (1 - cos(a)) * U, -R * cos(a) * U], 1)
        k = .5 + .5 * sin(np.linspace(-pi / 2, pi / 2, 22))
        w = (w0 + (w1 - w0) * k) * np.sqrt(np.clip(1.0 - np.abs(2 * k - 1) ** 5, .02, 1)) * U
        g = sweep(P, FRONT, w, .026 * U, 0, 16, .012 * U)
        g.col[:, :3] = ramp([(0, CORE), (.55, CORE), (1, CY)], np.abs(g.u))
        m.add(g.use(GL), 'head')
        g = sweep(P + A(0, .030, 0) * U, FRONT, w * .62, .022 * U, 0, 12, 0, True, .7)
        m.add(g.paint(W1).tint(STEEL, smoothstep(np.abs(g.u), .75, .95) * .8).use('bone'), 'head')
g = petal(C0 + A(0, -.02, -.10) * U, UP - FRONT * .16, FRONT, .56 * U, .23 * U, 0, bud(16, .55, .5, .42), .050 * U, -.10, 20, 0, .02)
m.add(tone(g, [(0, W1), (1, W2)], K1, STEEL, .12).use('bone'), 'head')
m.jewel((C0 + A(0, -.055, .08) * U, unit(FRONT + UP * .16), None), .062, CY, STEEL, 0, 1.35, 'head')
# a long dark cord of cables from the crown, with threads of light
kn = H + A(0, .36, .40) * U
kd = unit(A(0, 1, .55))
m.add(lathe([(.08 * U, -.05 * U), (.145 * U, -.05 * U), (.160 * U, .02 * U), (.140 * U, .10 * U), (.08 * U, .11 * U)], 28, 2, 180).aim(kn, kd, UP).paint(STEEL).use('metal'), 'head')
TP = [kn, kn + A(.04, .34, .10) * U, kn + A(.16, .84, -.12) * U, kn + A(.36, 1.12, -.90) * U, kn + A(.42, 1.16, -1.85) * U, kn + A(.66, 1.46, -2.60) * U]
m._tail('tail', TP, .19 * U, (K0, K2, '#aab8d0'), 4, 7)

m.gorget((W0, W2), 2, STEEL, high=139.6, point=2.4)
del m.parts[-1], m.parts[-4]                                            # its finest line sinks half into the plate and shows as scratches


# ---------------------------------------------------------------- body: a smooth white cuirass with lines of light
bust = lambda c: 128.4 - c.z - .15 * np.maximum(c.ax - 9, 0) ** 1.3
m.shell(lambda c: lo(c.z - 109.5 - .16 * np.maximum(9 - c.ax, 0) ** 1.25 * (c.y < 2), bust(c), c.trunk + 1), .062, lambda c: white(c, 104, 131), STEEL, trim_r=.012, mat='bone', relax=12)
for k in range(3):                                                      # bands over the waist
    m.shell(lambda c, k=k: lo(c.z - (96.4 + 4.7 * k), (102.0 + 4.7 * k) - c.z, c.trunk + 2), .032 + .010 * k, lambda c, k=k: white(c, 93.5 + 4.7 * k, 102.5 + 4.7 * k), STEEL, trim_r=.007, mat='bone', relax=6)
for q_ in (1, -1):                                                       # circuit lines: they fall from the shoulders into one spine of light
    m.draw([(q_ * 9.2, 126.4), (q_ * 8.2, 123.2), (q_ * 4.4, 118.6), (q_ * 1.5, 115.0), (q_ * 1.5, 111.0)], off=.082, r=.0095, col=CY, mat=GL, taper=False)
    m.draw([(q_ * 12.0, 121.6), (q_ * 10.8, 118.6), (q_ * 7.6, 115.2), (q_ * 7.2, 112.2)], off=.082, r=.0060, col=CY, mat=GL, taper=False)
    m.draw([(q_ * 9.2, 126.2), (q_ * 8.4, 121), (q_ * 4.2, 116.5), (q_ * 2.6, 111.5)], back=True, off=.084, r=.0095, col=CY, mat=GL, taper=False)
p, nn, w = m.spot(0, 123.6)
m.jewel((p + nn * .066 * U, unit(nn + A(0, 0, .1)), w), .060, CY, STEEL, 0, 1.0)
bp = m.torso(pi, 123.0, .10 * U)                                         # the core between the shoulder blades: the back is what the player sees
bolt(bp, A(0, 1, .10), .20, 'chest')
m.jewel((bp + A(0, .055, 0) * U, unit(A(0, 1, .1)), None), .070, CY, STEEL, 0, 1.0, 'chest')

# ---------------------------------------------------------------- right arm: wide layered shoulder guard, armoured sleeve
LE, RI = A(1, 0, 0), A(-1, 0, 0)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    s_ = m.P['shoulder'] * [q_, 1, 1]
    nl = 5 if q_ < 0 else 3                                              # the sword side carries the big guard, the machine arm a light one
    for i in range(nl):
        big = q_ < 0
        c = s_ + A(q_ * (.02 + .055 * i), 0, 0) * U
        hw_ = (.98 if big else .82) * (.74 if i == 0 else 1) - .02 * i
        P, N = arc(c, (.46 if big else .40) + .034 * i, q_ * pi / 2 - hw_, q_ * pi / 2 + hw_, .27 - .205 * i, 18, 1.16)
        lift = np.abs(np.linspace(-1, 1, 18)) ** 2.5
        P = P + np.outer(lift * .05 * U, UP)
        put(lame(P, N * (.55 + .10 * i) + UP * (.72 - .13 * i), .285, .023, light=i == nl - 1), 'upper' + n_)
    g = ball((.36 * U, .37 * U, .19 * U), 32, 16).move(*(s_ + A(q_ * .02, 0, .19) * U))
    m.add(g.grad(W1, W2).use('bone'), 'upper' + n_)
    bolt(s_ + A(q_ * .08, -.02, .365) * U, A(q_ * .22, 0, 1), .125, 'upper' + n_)
R_ = lambda c: -c.x                                                      # her right side only
m.shell(lambda c: lo((c.up - .52) * 29, (.90 - c.up) * 29, c.arm + 1.5, R_(c)), .032, lambda c: white(c, 104, 130), STEEL, mat='bone', trim_r=.008)
m.shell(lambda c: lo((c.fo - .14) * 24, (.96 - c.fo) * 24, c.arm, R_(c)), .042, lambda c: ramp([(0, W2), (1, W0)], c.fo), STEEL, mat='bone', trim_r=.010, double=True, lift=lambda c: .045 * smoothstep(c.fo, .75, .25))
o = m.limb('fore.R', np.array([.60]), np.array([-.2]), np.array([.066 * U]))[0]

# ---------------------------------------------------------------- left arm: a machine, dark core and white segments
L_ = lambda c: c.x
m.shell(lambda c: lo((c.up - .30) * 29, (.94 - c.up) * 29, c.arm + 1.5, L_(c)), .020, lambda c: ramp([(0, K2), (1, K1)], c.up), None, mat='metal')
m.shell(lambda c: lo((c.fo - .04) * 24, (1.02 - c.fo) * 24, c.arm, L_(c)), .020, lambda c: ramp([(0, K2), (1, K1)], c.fo), None, mat='metal')
for a, b, nm in ((.50, .82, 'up'), (.16, .46, 'fo'), (.54, .90, 'fo')):
    k_ = 29 if nm == 'up' else 24
    m.shell(lambda c, a=a, b=b, nm=nm, k_=k_: lo((c[nm] - a) * k_, (b - c[nm]) * k_, c.arm + 1, L_(c)), .060, lambda c, nm=nm: ramp([(0, W2), (1, W1)], c[nm]), CY, mat='bone', trim_r=.0085, trim_mat=GL)
e_, w_, u_ = m.P['elbow'], m.P['wrist'], m.P['shoulder']
ed = unit(np.cross(unit(e_ - u_), unit(w_ - e_) + A(.01, 0, 0)))
for s_ in (1, -1):
    bolt(e_ + ed * s_ * .155 * U, ed * s_, .125, 'fore.L')

# ---------------------------------------------------------------- legs
m.shell(lambda c: lo((c.th - .28) * 40, (.86 - c.th) * 40, c.leg + 2, -c.y + 5), .036, lambda c: ramp([(0, W2), (1, W0)], c.th), STEEL, mat='bone', trim_r=.009)
m.shoes(W1, K1, shaft=.62, trim=STEEL)
m.shell(lambda c: lo((c.sh - .05) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.90 - c.sh) * 37, c.leg), .056, lambda c: ramp([(0, W2), (1, W0)], c.sh), STEEL, mat='bone', trim_r=.011, double=True)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.04]), np.array([0.]), np.array([.075 * U]))[0]
    g = petal(o - UP * .20 * U, UP, FRONT, .50 * U, .36 * U, -16, bud(15, .25, .6, .5), .032 * U, -.24, 20, 26, .012)
    m.add(tone(g, [(0, W1), (1, W2)], K1, STEEL, .10).use('bone'), 'shin' + n_)
    bolt(o + FRONT * .035 * U, FRONT, .072, 'shin' + n_)
    P = np.array([m.limb('shin' + n_, np.array([t]), np.array([0.]), np.array([.075 * U]))[0] for t in np.linspace(.26, .84, 12)])
    m.add(cord(P, FRONT, .0095 * U, .8, False, None, CY, 6, GL), 'shin' + n_)

# ---------------------------------------------------------------- split armoured skirts over a long divided coat
CL, CF = 3.45, .95
m.skirt(100.5, CL, CF, gap=1.25, pleats=9, col=(W0, W2), inside=K1, off=.06, deep=.045, trim=K2, pattern=lambda a, q: .92 * float(smoothstep(q, .80, .28)), nb=12, seg=92,
        hem=lambda a: (.86 + .16 * float(smoothstep(abs(a), 1.0, 2.4))) * (1 - .12 * float(smoothstep(abs(a), 2.75, 3.1))))
hc = A(0, m.J['hips'][1] * m.S, m.M(A(0, 0, 1.0))[2])
for aa, hw_, nl in ((.60, .27, 5), (-.60, .27, 5), (1.48, .38, 6), (-1.48, .38, 6), (2.55, .42, 7), (-2.55, .42, 7)):
    b = int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12
    for i in range(nl):                                                 # the bands ride on the coat, wherever it swings
        d = .16 + .235 * i
        r0 = float(np.linalg.norm((m.torso(np.array([aa]), 100.5, np.array([.0]))[0] - hc)[:2])) / U
        out_ = CF * 1.06 * (1 - (1 - d / CL / 1.3) ** 1.7)
        P, N = arc(hc, r0 + .115 + out_, aa - hw_, aa + hw_, -d + .10, 13, .97)
        k_ = np.abs(np.linspace(-1, 1, 13))
        P = P + np.outer(-.05 * (1 - k_ ** 2) * U, UP)
        put(lame(P, N + UP * .34, .300, .022, light=i == nl - 1), f'sk{b}' if d / CL < .42 else f'sk{b}b')
m.belt(101.4, .15, .080, K1, STEEL, thick=.030)
f_ = m.torso(np.zeros(1), 101.4, np.array([.135 * U]))[0]
bolt(f_, FRONT, .155, 'hips')
m.panel(0, 99.0, 2.05, .46, (K0, K1), CY, off=.125, tip=.25, flare=.05, inside=K0, emblem=lambda u, q: smoothstep(np.abs(np.abs(u) - .45 * (q > .35) - .0), .07, .03) * (q > .12) * (q < .80) * .9)

# ---------------------------------------------------------------- the sheath on his left hip: long, white, one line of light
MO = hc + A(.80, -.52, .16) * U                                          # its mouth
SD = unit(A(.20, .92, -.30))                                             # and where it runs
SN = unit(np.cross(SD, A(1, 0, 0)))                                      # the edge looks up
LS = 5.6
q = np.linspace(0, 1, 40)
bow = lambda q: -.26 * (q * (1 - q)) * 4 * .5
SP = MO + np.outer(q * LS * U, SD) + np.outer(bow(q) * U, SN)
g = sweep(SP, np.cross(SD, SN), .098 * U * (1 - .16 * q) * np.sqrt(np.clip(1.01 - q ** 40, .05, 1)), .060 * U * (1 - .10 * q), 0, 20, 0, True, .8)
g.col[:, :3] = ramp([(0, W2), (.7, W1), (1, W0)], g.t)
g.tint(K1, smoothstep(g.t, .845, .850) + smoothstep(g.t, .060, .055))
m.bone('sheath', MO, MO + SD * .5 * U, 'hips')
m.add(g.use('bone'), 'sheath')
TT, SS, NN = frame_along(SP, np.cross(SD, SN))
for s_ in (1, -1):
    m.add(cord(SP[4:33] + NN[4:33] * s_ * .062 * U, NN * s_ if False else NN[4:33] * s_, .0115 * U, .8, False, None, CY, 6, GL), 'sheath')
for t_, r_ in ((.012, 1.16), (.060, 1.14), (.27, 1.12), (.845, 1.10), (.985, 1.0)):
    i = int(t_ * 39)
    a = np.linspace(0, 2 * pi, 28, endpoint=False)
    P = SP[i] + np.outer(cos(a) * .098 * U * (1 - .16 * t_) * r_, SS[i]) + np.outer(sin(a) * .062 * U * r_, NN[i])
    m.add(cord(P, P - SP[i], .020 * U, .9, True, None, STEEL), 'sheath')
for t_ in (.075, .255):                                                 # the cords that tie it to the belt
    i = int(t_ * 39)
    e = m.torso(np.array([1.25 if t_ < .1 else 2.0]), 101.0, np.array([.12 * U]))[0]
    m.add(rod([SP[i], (SP[i] + e) / 2 - UP * .10 * U, e], .022 * U, 10, 5).paint(K1).use('cloth'), 'sheath')

# ---------------------------------------------------------------- the sword, built along the grip of the right hand
g_, ax, pn = m.grip[-1]
side = unit(np.cross(ax, pn))
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('sword', B(0, 0, 0), B(0, 0, .3), 'hand.R')
m.bone('blade', B(0, 0, .30), B(0, 0, 1.2), 'sword')
z = np.linspace(0, 1, 24)
hp_ = np.array([B(0, 0, -.62 + .90 * t) for t in z])
g = sweep(hp_, pn, .046 * U, .036 * U, 0, 16)
m.add(g.paint(W1).use('cloth'), 'sword')
for k in range(9):                                                      # the wrap: dark diamonds
    zz = -.54 + .088 * k
    for s_ in (1, -1):
        P = np.array([B(.052 * sin(t) * 1.0, s_ * .040 * cos(t) ** 1 if False else s_ * (.038 * abs(cos(t)) + .004), zz + s_ * .044 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 9)])
        m.add(cord(P, pn * s_, .0135 * U, .7, False, None, K1, 6, 'cloth'), 'sword')
m.add(lathe([(0, -.06 * U), (.055 * U, -.05 * U), (.060 * U, .03 * U), (0, .04 * U)], 24, 3, 180).aim(B(0, 0, -.64), ax, side).paint(STEEL).use('metal'), 'sword')
a = np.linspace(0, 2 * pi, 6, endpoint=False)                             # a guard with six soft corners
rr = lambda t: .150 / np.cos((t + pi / 6) % (pi / 3) - pi / 6) ** .8
t = np.linspace(0, 2 * pi, 48, endpoint=False)
rows = [np.array([B(rr(x) * k * cos(x), rr(x) * k * sin(x), zz) for x in t]) for k, zz in ((.35, .272), (.92, .272), (1.0, .290), (.92, .308), (.35, .308))]
m.add(rings(rows, True).paint(W1).use('bone'), 'sword')
m.add(cord(np.array([B(rr(x) * 1.0 * cos(x), rr(x) * sin(x), .290) for x in t]), ax, .012 * U, 1, True, None, CY, 6, GL), 'sword')
LB = 5.0
z = np.linspace(0, 1, 40)
bp_ = np.array([B(-.24 * q * q, 0, .30 + LB * q) for q in z])
tip = np.sqrt(np.clip(1 - np.clip((z - .90) / .102, 0, 1) ** 2, .004, 1))
bl = sweep(bp_ + side * 0, pn, .072 * U * (1 - .20 * z) * tip, .020 * U * np.maximum(tip, .15), 0, 16, 0, True, 1)
ed_ = 1 if frame_along(bp_, pn)[1][5] @ side > 0 else -1
bl.col[:, :3] = ramp([(0, '#6f7c94'), (.42, '#dfe7f2'), (1, '#ffffff')], .5 + .5 * bl.u * ed_)
m.add(bl.use('bone'), 'blade')
TB, SB, NB = frame_along(bp_, pn)
e = bp_ + SB * (ed_ * .066 * U * (1 - .20 * z) * tip)[:, None]            # the edge of light
m.add(cord(e, NB, .019 * U * np.maximum(tip, .25), 1, False, None, CORE, 8, GL), 'blade')
e2 = bp_ + SB * (ed_ * .030 * U * (1 - .20 * z) * tip)[:, None]
for s_ in (1, -1):
    m.add(cord(e2[2:36] + NB[2:36] * s_ * .0185 * U, NB[2:36] * s_, .0060 * U, .8, False, None, CY, 6, GL), 'blade')


# ---------------------------------------------------------------- posture
mouth = lambda p: np.array(m._D(p, 'hips') @ Vector(MO))
hipdir = lambda p, d: np.array(m._D(p, 'hips').to_3x3() @ Vector(d))


def saya(p):
    """The left hand holds the sheath just behind its mouth."""
    d = hipdir(p, SD)
    m.hold(p, 1, mouth(p) + d * .34 * U + A(.02, 0, .02) * U, -d, (0, 0, -1), (.9, .7, -.3))
    return p


# ---------------------------------------------------------------- where the sword lives
E0 = side * ed_                                                          # the edge
fr3 = lambda x, y: Matrix([list(x), list(y), list(np.cross(x, y))]).transposed()
WS = (fr3(SD, SN) @ fr3(ax, unit(E0 - ax * (E0 @ ax))).transposed()).to_quaternion()   # hand rest -> lying in the sheath
B0 = B(0, 0, 0)
HILT = MO - np.array(WS @ Vector(ax)) * .285 * U                          # where the grip sits while the sword sleeps


def hilt(p, pole=(-.7, .3, -.7)):
    """The right hand lies on the hilt, the left holds the sheath."""
    saya(p)
    al = hipdir(p, SD)
    m.hold(p, -1, np.array(m._D(p, 'hips') @ Vector(HILT)), al, np.array(m._D(p, 'hips').to_quaternion() @ (WS @ Vector(pn))), pole)
    return p


def sword(sleep, edge=lambda f: 0.0):
    """Live touch: sleep(f) 1 = in the sheath, 0 = in the hand; edge(f) = how much of the blade is out (0..1)."""
    def live(a, f):
        if sleep(f) > .5:
            D = a.d('sheath')
            W = D.to_quaternion() @ WS
            a.put('sword', D @ Vector(HILT), W)
        a._set('blade', None, None, (1, max(edge(f), .001), 1) if edge(f) > .01 else .001)
    return live


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


ORG = A(0, -.55, 1.52)                                                   # the cut turns about this point
for n, R, w, z_, al in (('fx_cut', 2.75, .62, 0, .97), ('fx_cut2', 2.35, .16, .10, .9), ('fx_cut3', 3.02, .10, -.08, .9)):
    fxb(n, ORG)
    m.add(crescent(R, -80, 80, w, ('#ffffff', '#a6f4ff', '#1b9be8'), 72, al).rot(0, 0, 180).move(*(ORG + UP * z_)), n)
HITP = A(0, -3.45, 1.50)
fxb('fx_line', HITP)                                                     # one long line of light where it lands
for r, w, c, al in ((1.9, .060, '#59dcff', .55), (1.7, .022, '#ffffff', 1)):
    a = np.linspace(-1, 1, 41)
    v = np.concatenate([np.stack([a * r, 0 * a, w * (1 - a * a)], 1), np.stack([a * r, 0 * a, -w * (1 - a * a)], 1)])
    f = [(j, j + 1, 42 + j, 41 + j) for j in range(40)]
    m.add(Geo(v, f, np.tile([*rgb(c), al], (82, 1)), 'fx', 180).aim(HITP, unit(A(.12, 0, 1)), A(0, 1, 0)), 'fx_line')
fxb('fx_flash', HITP)
m.add(star(.95, 4, .10, '#ffffff', '#7fe9ff').aim(HITP + A(0, -.05, .05), (0, -.45, .9), UP), 'fx_flash')


def hexa(R, rim=.10, c='#8feaff', al=.30, edge='#ffffff', bow=0.0):
    """A six-sided pane with a bright border, looking along +Z."""
    a = np.radians(np.arange(6) * 60 + 30)
    d = np.stack([cos(a), sin(a), 0 * a], 1)
    v = np.vstack([[0, 0, 0], d * R * (1 - rim), d * R * (1 - rim), d * R])
    k = np.vstack([[*rgb(c), al * .35], np.tile([*rgb(c), al], (6, 1)), np.tile([*rgb(edge), .95], (6, 1)), np.tile([*rgb(CY), .95], (6, 1))])
    f = [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)] + [(7 + i, 13 + i, 13 + (i + 1) % 6, 7 + (i + 1) % 6) for i in range(6)]
    return Geo(v, f, k, 'fx', 180)


FLY = []
for i in range(9):                                                      # white splinters: small panes that fly from the cut
    n = fxb(f'fx_bit{i}', HITP)
    a = 2 * pi * i / 9 + .2
    FLY.append(unit(A(cos(a) * 1.1, -.35 + .3 * (i % 3), sin(a) * .7 + .25)))
    m.add(hexa(.085 + .03 * (i % 3), .30, '#dffaff', .9).aim(HITP, unit(A(.3 * cos(a), -.5, .8)), UP), n)
GC = A(0, -1.02, 1.42)                                                   # the white screen: nineteen panes on a curved wall
HR = .335
for i, (u, v_) in enumerate([(u, v_) for u in range(-2, 3) for v_ in range(-2, 3) if abs(u + v_) <= 2]):
    k = max(abs(u), abs(v_), abs(u + v_))
    n = f'fx_hex{k}'
    if n not in m.bones:
        fxb(n, GC)
    x, z_ = math.sqrt(3) * (u + v_ / 2) * HR, 1.5 * v_ * HR
    an = x / 1.7
    o = GC + A(1.7 * sin(an), 1.7 * (1 - cos(an)) + .10 * z_ * z_, z_)
    m.add(hexa(HR * .955, .085, al=.34).aim(o, unit(A(sin(an), -cos(an), .22 * z_)), UP), n)
fxb('fx_ripple', GC + A(0, -.06, .05))
m.add(disc_ring(1.0, .15, 72, '#ffffff', '#59dcff', 1, 0).aim(GC + A(0, -.06, .05), FRONT, UP), 'fx_ripple')
m.add(star(.55, 6, .16, '#ffffff', '#a6f4ff').aim(GC + A(0, -.09, .05), FRONT + UP * .5, UP), 'fx_ripple')

# ---------------------------------------------------------------- posture and moves
smooth_ = lambda f, a, b: float(smoothstep(np.array(float(f)), a, b)) if b > a else 1 - float(smoothstep(np.array(float(f)), b, a))


def rest(turn=-8, lift=0.0, chest=(0, 4, 8), head=6):
    p = saya(m.stand(1, turn, 1.10, head))
    p['chest'] = chest
    p['hips']['loc'] = tuple(np.array(p['hips']['loc']) + A(0, 0, lift * U))
    m.place(p, 'arm.R', np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'] * [-1, 1, 1])) + A(-.74, -.42, -1.90) * U, (-.8, .9, -.1))
    p['hand.R'] = (-10, -6, 0)
    return saya(p)


READY = rest()
m.stance(READY)
BREATH = rest(-6, .022, (-2, 4, 9), 3)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 76), sword(lambda f: 1), loop=True, step=3)

ATT, HIT = 78, 36
COIL = hilt(m.fight(-1, .62, 1.05, 34, 16, (0, .05)))
STILL = hilt(m.fight(-1, .74, 1.08, 38, 19, (0, .10)))


def cut(at, tip, hand, turn=-25, lean=12, deep=.85, palm=(0, 0, -1), left=None):
    p = m.fight(-1, deep, 1.35, turn, lean, at)
    m.hold(p, -1, hand, tip, palm, (-.6, .5, -.8))
    if left is None:
        saya(p)
    else:
        m.place(p, 'arm.L', left, (.8, .6, -.5))
    return p


OUT = cut((0, -1.0), (.80, -.62, .02), A(.10, -1.12, 1.30), 20)
THRU = cut((0, -1.55), (-.45, -.90, .03), A(-.32, -1.72, 1.44), -12)
END = cut((0, -1.65), (-.98, .05, .16), A(-.98, -1.12, 1.52), -30, 13)
HOLD = cut((0, -1.68), (-.97, .10, .19), A(-1.00, -1.06, 1.50), -32, 14)
BACK = cut((0, -.55), (-.60, -.70, -.35), A(-.62, -.80, 1.25), 0, 6, .40, (.3, -.2, -1))
HOME = hilt(m.fight(-1, .22, .75, 24, 6, (0, -.10)))
K = m.blink({}, 30, 64)
show(K, 'fx_cut', (HIT - 3, .55, (0, 0, 0), (0, 0, 55)), (HIT, 1.0, (0, 0, 0), (0, 4, 0)), (HIT + 4, 1.06, (0, -.06, 0), (0, 5, -14)), (HIT + 9, (1.10, 1.10, .3), (0, -.12, 0), (0, 5, -24)), (HIT + 10, 0, (0, -.12, 0), (0, 5, -26)))
show(K, 'fx_cut2', (HIT - 1, .8, (0, 0, 0), (0, 0, 30)), (HIT + 3, 1.05, (0, 0, 0), (0, -6, -6)), (HIT + 11, 1.15, (0, -.1, 0), (0, -6, -30)))
show(K, 'fx_cut3', (HIT, .85, (0, 0, 0), (0, 0, 20)), (HIT + 4, 1.03, (0, 0, 0), (0, 8, -10)), (HIT + 12, 1.14, (0, -.1, 0), (0, 8, -34)))
show(K, 'fx_line', (HIT - 1, (.2, 1, 1)), (HIT + 2, (1.1, 1, 1.3)), (HIT + 7, (1.25, 1, .7)), (HIT + 11, (1.35, 1, .05)))
show(K, 'fx_flash', (HIT, .5), (HIT + 2, 1.25), (HIT + 5, .9, (0, 0, 0), (0, 0, 14)), (HIT + 9, 0, (0, 0, 0), (0, 0, 30)))
for i, d in enumerate(FLY):
    r = .95 + .35 * (i % 3)
    show(K, f'fx_bit{i}', (HIT + 1, .6, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.25, tuple(d * .8 * r), (60, 30 * i, 40)), (HIT + 16, 1.0, tuple(d * 1.15 * r - A(0, 0, .10)), (130, 40 * i, 90)), (HIT + 23, 0, tuple(d * 1.3 * r - A(0, 0, .35)), (200, 50 * i, 140)))
m.play('attack', ATT, {11: COIL, 17: STILL, 31: STILL, 33: OUT, 35: THRU, HIT + 1: END, HIT + 14: HOLD, 58: BACK, 67: HOME, 71: HOME}, K,
       sword(lambda f: float(f <= 31 or f >= 67), lambda f: smooth_(f, 30, 33) * smooth_(f, 67, 61)), hit=HIT)

DEF, GA, GB = 66, 16, 48
GRAB = hilt(m.fight(-1, .30, .85, 28, 8, (0, .05)))


def guard(at, z_=1.30, y=-.74, lean=6):
    """The blade upright before him, the machine hand open behind it."""
    p = m.fight(-1, .50, 1.05, 22, lean, at)
    m.hold(p, -1, A(-.04, y, z_ - .06), (.10, -.10, 1), (.25, 1, 0), (-.9, .1, -.7))
    m.hold(p, 1, A(.03, y + .10, z_ + .56), (-1, .1, .35), (0, -1, 0), (.9, .3, -.6))
    return p


UPR, PUSH = guard((0, .05)), guard((0, .28), 1.27, -.62, 11)
K = m.blink({}, 30, 58, shut=.35)
for k in range(3):
    t = 2 * k
    show(K, f'fx_hex{k}', (GA - 5 + t, .2, (0, .3, 0)), (GA + t, 1.05, (0, 0, 0)), (GA + 3 + t, 1.0), (28, .97, (0, .05, 0)), (32, 1.04, (0, .10, 0)), (36, 1.0, (0, 0, 0)), (GB - t, 1.0, (0, 0, 0)), (GB + 6 - t, 0, (0, .25, 0)))
show(K, 'fx_ripple', (27, .2), (30, 1.0), (34, 1.5), (37, 0))
m.play('defend', DEF, {8: GRAB, 14: UPR, 26: UPR, 30: PUSH, 36: UPR, GB: UPR, 58: GRAB}, K,
       sword(lambda f: float(f <= 8 or f >= 58), lambda f: smooth_(f, 8, 12) * smooth_(f, 57, 52)), guard=(GA, GB))

# summon: he kneels with bowed head, rises, one arc of light to clear the air, the blade stands for a breath and goes home
KNEEL = hilt(m.fight(-1, 1.02, .82, 26, 20, (0, .10)))
KNEEL['head'], KNEEL['neck'] = (16, 0, -8), (10, 0, -6)
hilt(KNEEL)
RISE = hilt(m.fight(-1, .30, .80, 30, 6, (0, 0)))
SWEEP = cut((0, -.05), (-.86, -.30, .42), A(-.86, -.52, 1.62), -14, 2, .22)
SALUTE = cut((0, .0), (.06, -.20, 1), A(-.30, -.66, 1.34), 4, 0, .10, (.2, 1, 0))
SUM = 60
K = {0: {'eye.L': dict(scale=(1, .10, 1)), 'eye.R': dict(scale=(1, .10, 1))}, 9: {'eye.L': dict(scale=(1, .10, 1)), 'eye.R': dict(scale=(1, .10, 1))}, 14: {'eye.L': dict(scale=(1, 1.25, 1)), 'eye.R': dict(scale=(1, 1.25, 1))}, 20: {'eye.L': dict(scale=1), 'eye.R': dict(scale=1)}}
show(K, 'fx_cut2', (22, .45, (0, 0, .1), (0, -14, 40)), (26, .70, (0, 0, .1), (0, -14, 0)), (33, .78, (0, 0, .1), (0, -14, -26)))
show(K, 'fx_cut3', (23, .42, (0, 0, .1), (0, -14, 30)), (27, .62, (0, 0, .1), (0, -14, -6)), (35, .72, (0, 0, .1), (0, -14, -34)))
m.play('summon', SUM, {0: KNEEL, 11: KNEEL, 20: RISE, 25: SWEEP, 29: SWEEP, 37: SALUTE, 43: SALUTE, 51: hilt(rest()), SUM: READY}, K,
       sword(lambda f: float(f <= 21 or f >= 51), lambda f: smooth_(f, 21, 24) * smooth_(f, 51, 46)))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 5), ('body', 155, 25), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=59, yaw=22, pitch=-3, zoom=1.17, shift=(-.085, 0)), ao=0 if '--draft' in sys.argv else .4, ao_tint='#3a4458')

"""Grandslam, Captain of Champions: the ace of the court and the horned bulwark of the field in one body. A giant captain in orange and white plate, a rhino's
horn on the helmet between swept fins, one gauntlet as large as a shield, a cape cut like a pennant, a ball of lightning over the open hand.
Behind the shoulders stands the sign of the fused: a ring of gold light, broken into two halves.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape
from forge import _stitch

m = Human('grandslam', 'Grandslam, Captain of Champions', H=3.36, build=dict(mix=1.12, wide=1.22, legs=1.05, jaw=1.0, heads=8.4, arm=1.06), deck='Sports', role='fusion',
          attribute='THUNDER', type='Fused Warrior', level=8, atk=3100, defense=2000, accent='#9fe4ff', range='melee', reach=4.6,
          lore='Two captains swore that neither would ever kneel to the other, and so the light took both of them and gave back one. '
               'The bell that ends the game has not been rung since, for no one dares to stand beside it.')
U, P = m.U, m.P
O0, O1, O2, O3 = '#9c3a08', '#e2640f', '#f88a28', '#ffc887'              # the team orange, dark to light
W0, W1 = '#cbc8d6', '#fffaf2'
INK, INK1, INK2 = '#1b1a2c', '#2f2e48', '#4b4a6c'                       # the one dark trim
G0, G1, G2 = '#8a5410', '#f0b23a', '#ffe39a'
AIR, AIR2, AIR3 = '#58c8ff', '#b8efff', '#1f78e0'                       # lightning
SUN = '#ffd257'
V = lambda x, y, z: A(x, y, z) * U
deg_ = math.radians


def sq_(v, p):
    return np.sign(v) * np.abs(v) ** p


def pod(r, e=.55, seg=28, n=12, flat_=.8):
    """A smooth pillow: a ball that leans towards a box (e = 1 ball, .3 box)."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    rows = [np.array([[0, 0, -r[2]]])]
    for t in np.linspace(-pi / 2, pi / 2, n + 1)[1:-1]:
        c = sq_(cos(t), flat_)
        rows.append(np.stack([r[0] * c * sq_(cos(a), e), r[1] * c * sq_(sin(a), e), np.full(seg, r[2] * sq_(sin(t), flat_))], 1))
    return _stitch(rows + [np.array([[0, 0, r[2]]])], False, 180)


def turn_(prof, seg=32, res=2):
    return lathe([(r * U, z * U) for r, z in prof], seg, res, 180)


_ring = ring


def ring(R=1.0, r=.05, seg=32, sides=6, section=None, sharp=180):
    return _ring(R, r, min(seg, 36), min(sides, 6), section, sharp)


def cuff(limb, t, off, col, r=.022, flat_=1.0, mat='bone', n=30):
    """A band round a limb on both sides."""
    for q_ in ('.L', '.R'):
        a = np.linspace(0, 2 * pi, n, endpoint=False)
        Q, c_ = m.limb(limb + q_, np.full(n, t), a, off * U), m.limb(limb + q_, np.full(n, t), a, 0)
        mid = np.median(c_, 0)
        d_ = np.linalg.norm(Q - mid, axis=1)                             # a ray may meet the other leg: keep the ring on its own
        Q = mid + (Q - mid) * np.minimum(1, 1.15 * np.median(d_) / d_)[:, None]
        for _ in range(3):
            Q = (np.roll(Q, 1, 0) + Q * 2 + np.roll(Q, -1, 0)) / 4
        N = Q - Q.mean(0)
        m.add(cord(Q, N / np.linalg.norm(N, axis=1, keepdims=True), r * U, flat_, True, None, col, 8, mat), limb + q_)




def fin(o, d, nr, L, W_, cols, bone, bend=-10, thick=.060, tip=None, cup=-.16):
    """A smooth blade with a round tip: fins, plates."""
    g = petal(o, d, nr, L * U, W_ * U, bend, bud(16, .35, .55, .50), thick * U, cup, 18)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t)
    if tip:
        g.tint(tip, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .84, 1)), .80, .88))
    return m.add(g.use('bone'), bone)


def horn(pts, r, bone, cols=('#c9b48c', '#f6ead0', '#fffaf0'), base=1.0, seg=24):
    """A full, rounded horn in a gold ring."""
    p = spline(np.array(pts), 9)
    k = np.linspace(0, 1, len(p))
    rr = r * U * ((1 - k ** 1.5) * .93 + .07)
    g = tube(p, rr, seg, 1, sharp=180)
    q = np.clip(np.array([k[np.argmin(((p - v) ** 2).sum(1))] for v in g.v]), 0, 1)
    g.col[:, :3] = ramp([(0, cols[0]), (.35, cols[1]), (1, cols[2])], q)
    m.add(g.use('bone'), bone)
    d = unit(p[1] - p[0])
    m.add(ring(r * 1.10 * U, r * .20 * U, 36, 6).aim(p[0] + d * r * .22 * U, d).paint(G1).use('metal'), bone)


# ---------------------------------------------------------------- the suit and the great plates
m.hands(left=20, right=150, spread=.7)
leg_out = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
front = lambda c: smoothstep(-c.y, -4, 6)
m.shell(lambda c: lo(c.headless, 139.8 - c.z, (1.0 - c.sh) * 37, np.where(c.arm > -3, (1.0 - c.fo) * 24, 9)), .022, (INK1, INK2), None, mat='cloth', relax=8)
m.shell(lambda c: lo((c.fo - .80) * 24, hi(c.arm, c.hand)), .014, (INK1, INK1), None, mat='skin', relax=1)
low_ = lambda c: 109.0 - 3.0 * np.exp(-(c.ax / 7.0) ** 2) * front(c)
top_ = lambda c: 134.5 - c.z - .10 * np.maximum(c.ax - 7, 0) ** 1.35
m.shell(lambda c: lo(c.z - low_(c), top_(c), c.trunk + .5), .100, lambda c: ramp([(0, O0), (.45, O1), (1, O2)], (c.z - 106) / 22), W1, mat='bone', trim_r=.030, relax=20)
yoke = lambda c: 121.5 + .80 * np.maximum(c.ax - 1.0, 0) * front(c) - 1.0 * (1 - front(c))
m.shell(lambda c: lo(c.z - yoke(c), top_(c) + .4, c.trunk + .5), .150, (W0, W1), G1, mat='bone', trim_r=.016, relax=14, hides=False, sink=.08)
for z, h, o_, c in ((105.8, .34, .058, W1), (100.6, .34, .074, O1)):
    m.belt(z, h, o_, c, None, thick=.050, mat='bone')

# ---- the sign on the breast: a ball of light in a broken gold ring
p, nn, w = m.spot(0, 117.2)
so = p + nn * .125 * U
m.add(turn_([(0, -.05), (.27, -.05), (.30, 0), (.27, .05), (0, .055)], 40).aim(so, nn, UP).paint(INK1).use('bone'), 'chest')
sx = A(1, 0, 0)
for q in (1, -1):
    a = np.linspace(-1.22, 1.22, 18) + (0 if q > 0 else pi)
    up_ = np.cross(nn, sx)
    Q = so + nn * .070 * U + np.outer(cos(a) * .235 * U, sx) + np.outer((sin(a) * .235 + .018 * q) * U, up_)
    m.add(cord(Q, np.tile(nn, (18, 1)), .034 * U * np.minimum(1, .5 + 6 * np.minimum(np.linspace(0, 1, 18), np.linspace(1, 0, 18))), 1, False, None, G1, 10), 'chest')
m.add(ball((.125 * U, .125 * U, .080 * U), 22, 12).aim(so + nn * .06 * U, nn, UP).paint(AIR2).use('glow:' + AIR), 'chest')

# ---- the champion's belt
m.belt(96.0, .20, .100, INK1, G1, thick=.055, mat='skin')
f_ = m.torso(np.zeros(1), 96.0, np.array([.165 * U]))[0]
m.add(pod((.44 * U, .070 * U, .255 * U), .72, 36, 12).move(*f_).paint(G1).use('metal'), 'hips')
m.add(pod((.33 * U, .060 * U, .175 * U), .72, 32, 10).move(*(f_ + V(0, -.040, 0))).paint(O1).use('bone'), 'hips')
m.add(ball((.115 * U, .060 * U, .115 * U), 22, 12).move(*(f_ + V(0, -.090, 0))).paint(AIR2).use('glow:' + AIR), 'hips')
for q in (1, -1):
    o = m.torso(np.array([q * .95]), 96.0, np.array([.16 * U]))[0]
    e = unit(A(q * sin(.95), -cos(.95), 0))
    m.add(turn_([(0, 0), (.13, 0), (.145, .03), (.12, .06), (0, .07)], 28).aim(o, e, UP).paint(G1).use('metal'), 'hips')

# ---------------------------------------------------------------- the helmet: a closed visor, bars before the mouth, the horn of the rhino, the fins of the ace
HS = _helm_shape(m, keel=.050, muzzle=.070, wide=1.03, brow=.030, top=.545, jaw=.06)
F = Form(m, HS, 90, 50)
HC = m.HC
up1 = lambda c: 154.0 + .34 * c.ax
dn1 = lambda c: 148.0 + .30 * c.ax
vis = lambda c: lo(up1(c) - c.z, c.z - dn1(c), (1.30 - c.aa) * 9)
F.shell(lambda c: vis(c) + 1.4, .022, (INK, INK1), None, mat='bone', relax=4)
split = lambda c: 149.0 + .20 * c.ax - 2.4 * smoothstep(c.aa, 1.5, 2.8)
F.shell(lambda c: lo(-vis(c), c.z - split(c)), .070, lambda c: ramp([(0, O0), (.45, O1), (1, O2)], (c.z - 146) / 16), W1, mat='bone', trim_r=.017, relax=4)
F.shell(lambda c: lo(-vis(c), split(c) - c.z, c.z - 140.8), .066, lambda c: ramp([(0, W0), (1, W1)], (c.z - 141) / 6), G1, mat='bone', trim_r=.014, relax=4)


def on_visor(lift):
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        out = np.zeros(x.shape + (3,))
        for i in np.ndindex(x.shape):
            h = F.spot(x[i] / U * 22.16, 142 + (z[i] - (m.H - U)) / U * 22.16)
            out[i] = h[0] + h[1] * lift * U
        return out
    return f


for q, n in ((1, '.L'), (-1, '.R')):                                     # two slanted lights in the dark
    ez, ex = m.H - U + (152.0 - 142) / 22.16 * U, q * .205 * U
    c = on_visor(.03)(np.array(ex), np.array(ez))
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    e1, e2 = cos(t) * .125, np.where(sin(t) > 0, .55, 1.0) * sin(t) * .042 * (1 - .42 * cos(t))
    g = flat(np.stack([ex + q * e1 * U, ez + (e2 + .46 * e1) * U], 1), .008 * U, .006 * U, 5)      # one piece: a white heart that runs out into blue
    k = np.hypot((g.v[:, 0] - ex) / (.125 * U), (g.v[:, 2] - ez - .46 * q * (g.v[:, 0] - ex)) / (.036 * U))
    g.col[:, :3] = mix('#ffffff', AIR, smoothstep(k, .30, .95))
    m.add(onto(g, on_visor(.036), 0).use('glow:' + AIR), 'eye' + n)
for z_, r_, dp in ((146.6, .545, .02), (143.2, .530, .05)):              # two round bars before the jaw, from ear to ear
    a = np.linspace(-1.42, 1.42, 26)
    zz = (z_ - 142) / 22.16 * U + m.H - U
    Q = np.stack([r_ * 1.02 * U * sin(a), HC[1] - (r_ * 1.10 + dp) * U * cos(a) - .02 * U, zz + .10 * U * np.abs(sin(a)) ** 3], 1)
    m.add(tube(Q, .036 * U, 10, 1, sharp=180).paint(W1).use('bone'), 'head')
Q = np.array([HC + V(0, -.63, (z_ - 153.08) / 22.16) for z_ in (147.0, 145.0, 142.8)])
m.add(tube(Q, .034 * U, 10, 3, sharp=180).paint(W1).use('bone'), 'head')
m.hornbase = HC + V(0, -.36, .38)
horn([HC + V(0, -.34, .36), HC + V(0, -.66, .62), HC + V(0, -.86, 1.02), HC + V(0, -.80, 1.50)], .215, 'head')
horn([HC + V(0, .02, .52), HC + V(0, -.08, .74), HC + V(0, -.08, .98)], .120, 'head', seg=18)
for q in (1, -1):
    o, e = HC + V(q * .455, .06, -.02), unit(A(q, .02, .05))
    m.add(turn_([(0, -.06), (.20, -.06), (.23, .0), (.20, .07), (.15, .085), (.13, .05), (0, .045)], 34).aim(o, e, UP).paint(W1).use('bone'), 'head')
    m.add(ball((.115 * U, .115 * U, .070 * U), 20, 10).aim(o + e * .05 * U, e).paint(G1).use('metal'), 'head')
    for k, (u1, L, w_) in enumerate(((.60, 1.30, .36), (.28, 1.10, .33), (-.04, .86, .30))):
        d = unit(A(q * .26, 1, u1))
        fin(o + e * (.02 - .02 * k) * U + d * .10 * U + V(0, .04, .06 - .10 * k), d, unit(A(q, .06, .16)), L, w_, (O0, O1, O2) if k % 2 == 0 else (W0, W1, W1), 'head', -12, .060, W1 if k % 2 == 0 else None)

# ---- the collar
a = np.linspace(0, 2 * pi, 48, endpoint=False)
zc = lambda z: m.M(A(0, 0, z / 100))[2]
R_ = [np.stack([r_ * 1.10 * U * sin(a), P['neck'][1] - r_ * .95 * U * cos(a) - .02 * U, zc(z_) - dp * U * np.maximum(cos(a), 0) ** 2 + .10 * U * hi_ * np.maximum(-cos(a), 0) ** 2], 1)
      for r_, z_, dp, hi_ in ((.42, 138.0, 0, 1), (.50, 140.6, .12, 1.6), (.545, 141.0, .14, 1.6), (.585, 140.4, .14, 1.6), (.62, 138.4, .10, .8), (.68, 136.2, .08, 0), (.78, 134.4, .12, 0), (.70, 133.6, .12, 0))]
g = rings(R_)
g.col[:, :3] = ramp([(0, INK1), (.2, INK1), (.35, O2), (1, O1)], np.repeat(np.linspace(0, 1, 8), 48))
m.add(g.use('bone'), 'chest')
m.add(cord(R_[2], np.stack([sin(a), -cos(a), 0 * a + .5], 1), .032 * U, 1, True, None, G1, 8), 'chest')

# ---------------------------------------------------------------- shoulders: the great pads of the field, a rounded horn on each
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    big = 1.0 if q < 0 else .90
    c = P['shoulder'] * [q, 1, 1]
    for i, (R0, e, off, cols) in enumerate(((.92, A(q * .50, 0, .86), V(q * .02, .02, -.16), (O1, O2)), (.76, A(q * .92, 0, .40), V(q * .16, .02, -.36), (W0, W1)))):
        R = R0 * big * U; e = unit(e); fl = .66
        k = np.linspace(0, 1.25, 13)
        pf = [(R * sin(v), R * fl * cos(v)) for v in k] + [((R - .05 * U) * sin(v), (R - .05 * U) * fl * cos(v)) for v in k[::-1]]
        g = lathe(pf, 38, 1, 180).scale(1, 1.06, 1)
        g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], smoothstep(g.v[:, 2], R * fl * .3, R * fl))
        m.add(g.aim(c + off, e, FRONT).use('bone'), 'upper' + n)
        t = np.linspace(0, 2 * pi, 44, endpoint=False)
        for v, w_, col in ((1.25, .040, W1 if i == 0 else G1), (.98, .014, G1 if i == 0 else O1)):
            m.add(cord(np.stack([R * sin(v) * cos(t), 1.06 * R * sin(v) * sin(t), np.full(44, R * fl * cos(v) + .004 * U)], 1), np.stack([cos(t), sin(t), 0 * t + .5], 1), w_ * U, 1, True, None, col, 8, 'bone' if col != G1 else 'metal').aim(c + off, e, FRONT), 'upper' + n)
    e = unit(A(q * .50, 0, .86)); top = c + V(q * .02, .02, -.16) + e * .92 * big * .66 * U
    horn([top - e * .10 * U, top + V(q * .16, 0, .24) * big, top + V(q * .22, -.02, .56) * big, top + V(q * .14, -.05, .86) * big], .200 * big, 'upper' + n, seg=20)

# ---------------------------------------------------------------- the left arm: a plain plate, the open hand that carries the ball
one = lambda q: (lambda c: c.x * q)
m.shell(lambda c: lo((c.up - .50) * 29, (.93 - c.up) * 29, c.arm + 2), .060, (O1, O2), None, mat='bone', relax=8)
m.shell(lambda c: lo((c.fo - .12) * 24, (.90 - c.fo) * 24, c.arm, c.x), .075, lambda c: ramp([(0, W1), (1, W0)], c.fo), None, mat='bone', relax=8, lift=lambda c: .07 * smoothstep(c.fo, .6, .1))
E_, W_ = P['elbow'], P['wrist']
d = unit(W_ - E_)
for t_, r_, w_, col in ((.12, .315, .036, G1), (.88, .215, .036, O1)):
    m.add(ring(r_ * U, w_ * U, 34, 6).aim(E_ + (W_ - E_) * t_, d).paint(col).use('metal' if col == G1 else 'bone'), 'fore.L')

# ---------------------------------------------------------------- the right arm: the gauntlet, as large as a shield
E_, W_ = P['elbow'] * [-1, 1, 1], P['wrist'] * [-1, 1, 1]
d = unit(W_ - E_); LF = np.linalg.norm(W_ - E_) / U
p_ = unit(A(-1, 0, 0) - d * -d[0]); s_ = np.cross(d, p_); s_ = s_ if s_[1] < 0 else -s_       # outward, forward
at = lambda a_, b_, c_: E_ + (d * a_ + p_ * b_ + s_ * c_) * U
prof = [(-.16, .24), (-.24, .38), (-.16, .47), (.06, .52), (.45, .59), (.80, .67), (LF - .16, .73), (LF - .02, .745), (LF + .05, .70), (LF, .58), (LF - .20, .40)]
g = turn_([(r_, z_) for z_, r_ in prof], 48, 3).scale(1.0, 1.06, 1)
z_ = g.v[:, 2] / U
g.col[:, :3] = ramp([(-.1, O0), (.35, O1), (LF, O2)], z_)
m.add(g.aim(at(0, .05, 0), d, -s_).use('bone'), 'fore.R')
for z_, r_, w_, col in ((-.17, .455, .055, G1), (LF - .01, .735, .065, G1), (.20, .550, .024, W1)):
    m.add(ring(r_ * U, w_ * U, 44, 6).scale(1, 1.06, 1).aim(at(z_, .05, 0), d, -s_).paint(col).use('metal' if col == G1 else 'bone'), 'fore.R')
g = petal(at(-.02, .56, 0), d + p_ * .14, p_, LF * U, .76 * U, -3, bud(16, .25, .55, .55), .10 * U, -.34, 22)      # a white shield plate along the back of it
m.add(tone(g, [(0, W0), (.6, W1), (1, W1)], None, G1, .10).use('bone'), 'fore.R')
for q in (1, -1):                                                        # a line of lightning on each side of the plate
    t = np.linspace(0, 1, 9)
    Q = np.array([at(.16 + (LF - .34) * x, .05 + (.56 + .165 * x) * cos(.98), q * (.56 + .165 * x) * 1.06 * sin(.98) + .040 * (-1) ** i * (0 < i < 8)) for i, x in enumerate(t)])
    m.add(cord(Q, np.tile(unit(p_ * .55 + s_ * q * .83), (9, 1)), .030 * U, .8, False, None, AIR2, 8, 'glow:' + AIR), 'fore.R')
horn([at(-.06, .12, .0), at(-.42, .24, -.10), at(-.74, .40, -.16)], .270, 'fore.R', seg=20)
# the fist: one round block, four full fingers rolled in, a thumb across
g_, ax, pn = m.grip[-1]
kd = d; ka = unit(ax - kd * (ax @ kd)); kp = unit(np.cross(kd, ka)); kp = kp if kp @ pn > 0 else -kp      # along the arm, across towards the thumb, out of the palm
FS = 1.26                                                                # how much larger than life
fc = W_ + kd * .44 * U
hb = lambda a_, b_, c_: fc + (kd * a_ + ka * b_ + kp * c_) * FS * U
m.add(pod((.44 * FS * U, .36 * FS * U, .40 * FS * U), .60, 36, 18).aim(hb(-.02, 0, 0), kd, kp).grad(O1, O2, kd).use('bone'), 'hand.R')
for i in range(4):
    b_ = .345 - .23 * i
    m.add(pod((.122 * FS * U, .21 * FS * U, .165 * FS * U), .72, 22, 12).aim(hb(.36 - .02 * abs(i - 1.2), b_, -.10), kd, kp).paint(W1).use('bone'), 'hand.R')                    # knuckles
    m.add(pod((.116 * FS * U, .175 * FS * U, .20 * FS * U), .72, 22, 12).aim(hb(.36 - .02 * abs(i - 1.2), b_, .27), kp, -kd).paint(W1).use('bone'), 'hand.R')                   # middle joints
    m.add(pod((.110 * FS * U, .15 * FS * U, .16 * FS * U), .72, 20, 10).aim(hb(.10, b_, .40), kd, kp).paint(W0).use('bone'), 'hand.R')                                          # tips
    m.add(turn_([(0, 0), (.088, 0), (.098, .025), (.063, .063), (0, .073)], 18).aim(hb(.40, b_, -.285), -kp + kd * .2).paint(AIR2).use('glow:' + AIR), 'hand.R')     # a light on each knuckle
m.add(tube(np.array([hb(-.20, .40, .10), hb(.02, .47, .30), hb(.14, .30, .50), hb(.12, .06, .56)]), np.array([.15, .155, .145, .12]) * FS * U, 16, 5, sharp=180).paint(O2).use('bone'), 'hand.R')
m.add(ring(.52 * U, .060 * U, 40, 6).aim(W_ + kd * .06 * U, kd).paint(INK1).use('skin'), 'hand.R')
FIST = fc + kd * .62 * U                                                 # the face of the fist

# ---------------------------------------------------------------- legs: full thigh plates, great knees, long pads with three flutes
m.shell(lambda c: lo((c.th - .14) * 40, (.80 - c.th) * 40, c.leg + 2), .070, lambda c: ramp([(0, O2), (1, O1)], c.th), None, mat='bone', relax=10)
cuff('thigh', .785, .088, W1, .062)
m.shell(lambda c: lo((c.sh - .12) * 37, (.93 - c.sh) * 37, c.leg), .080, lambda c: ramp([(0, W1), (.7, W1), (1, W0)], c.sh), None, mat='bone', relax=8, lift=lambda c: .035 + .075 * smoothstep(c.sh, .6, .1) + .03 * smoothstep(c.sh, .7, .95))
cuff('shin', .135, .190, G1, .050, mat='metal'); cuff('shin', .91, .135, O1, .058)
k0 = len(m.parts)
m.shoes(O1, INK1, shaft=None, trim=None)
for g in m.parts[k0:]:                                                   # heavy boots
    g.v = g.v + g.normals() * (.060 * U * smoothstep(g.v[:, 2], .02 * U, .10 * U))[:, None] + (g.v - g.v.mean(0)) * [.42, .12, 0]
m.add(ball(.185 * U, 22, 14).move(*P['ankle']).paint(INK2).use('bone'), 'foot.L', mirror=True)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n, np.array([.01]), np.array([0.]), np.array([.05 * U]))[0]
    e = unit(FRONT + UP * .10)
    for r_, z_, c0, c1 in ((.36, .0, W0, W1), (.27, .075, O1, O2)):
        m.add(turn_([(0, .15), (.45 * r_, .135), (.82 * r_, .08), (r_, -.01), (.93 * r_, -.07), (0, -.07)], 34).scale(1, 1.16, 1).aim(o + e * z_ * U, e, UP).grad(c0, c1, 'z').use('bone'), 'shin' + n)
    m.add(ring(.275 * U, .024 * U, 34, 6).scale(1, 1.16, 1).aim(o + e * .080 * U, e, UP).paint(G1).use('metal'), 'shin' + n)
    dn = unit(P['ankle'] - P['knee']) * [q, 1, 1]
    for aa, L in ((-.52, .56), (0, .66), (.52, .56)):                    # three full flutes down the pad
        t_ = np.linspace(.20, .20 + L, 10)
        Q = m.limb('shin' + n, t_, np.full(10, aa), .135 * U + .060 * U * (1 - t_)); C_ = m.limb('shin' + n, t_, np.full(10, aa), 0)
        Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
        k = np.linspace(0, 1, 10)
        g = sweep(Q, Q - C_, .110 * U * np.sqrt(np.clip(np.minimum(k, 1 - k) / .12, .05, 1)), .062 * U, 0, 16)
        m.add(g.paint(O2 if aa == 0 else W1).use('bone'), 'shin' + n)
for q in (1, -1):                                                        # hip plates
    n = 'thigh.L' if q > 0 else 'thigh.R'
    for a_, L, w_, sp, cols, o_ in ((.86, 1.12, .84, .20, (O2, O1, O1), .16), (1.75, 1.34, 1.04, .24, (W1, W1, W0), .21)):
        o = m.torso(np.array([q * a_]), 95.5, np.array([o_ * U]))[0]
        r_ = unit(A(q * sin(a_), -cos(a_), 0))
        g = petal(o, -UP + r_ * sp, r_, L * U, w_ * U, 12, bud(20, .05, .92, .42), .085 * U, -.28, 24)
        g.col[:, :3] = ramp([(0, cols[0]), (.6, cols[1]), (1, cols[2])], g.t)
        g.tint(G1 if cols[0] == O2 else O1, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .88, 1)), .84, .90))
        m.add(g.use('bone'), n if a_ < 1 else 'hips')
m.panel(0, 94.5, 2.15, .92, (INK1, INK2), inside=O1, off=.13, tip=.55, trim=G1)
PB = f'pn{len(m._sk) - 1}x0b'                                            # the sign again, in gold, on the cloth


def broken(c, n, up, R, r_, put, core=None, tilt=0.0):
    """The sign of the fused: two half rings that no longer meet, round a small ball. put(geo) adds each part."""
    up = unit(up - n * (up @ n)); sd = np.cross(up, n)
    x, y = sd * cos(tilt) + up * sin(tilt), up * cos(tilt) - sd * sin(tilt)
    for q in (1, -1):
        a = np.linspace(-1.22, 1.22, 16)
        Q = c + np.outer(q * cos(a) * R, x) + np.outer(sin(a) * R + .08 * R * q, y)
        k = np.linspace(0, 1, 16)
        put(cord(Q, np.tile(n, (16, 1)), r_ * np.minimum(1, .45 + 6 * np.minimum(k, 1 - k)), .8, False, None, G1, 8))
    if core:
        put(ball((R * .48, R * .48, R * .22), 20, 8).aim(c, n, up).paint(core).use('glow:' + AIR if core == AIR2 else 'bone'))


b0, b1, _ = m.bones[PB]
broken(b0 + (b1 - b0) * .10 + V(0, -.055, 0), unit(A(0, -1, .10)), UP, .235 * U, .032 * U, lambda g: m.add(g, PB), AIR2)

# ---------------------------------------------------------------- the pennant: a cape with two long points
CL, CW, CF, CN, COFF = 5.55, 1.55, 1.30, 4, .34
hem_ = lambda u: .60 + .42 * np.abs(u) ** .85
LIN = '#6e2a14'
m.cape((O1, '#ff9c40'), CL, CW, CF, CN, None, 133, inside=LIN, hem=hem_, off=COFF)
g = m.parts[-1]                                                          # thicker cloth: the lining must not show through when the light model bends
g.v[:, 1] -= .050 * U * (np.abs(g.col[:, :3] - rgb(LIN)).max(1) < 1e-4)
for q in m.soft[-3:]:                                                    # heavy cloth: it follows late, and never flies over his head
    q.update(gain=.55, most=30)
_yb, _z1 = m.torso(pi, 127)[1] + COFF * U, m.M(A(0, 0, 1.33))[2]


def on_cape(u, q, o=0.0):
    """A point of the cape, as the kit lays it: u -1..1 across, q 0..1 down (before the hem), o metres outwards."""
    y = _yb + (.10 * q ** .5 + .55 * q ** 1.5) * U - .46 * U * np.abs(u) ** 2.6 * (1 - .6 * q)
    return np.stack([u * (CW * .66 + CF * q ** .8) * U, y + .070 * U * q ** .5 * cos(u * CN * pi) + o, _z1 - q * hem_(u) * CL * U - .10 * U * np.abs(u) ** 1.6 * (1 - q)], -1)


def cape_w(u, q):
    f = np.clip((q - .04) / .96, 0, 1) * 4
    L = {'capeL': np.clip(u / .8, 0, 1), 'capeR': np.clip(-u / .8, 0, 1)}
    L['capeM'] = 1 - L['capeL'] - L['capeR']
    w = {'chest': 1 - smoothstep(f, 0, .5)}
    for nm in L:
        for i in range(4):
            a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
            w[f'{nm}{i + 1}'] = a * (1 - (smoothstep(f, i + .5, i + 1.5) if i < 3 else 0)) * L[nm]
    t = sum(w.values())
    return {b: v / t for b, v in w.items()}


def band(u, q, half, col, mat='cloth', o=.040, nv=5):
    """A clean strip sewn on the cape along (u, q); half = half its height in q."""
    n = len(u)
    rows, us, qs = [], [], []
    for i in range(n):
        v = np.linspace(-1, 1, nv)
        qq = np.concatenate([q[i] + v * half[i], q[i] + v[::-1] * half[i]])
        oo = np.concatenate([o * U + .012 * U * (1 - v ** 4), np.full(nv, .016 * U)])
        uu = np.full(2 * nv, u[i])
        rows.append(on_cape(uu, qq, oo)); us.append(uu); qs.append(qq)
    g = _stitch(rows, False, 180)
    g.w = ('map', cape_w(np.concatenate(us), np.concatenate(qs)), 0)
    g.sharp = 181
    m.add(g.paint(col).use(mat))


uu = np.linspace(-1, 1, 57)                                              # two chevrons across the pennant
band(uu, .47 + .24 * np.abs(uu) ** 1.1, np.full(57, .050), W1)
band(uu, .605 + .22 * np.abs(uu) ** 1.1, np.full(57, .022), INK1)
band(uu, np.full(57, .972), np.full(57, .017), G1)
for q in (1, -1):                                                        # a white cord down both edges
    qq = np.linspace(.02, 1, 26)
    Q = on_cape(np.full(26, q * 1.0), qq)
    g = cord(Q, np.tile(A(0, 1, .1), (26, 1)), .034 * U, 1, False, None, W1, 8, 'cloth')
    w = cape_w(np.full(26 * 8 + 2, q * 1.0), np.concatenate([np.repeat(qq, 8), [.02, 1]]))
    g.w = ('map', w, 0)
    m.add(g)
for q in (1, -1):                                                        # and the broken ring, large, between the shoulders
    a = np.linspace(-1.25, 1.25, 22)
    k = np.linspace(0, 1, 22)
    cu, cq = .20 * q * cos(a) * 1.15, 0.285 + (.080 * sin(a) + .008 * q) / .72
    Q = on_cape(cu, cq, .045 * U)
    w = cape_w(np.repeat(cu, 8), np.repeat(cq, 8))
    g = cord(Q, np.tile(A(0, 1, .15), (22, 1)), .062 * U * np.minimum(1, .45 + 6 * np.minimum(k, 1 - k)), .55, False, None, G1, 8)
    g.w = ('map', {b: np.concatenate([v, v[:1], v[-1:]]) for b, v in w.items()}, 0)
    m.add(g)
cq = .285
o = on_cape(np.array(0.), np.array(cq), .03 * U)
g = ball((.150 * U, .150 * U, .060 * U), 24, 10).aim(o, A(0, 1, .10), UP).paint(AIR2).use('glow:' + AIR)
g.w = ('map', {b: np.full(len(g.v), float(v)) for b, v in cape_w(np.array(0.), np.array(cq)).items()}, 0)
m.add(g)

# ---------------------------------------------------------------- the sign of the fused: a ring of gold light in two halves
HB = A(0, m.torso(pi, 131)[1] + .62 * U, HC[2] - .05 * U)
HR = 1.52
for q, n in ((1, '.L'), (-1, '.R')):
    m.bone('halo' + n, HB, HB + V(q * .5, 0, 0), 'chest')
    a = np.radians(np.linspace(-78, 78, 34))
    k = np.linspace(0, 1, 34)
    prof_ = np.minimum(1, .30 + 5 * np.minimum(k, 1 - k))
    Q = HB + np.stack([q * HR * cos(a), 0 * a, HR * sin(a) + .10 * q], 1) * U
    N = np.stack([q * cos(a), 0 * a, sin(a)], 1)
    m.add(cord(Q, N, .070 * U * prof_, .8, False, None, SUN, 12, 'glow:' + SUN), 'halo' + n)
    Q2 = HB + np.stack([q * (HR - .21) * cos(a[3:-3]), 0 * a[3:-3], (HR - .21) * sin(a[3:-3]) + .10 * q], 1) * U
    m.add(cord(Q2, N[3:-3], .026 * U, 1, False, None, '#fff3c4', 8, 'glow:#fff3c4'), 'halo' + n)
    for b0 in (-52, 0, 52):                                              # three short rays on each half
        e = A(q * cos(deg_(b0)), 0, sin(deg_(b0)))
        o = HB + (e * (HR + .04) + A(0, 0, .10 * q)) * U
        L = .50 if b0 == 0 else .38
        g = petal(o, e, FRONT, L * U, .20 * U, 0, bud(10, .55, .8, .25), .07 * U, 0, 12).paint(SUN)
        m.add(g.use('glow:' + SUN), 'halo' + n)


# ---------------------------------------------------------------- the ball of lightning
def volley(R):
    out = {}
    for f in range(6):
        ax = np.eye(3)[f % 3] * (1 if f < 3 else -1)
        e1 = np.eye(3)[(f + 1) % 3]; e2 = np.cross(ax, e1)
        for s in range(3):
            nu, nv = 10, 6
            u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
            x = u * .985; y = (-1 + (2 * s + 1) / 3 + v * (1 / 3 - .015))
            d = ax + e1 * np.tan(x * pi / 4)[..., None] + e2 * np.tan(y * pi / 4)[..., None]
            d /= np.linalg.norm(d, axis=-1, keepdims=True)
            e = np.maximum(np.abs(u) ** 10, np.abs(v) ** 5)
            V_ = (d * (R * (1 - .045 * e))[..., None]).reshape(-1, 3)
            i = np.arange(nu * nv).reshape(nu, nv)
            Fc = [(i[a_, b], i[a_ + 1, b], i[a_ + 1, b + 1], i[a_, b + 1]) for a_ in range(nu - 1) for b in range(nv - 1)]
            g = Geo(V_, Fc, sharp=180)
            if (g.normals() * V_).sum() < 0:
                g.f = [q[::-1] for q in g.f]
            out.setdefault((s + f % 3) % 3 == 1, []).append(g)
    parts = [many(v).paint(O1 if k else W1).use('bone') for k, v in out.items()]
    for g in parts:
        g.sharp = 181
    return parts + [ball(R * .968, 24, 16).paint(INK1).use('skin')]



def bolt_(pts, r, seed=0, amp=.12, n=9, col=AIR, mat=None, core=True):
    """Lightning through the points: a crooked white core in a blue skin. -> parts"""
    rnd = np.random.default_rng(seed)
    p = spline(np.asarray(pts, float), 8) if len(pts) > 2 else np.asarray(pts, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); u = np.linspace(0, d[-1], n)
    Q = np.stack([np.interp(u, d, p[:, i]) for i in range(3)], 1)
    j = rnd.uniform(-1, 1, (n, 3)); j[0] = j[-1] = 0
    Q = Q + j * amp
    k = np.linspace(0, 1, n); rr = r * np.maximum(.12, 1 - .75 * k)
    a = tube(Q, rr * 2.1, 7, 1, 'flat', sharp=180)
    out = [a.paint(col, alpha=.45).use('fx') if mat is None else a.paint(AIR2).use(mat)]
    if core and mat is None:
        out.append(tube(Q, rr, 5, 1, 'flat', sharp=180).paint('#ffffff', alpha=.98).use('fx'))
    return out


BR = .56 * U
BC = A(3.2, 0, 1.5)                                                      # where it is modelled: apart, so that it bakes no shade on him
m.bone('ball', BC, BC + UP * BR, 'root')
for g in volley(BR):
    m.add(g.surface('smooth').move(*BC), 'ball')
for i in range(3):                                                       # crooked rings of light that run round it
    b = m.bone(f'arc{i}', BC, BC + unit(A(cos(i * 2.1), sin(i * 2.1), .5)) * BR, 'ball')
    rnd = np.random.default_rng(20 + i)
    e = unit(A(cos(i * 2.1), sin(i * 2.1), .5)); x = unit(np.cross(e, UP)); y = np.cross(e, x)
    t = np.linspace(0, 2 * pi * .82, 18)
    rr = BR * (1.24 + .10 * i) * (1 + .085 * np.where(np.arange(18) % 2, 1, -1) * rnd.uniform(.5, 1, 18))
    Q = BC + np.outer(rr * cos(t), x) + np.outer(rr * sin(t), y) + np.outer(rnd.uniform(-.09, .09, 18) * BR * 2, e)
    k = np.linspace(0, 1, 18)
    m.add(tube(Q, .030 * U * np.maximum(.25, sin(pi * k) ** .5), 7, 1, sharp=180).paint(AIR2).use('glow:' + AIR), b)
g_, ax_, pn_ = m.grip[1]


# ---------------------------------------------------------------- posture. Lengths in heads of his own.
def body(hips, rot, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
    return dict(hips=dict(loc=tuple(A(*hips) * U), rot=rot), spine=spine, chest=chest, neck=neck, head=head)


def feet(p, L, R):
    """(x, y, height, yaw, heel lift) of each foot, heads and degrees; knees look where the toes look."""
    for n, (x, y, z, yaw, lift, *k) in (('leg.L', L), ('leg.R', R)):
        W = quat((0, 0, yaw)) @ quat((lift, 0, 0))
        w = deg_(yaw)
        m.place(p, n, A(x * U, y * U, P['ankle'][2] + z * U), k[0] if k else (sin(w), -cos(w), .25), W)
    return p


def arms(p, L=None, R=None, lp=(.8, .5, -.9), rp=(-.8, .5, -.9)):
    if L is not None:
        m.place(p, 'arm.L', A(*L) * U, lp)
    if R is not None:
        m.place(p, 'arm.R', A(*R) * U, rp)
    return p



SH = P['shoulder'][2] / U


def drape(p, a2, a3, a1=0):
    """The cape falls from a bent back instead of standing off it (degrees at its second, third and first joint)."""
    for n in ('capeL', 'capeM', 'capeR'):
        p[n + '1'], p[n + '2'], p[n + '3'] = (a1, 0, 0), (a2, 0, 0), (a3, 0, 0)
    return p


def carry(p, at_, along=(1, -.25, 0), pole=(.8, .8, -.7)):
    """The ball floats over the open left palm."""
    return m.hold(p, 1, A(*at_) * U, along, (0, 0, 1), pole)


def ready(b=0.0):
    p = body((.10, .05, -.10 + .012 * b), (2, -4, -20), (-3 - b, 3, 4), (-5 - 1.6 * b, 3, 9), (3, 0, 4), (4 + b, -2, 12 + 3 * b))
    feet(p, (.42, -.50, 0, 16, 0), (-.62, .42, 0, -44, 0))
    carry(p, (1.92, -.95, SH - 1.42 + .05 * b))
    return arms(p, None, (-1.62, -.10, SH - 2.05 + .04 * b), rp=(-.9, .8, .1))


READY = ready()
m.stance(READY)


palm = lambda a_: np.array(a_.at('hand.L', g_ + pn_ * (BR * 1.55)))
ARC = [unit(m.bones[f'arc{i}'][1] - BC) for i in range(3)]


def crackle(a_, f, k=1.0):
    """The three rings of light turn round the ball, each at its own pace, and flicker."""
    for i in range(3):
        a_._set(f'arc{i}', Quaternion(Vector(ARC[i]), deg_((8, -12, 16)[i] * f)), None, k * (1 + .07 * math.sin(f * 2 * pi / 6 + i * 2)))


def ball_idle(a_, f):
    a_.put('ball', palm(a_) + A(0, 0, .035 * math.sin(2 * pi * f / 45)), quat((0, 0, 4 * f)))
    crackle(a_, f)


def halo_drift(K, L, amp=3.0):
    """At rest the two halves breathe: they draw apart and lean back together."""
    for f, k in ((0, 0), (L // 2, 1), (L, 0)):
        for q, n in ((1, 'halo.L'), (-1, 'halo.R')):
            K.setdefault(f, {})[n] = dict(loc=(q * .035 * k, 0, q * .03 * k), rot=(0, q * amp * k, 0))
    return K


m.play('idle', 90, {0: READY, 45: ready(1)}, halo_drift(m.blink({}, 28, 64), 90), ball_idle, loop=True, step=3)

# ---------------------------------------------------------------- light
REST = A(0, 0, 1.6)
to = lambda p: tuple(np.asarray(p, float) - REST)


def fxb(n, d=FRONT, L=.4):
    return m.bone(n, REST, REST + unit(d) * L, 'root')


def adds(parts, b):
    for g in parts:
        m.add(g, b)


for k in range(2):                                                       # the blow: a lance of lightning, straight to -Y, three metres long
    fxb(f'fx_lance{k}')
    adds(bolt_([REST, REST + A(0, -3.0, 0)], .085, 40 + k, .16, 13), f'fx_lance{k}')
    for j in range(3):
        b0 = 2 * pi * j / 3 + k
        e = A(cos(b0), 0, sin(b0))
        adds(bolt_([REST + A(0, -.3 - .5 * j, 0), REST + e * .42 + A(0, -.9 - .5 * j, 0), REST + e * .30 + A(0, -1.7 - .4 * j, 0)], .036, 60 + 7 * k + j, .10, 7), f'fx_lance{k}')
fxb('fx_comet')                                                          # the ball in its shell of light, a white head, a long tail
q = np.linspace(0, 1, 14) ** 1.8
prof = np.minimum(np.sqrt(np.clip(1 - (1 - np.minimum(q / .16, 1)) ** 2, 0, 1)), (1 - np.maximum(q - .16, 0) / .84) ** .9)
for r_, L, c0, c1, al in ((BR * 1.9, 3.0, AIR, AIR3, .55), (BR * 1.35, 2.0, '#ffffff', AIR2, .92)):
    a = np.linspace(0, 2 * pi, 24, endpoint=False)
    g = _stitch([np.stack([(p * r_ + .003) * cos(a), np.full(24, -r_ + L * x), (p * r_ + .003) * sin(a)], 1) for p, x in zip(prof, q)], False, 180)
    k = np.repeat(q, 24)
    g.col[:, :3] = mix(c0, c1, smoothstep(k, .05, .6)); g.col[:, 3] = al * (1 - smoothstep(k, .45, 1))
    m.add(g.use('fx').move(*REST), 'fx_comet')
fxb('fx_smack')                                                          # the fist meets the ball
m.add(star(1.5, 10, .16, '#ffffff', AIR2).aim(REST, FRONT, UP), 'fx_smack')
m.add(star(1.2, 8, .16, '#ffffff', SUN).aim(REST, unit(A(0, -.15, 1)), FRONT), 'fx_smack')
m.add(disc_ring(1.05, .20, 56, '#ffffff', AIR, 1, 0).aim(REST + A(0, .06, 0), FRONT, UP), 'fx_smack')
for i in range(3):                                                       # rings the ball tears open on its way
    fxb(f'fx_hoop{i}')
    m.add(disc_ring(1.0, .16, 48, '#ffffff', AIR if i != 1 else SUN, .95, 0).aim(REST, FRONT, UP), f'fx_hoop{i}')
fxb('fx_boom', UP)                                                       # where it lands: a crown of lightning on the floor
for i in range(10):
    b0 = 2 * pi * i / 10
    e = A(cos(b0), sin(b0), 0)
    hi_ = i % 2 == 0
    adds(bolt_([REST + e * .15, REST + e * (.75 if hi_ else .9) + UP * (.75 if hi_ else .10), REST + e * (1.25 if hi_ else 1.9) + UP * (1.55 if hi_ else .05)], .060 if hi_ else .050, 80 + i, .14, 8), 'fx_boom')
m.add(ball(.42, 22, 12).paint('#ffffff', alpha=.97).use('fx').move(*REST), 'fx_boom')
m.add(star(1.7, 10, .20, '#ffffff', AIR2).aim(REST + UP * .1, unit(A(0, .1, 1)), FRONT), 'fx_boom')
fxb('fx_floor', UP)
m.add(disc_ring(1.70, .30, 72, '#ffffff', AIR, .95, 0).move(*REST), 'fx_floor')
m.add(disc_ring(1.18, .10, 64, SUN, SUN, .95, .2).move(*REST), 'fx_floor')
fxb('fx_charge', UP)                                                     # light gathers round the raised gauntlet
for i in range(4):
    b0 = 2 * pi * i / 4
    pts = [REST + A(.62 * cos(b0 + t), .62 * sin(b0 + t), -.55 + .37 * j) for j, t in enumerate((0, .7, 1.4, 2.1))]
    adds(bolt_(pts, .034, 100 + i, .09, 9), 'fx_charge')
fxb('fx_sky', UP)                                                        # one stroke from above
adds(bolt_([REST + UP * 5.2, REST + A(.25, 0, 3.4), REST + A(-.20, 0, 1.6), REST], .15, 120, .22, 14), 'fx_sky')
adds(bolt_([REST + A(.12, 0, 2.9), REST + A(.75, .1, 1.9), REST + A(.95, .1, 1.2)], .055, 121, .12, 7), 'fx_sky')
adds(bolt_([REST + A(-.12, 0, 2.0), REST + A(-.70, -.1, 1.2), REST + A(-.85, 0, .5)], .050, 122, .12, 7), 'fx_sky')
SN_ = unit(A(0, -.93, .36))                                              # the guard leans back a little, so that it shows from above
fxb('fx_wall', SN_)                                                      # the closed ring: light joins the two halves, lightning runs across
SX = A(1, 0, 0); SY = unit(np.cross(SN_, SX)); SY = SY if SY[2] > 0 else -SY
RW = HR * U * 2.05
m.add(disc_ring(RW * .97, RW * .42, 72, AIR, AIR, .60, .05).aim(REST, SN_), 'fx_wall')
m.add(disc_ring(RW * .56, RW * .56, 56, AIR3, AIR, .12, .30).aim(REST, SN_), 'fx_wall')
for i in range(6):
    b0 = pi * i / 6 + .2
    e = SX * cos(b0) + SY * sin(b0)
    f_ = SX * -sin(b0) + SY * cos(b0)
    adds(bolt_([REST + e * RW * .95, REST + f_ * RW * .22 * (-1) ** i, REST - e * RW * .95], .030, 140 + i, .11, 13), 'fx_wall')
fxb('fx_hit', SN_)
m.add(star(1.45, 10, .18, '#ffffff', AIR2).aim(REST + SN_ * .04, SN_, UP), 'fx_hit')
m.add(disc_ring(1.0, .14, 56, '#ffffff', SUN, 1, 0).aim(REST + SN_ * .05, SN_, UP), 'fx_hit')
SPARK = []
for i in range(10):
    b0 = 2 * pi * i / 10
    n = fxb(f'fx_spark{i}', UP)
    m.add(ball((.030, .030, .13), 8, 6).move(*REST).paint((AIR2, SUN)[i % 2], alpha=.97).use('fx'), n)
    SPARK.append((n, unit(A(cos(b0), sin(b0), .55 + .4 * abs(sin(2 * b0))))))

# ---------------------------------------------------------------- moves

def curve(f, t):
    x = sorted(t)
    y = np.array([np.atleast_1d(np.asarray(t[k], float)) for k in x])
    v = np.array([float(pchip(x, list(y[:, i]), float(f))) for i in range(y.shape[1])])
    return float(v[0]) if len(v) == 1 else v


def halo_to(a_, f, w, pos, rot, sc, apart=0.0):
    """Take the two halves from behind his shoulders (w 0) to a place in the world (w 1): pos, rot (Quaternion of the ring), size, metres apart."""
    if w < 1e-3:
        return
    for q, n in ((1, 'halo.L'), (-1, 'halo.R')):
        p0, q0 = a_.at(n, HB), a_.d(n).to_quaternion()
        x = rot @ Vector((q * apart, 0, 0))
        off = rot @ Vector((0, 0, -.10 * q * U * sc * w))                # in the closed ring the step between the halves is gone
        a_.put(n, p0.lerp(Vector(pos) + x + off, w), q0.slerp(rot, w), 1 + (sc - 1) * w)


ATT, SM, HIT = 76, 33, 38
TOSS0 = carry(feet(arms(body((.05, .05, -.62), (10, 0, -8), (8, 0, 0), (8, 0, 2), (-4, 0, 0), (-14, 0, 4)), None, (-1.55, .35, SH - 2.35), rp=(-1, .8, .1)), (.55, -.75, 0, 14, 0), (-.70, .60, 0, -46, 0)), (1.20, -1.35, SH - 2.35))
TOSS1 = arms(feet(body((.02, -.10, -.08), (-4, 0, -16), (-6, 0, -4), (-9, 0, -6), (-4, 0, 6), (-14, 0, 12)), (.55, -.80, 0, 10, 0), (-.70, .60, 0, -52, 0)), (.75, -1.55, SH + 1.35), (-1.75, .85, SH - 1.75), (.9, .3, -.6), (-1, .6, -.2))
COIL = arms(feet(body((0, .30, -.72), (-6, 0, -48), (-6, 0, -10), (-8, 0, -14), (2, 0, 20), (-4, 0, 40)), (.62, -1.10, 0, 6, 0), (-.80, .95, 0, -70, 0)), (1.05, -1.75, SH + .55), (-1.65, 1.35, SH + .55), (.9, .3, -.5), (-1, .3, .3))
LEAP = arms(feet(body((0, -1.45, .85), (-8, 0, -40), (-8, 0, -9), (-10, 0, -12), (2, 0, 16), (0, 0, 34)), (.45, -2.05, 1.05, 4, 10), (-.60, -.35, 1.05, -50, 60)), (1.15, -3.15, SH + 1.35), (-1.55, -.75, SH + 2.55), (.9, .3, -.5), (-1, .1, .5))
STRIKE = arms(feet(body((0, -2.35, .55), (20, 0, 26), (14, 0, 8), (14, 0, 14), (-8, 0, -10), (-16, 0, -24)), (.50, -3.00, .55, 6, 0), (-.60, -1.35, .75, -40, 58)), (1.65, -1.75, SH - .1), (-.25, -4.25, SH + .75), (.9, .9, .1), (-1, -.1, .4))
THRU = arms(feet(body((0, -2.70, -.70), (30, 0, 40), (16, 0, 8), (18, 0, 14), (-12, 0, -12), (-26, 0, -30)), (.62, -3.80, 0, 10, 0), (-.78, -1.25, 0, -62, 24)), (1.75, -1.55, SH - .9), (.55, -4.45, SH - 1.95), (.9, .9, .2), (-1, .1, .6))
HOLD = arms(feet(body((0, -2.70, -.86), (24, 0, 38), (12, 0, 6), (12, 0, 12), (-8, 0, -12), (-26, 0, -30)), (.62, -3.80, 0, 10, 0), (-.78, -1.25, 0, -62, 18)), (1.75, -1.70, SH - 1.3), (.45, -4.35, SH - 2.3), (.9, .9, .2), (-1, .1, .6))
BACK = arms(feet(body((0, -1.25, -.22), (6, 0, 2), (2, 0, 0), (0, 0, 0), (0, 0, 0), (-6, 0, 0)), (.50, -1.70, 0, 14, 0), (-.62, -.55, .25, -46, 26)), (1.45, -1.9, SH - 1.8), (-1.55, -.9, SH - 1.9))
drape(STRIKE, -12, -6); drape(THRU, -34, -22, 6); drape(HOLD, -24, -12, 14); drape(BACK, 4, 0, 14)
SPOT = np.array(m._D(STRIKE, 'hand.R') @ Vector(FIST)) + A(0, -.72 * BR, .02)      # the face of the fist at the moment of the blow
END, FAR = A(-.05, -4.7, 1.15), A(-.05, -7.4, .75)                       # it goes through the one in front, and on


def ball_att(a_, f):
    h = palm(a_)
    crackle(a_, f, 1.25 if 16 < f < SM else 1.0)
    if f <= 8:
        a_.put('ball', h, quat((0, 0, 4 * f))); a_.p0 = h
    elif f <= SM:
        q = (f - 8) / (SM - 8)
        p_ = a_.p0 * (1 - q) + SPOT * q
        p_[2] += 4 * .95 * q * (1 - q)
        a_.put('ball', p_, quat((-18 * (f - 8), 0, 0)))
    elif f <= HIT + 3:
        q = (f - SM) / (HIT - SM)
        p_ = SPOT * (1 - q) + END * q if q <= 1 else END + (FAR - END) * (q - 1) / .6
        a_.put('ball', p_, quat((-50 * f, 0, 0)), (.85, 1.25, .85))
    elif f < 62:
        a_.put('ball', FAR, None, .0011)
    else:                                                                # a new one gathers over his hand
        a_.put('ball', h, quat((0, 0, 4 * (f - ATT))), max(.0011, min(1, (f - 61) / 6)))


K = halo_drift(m.blink({}, 58), ATT, 5)
for f_, v in ((24, 14), (SM, 26), (46, 10)):                             # the halves are thrown apart by the blow
    for q, n in ((1, 'halo.L'), (-1, 'halo.R')):
        K.setdefault(f_, {})[n] = dict(loc=(q * v * .008, 0, 0), rot=(0, q * v, 0))
DIR = unit(END - SPOT)
RT = deg(Vector((0, -1, 0)).rotation_difference(Vector(DIR)))
way = lambda f: SPOT + (END - SPOT) * (f - SM) / (HIT - SM)
fist = lambda p: np.array(m._D(p, 'hand.R') @ Vector(FIST - unit(FIST - W_) * .30 * U))
show(K, 'fx_charge', (14, .2, to(fist(TOSS1)), (0, 0, 0)), (20, 1.0, to(fist(COIL)), (0, 0, 90)), (24, 1.15, to(fist(COIL) * .7 + fist(LEAP) * .3), (0, 0, 180)), (28, 1.1, to(fist(LEAP)), (20, 0, 270)), (SM, .3, to(SPOT), (60, 0, 330)))
show(K, 'fx_smack', (SM - 1, .5, to(SPOT), RT), (SM + 1, 1.25, to(SPOT), RT), (SM + 6, .05, to(SPOT), RT))
show(K, 'fx_comet', (SM, (.8, .3, .8), to(SPOT), RT), (SM + 2, 1, to(way(SM + 2)), RT), (HIT, 1.1, to(END), RT), (HIT + 3, 1.05, to(FAR), RT), (HIT + 5, (.04, .04, .04), to(FAR), RT))
D_ = np.linalg.norm(END - SPOT) / 3.0
show(K, 'fx_lance0', (SM, (1, .15, 1), to(SPOT), RT), (HIT, (1.2, D_ * 1.05, 1.2), to(SPOT), RT), (HIT + 2, (1, D_ * 1.9, 1), to(SPOT), RT), (HIT + 6, (.12, D_ * 1.9, .12), to(SPOT), RT))
show(K, 'fx_lance1', (SM + 2, (.9, .5, .9), to(SPOT), RT), (HIT + 1, (1, D_ * 1.5, 1), to(SPOT), RT), (HIT + 8, (.10, D_ * 1.9, .10), to(SPOT), RT))
for i in range(3):
    f0 = (SM + 1, SM + 3, HIT + 1)[i]
    c = way(f0) if i < 2 else END * .55 + FAR * .45
    show(K, f'fx_hoop{i}', (f0, .3, to(c), RT), (f0 + 4, 1.0 + .15 * i, to(c), RT), (f0 + 10, .05, to(c), RT))
E0 = A(END[0], END[1], .06)
show(K, 'fx_boom', (HIT - 1, .2, to(E0), (0, 0, 0)), (HIT + 2, 1.15, to(E0), (0, 0, 20)), (HIT + 6, 1.1, to(E0), (0, 0, 70)), (HIT + 11, .06, to(E0), (0, 0, 100)))
show(K, 'fx_floor', (HIT, .2, to(E0)), (HIT + 6, 1.2, to(E0)), (HIT + 13, 1.55, to(E0)), (HIT + 17, .05, to(E0)))
for i, (n, d) in enumerate(SPARK):
    show(K, n, (HIT, .4, to(E0), (0, 0, 0)), (HIT + 6, 1.2, to(E0 + d * 1.3), (60, 0, 36 * i)), (HIT + 14, 1.0, to(E0 + d * 2.0 - A(0, 0, .3)), (120, 0, 36 * i)), (HIT + 21, .05, to(E0 + d * 2.3 - A(0, 0, 1.0)), (170, 0, 36 * i)))
m.play('attack', ATT, {8: TOSS0, 14: TOSS1, 21: COIL, 24: COIL, 29: LEAP, SM: STRIKE, HIT: THRU, 48: HOLD, 62: BACK}, K, ball_att, step=1, hit=HIT)

DEF, GA, GB, KN = 68, 13, 48, 28
BRACE = arms(feet(body((0, .15, -.92), (10, 0, 26), (8, 0, 2), (6, 0, 4), (-4, 0, -8), (-16, 0, -18)), (.95, .95, 0, 60, 0), (-.62, -1.05, 0, -8, 0)), (.62, -1.45, SH - .95), (-.28, -1.95, SH + .30), (.9, .2, -.8), (-1, -.3, -.9))
SHOVE = arms(feet(body((0, .50, -1.06), (4, 0, 28), (4, 0, 2), (2, 0, 4), (-2, 0, -8), (-8, 0, -18)), (.95, .95, 0, 60, 0), (-.62, -1.05, 0, -8, 0)), (.60, -1.15, SH - .95), (-.28, -1.62, SH + .22), (.9, .2, -.8), (-1, -.3, -.9))
CALL = arms(feet(body((.05, .10, -.42), (2, 0, 4), (0, 0, 0), (-2, 0, 0), (0, 0, 0), (-4, 0, 0)), (.75, .10, 0, 36, 0), (-.66, -.40, .10, -24, 10)), (1.75, -1.35, SH + .15), (-1.75, -1.25, SH - .55), (.9, .5, -.5), (-.9, .5, -.4))
GC = A(0, -1.72, 1.86)
RG = Vector((0, -1, 0)).rotation_difference(Vector(SN_))


def guard_live(a_, f):
    h = palm(a_)
    w = curve(f, {0: 0, 3: 0, GA - 2: 1, GB + 1: 1, GB + 13: 0, DEF: 0})
    spin = Quaternion(Vector(SN_), deg_(curve(f, {0: -180, 3: -180, GA + 1: 0, 26: 14, GB: 40, GB + 13: 0, DEF: 0}) if f <= GB else 40 * w))
    ap = curve(f, {0: .5, 7: .55, GA: 0, GB: 0, GB + 5: .35, DEF: .3})
    push = curve(f, {0: 0, 26: 0, KN + 1: .20, 36: 0, DEF: 0})
    halo_to(a_, f, w, GC + A(0, push, 0), spin @ RG, 2.05, ap)
    k = curve(f, {0: 1, 5: 1, 12: 0, GB + 6: 0, GB + 14: 1, DEF: 1})      # the ball melts into the ring and comes back
    crackle(a_, f)
    a_.put('ball', h * k + (GC + A(0, .1, 0)) * (1 - k), quat((0, 0, 4 * (f - DEF * (f > 34)))), max(.0011, k))


K = m.blink({}, KN, 60, shut=.4)
gc = to(GC)
show(K, 'fx_wall', (GA - 4, .15, gc, (0, 0, 0)), (GA + 1, 1.04, gc), (GA + 4, 1, gc), (KN - 1, 1, gc), (KN + 1, 1.04, to(GC + A(0, .2, 0))), (36, 1, gc), (GB, 1, gc), (GB + 5, .06, gc))
show(K, 'fx_hit', (KN - 1, .3, gc), (KN + 2, 1.25, gc), (KN + 9, .05, gc))
for i, (n, d) in enumerate(SPARK):
    e = SX * d[0] + SY * d[1] + SN_ * .8
    show(K, n, (KN, .4, gc, (0, 0, 0)), (KN + 6, 1.0, to(GC + e * 1.0), (60, 0, 36 * i)), (KN + 14, .05, to(GC + e * 1.6 - A(0, 0, .4)), (120, 0, 36 * i)))
m.play('defend', DEF, {6: CALL, GA: BRACE, KN - 1: BRACE, KN + 2: SHOVE, 38: BRACE, GB: BRACE}, K, guard_live, step=1, guard=(GA, GB))

# ---- summon: curled up inside the turning ring; lightning strikes the lifted gauntlet, the ring breaks and stands behind him, the ball ignites
SUML = 66


def curled(head, z=0.0):
    p = feet(body((0, .10, -2.05 + z), (30, 0, 0), (20, 0, 0), (18, 0, 0), (10, 0, 0), (head, 0, 0)), (.62, -1.05, 0, 14, 0), (-.50, 1.25, .24, -12, 60, (-.22, -1, -.5)))
    drape(p, -36, -26)
    return arms(p, (.45, -1.55, SH - 3.30 + z), (-.35, -1.75, SH - 3.05 + z), (1, .1, -.3), (-1, .1, -.3))


C0, C1_ = curled(18), curled(-24, .06)
CATCH = arms(feet(body((0, .05, -.35), (-2, 0, -12), (-4, 0, -4), (-6, 0, -6), (-4, 0, 4), (-22, 0, 8)), (.72, -.60, 0, 18, 0), (-.72, .50, 0, -46, 0)), (1.75, -.45, SH - 1.75), (-.72, -.62, SH + 2.35), (.9, .7, -.2), (-1, .1, .2))
ROAR = carry(arms(feet(body((.02, .05, -.42), (6, 0, -14), (-4, 0, 2), (-8, 0, 4), (0, 0, 2), (-8, 0, -4)), (.78, -.66, 0, 18, 0), (-.78, .52, 0, -48, 0)), None, (-2.0, -.65, SH - 1.15), rp=(-.8, .8, -.2)), (2.30, -.90, SH - 1.42))
TOP = np.array(m._D(CATCH, 'hand.R') @ Vector(FIST))
FLAT = Quaternion((1, 0, 0), deg_(90))


def summon_live(a_, f):
    w = curve(f, {0: 1, 26: 1, 42: 0, SUML: 0})
    z = curve(f, {0: .75, 9: .75, 20: 1.55, 27: 2.35, 42: 2.6, SUML: 2.6})
    tilt = curve(f, {0: 74, 9: 78, 20: 88, 27: 60, 42: 0, SUML: 0})
    turn = curve(f, {0: -300, 27: 0, SUML: 0})
    sc = curve(f, {0: 2.0, 9: 2.05, 20: 2.3, 28: 2.7, 42: 1, SUML: 1})
    ap = curve(f, {0: 0, 21: 0, 28: .55, 42: .2, SUML: 0})
    halo_to(a_, f, w, A(0, .05, z), Quaternion((0, 0, 1), deg_(turn)) @ Quaternion((1, 0, 0), deg_(tilt)), sc, ap)
    h = palm(a_)
    crackle(a_, f, 1 + .5 * curve(f, {0: 0, 40: 1, 52: 0, SUML: 0}))
    a_.put('ball', h, quat((0, 0, 4 * (f - SUML))), .0011 if f < 38 else curve(f, {38: .01, 46: 1.18, 51: 1, SUML: 1}))


K = {}
for f_, v in ((0, .06), (9, .06), (14, 1.25), (24, 1), (SUML, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_sky', (24, (.5, 1, .5), to(TOP)), (26, (1.2, 1, 1.2), to(TOP), (0, 0, 0)), (28, (.7, 1, .7), to(TOP), (0, 0, 70)), (30, (1.1, 1, 1.1), to(TOP), (0, 0, 140)), (35, (.08, 1, .08), to(TOP), (0, 0, 170)))
show(K, 'fx_charge', (24, .4, to(TOP - A(0, 0, .3)), (0, 0, 0)), (28, 1.25, to(TOP - A(0, 0, .35)), (0, 0, 90)), (34, 1.0, to(TOP - A(0, 0, .5)), (0, 0, 200)), (39, .08, to(TOP - A(0, .2, 1.0)), (0, 0, 280)))
gd = to((0, .05, .05))
show(K, 'fx_floor', (25, .2, gd), (32, .95, gd), (39, 1.25, gd), (43, .05, gd))
for i, (n, d) in enumerate(SPARK):
    show(K, n, (26, .4, to(TOP), (0, 0, 0)), (32, 1.1, to(TOP + d * .9), (60, 0, 36 * i)), (42, .9, to(TOP + d * 1.4 - A(0, 0, .7)), (120, 0, 36 * i)), (50, .05, to(TOP + d * 1.6 - A(0, 0, 1.8)), (170, 0, 36 * i)))
hp = np.array(m._D(ROAR, 'hand.L') @ Vector(g_ + pn_ * BR * 1.55))
show(K, 'fx_smack', (40, .15, to(hp), (0, 0, 0)), (44, .62, to(hp)), (49, .04, to(hp)))
m.play('summon', SUML, {0: C0, 9: C0, 15: C1_, 24: CATCH, 32: CATCH, 42: ROAR, 48: ROAR, SUML: READY}, K, summon_live, step=1)


# ---------------------------------------------------------------- fewer triangles where nobody sees them
def slim(g, n):
    v0, w0 = g.v.copy(), g.w
    g.decimate(n)
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)


_obj = m._make_object


def _lean(name, parts):
    for g in parts:
        k = sum(len(f) - 2 for f in g.f)
        if not g.fx and list(g.w[1])[0][:2] != 'fx' and k > 1500 and g.sharp != 181:
            shell_ = g.mat == 'bone' and g.w[0] == 'map' and 'head' not in g.w[1]
            if shell_ and k < 2300:                                     # its border would fray
                continue
            if 'capeL1' in g.w[1]:
                slim(g, int(k * .66)); continue
            slim(g, int(k * (.48 if g.mat in ('skin', 'metal') else .42 if g.mat == 'cloth' else .57)))
    return _obj(name, parts)


m._make_object = _lean

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [('body', -135, 58), ('body', 45, 58), ('body', 8, -4), ('body', 90, 5)], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.preview(sys.argv[1], (((A(0, 0, 4.4 * U), 10 * U), 20, 0), ((A(0, 0, 4.4 * U), 10 * U), 160, 8), ('head', 30, -2), ('chest', 20, 4)), None, 0, size=700)
    else:
        m.finish(card=dict(clip='summon', frame=49, yaw=36, pitch=-3, zoom=1.04, shift=(0, -.01)), soft=1, ao_tint='#5a2a2a', ao=0 if '--draft' in sys.argv else .5)

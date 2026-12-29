"""Sorbelle, Frost Duellist: a fencer sealed in a coat that is wound round her like soft ice, one long roll from the waist to a trailing point.
A closed visor of frozen sugar with two cold lights behind it, a crown of turned cream, two daggers of white cream in waffle cones, mist at her feet.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _h

m = Human('sorbelle', 'Sorbelle, Frost Duellist', H=1.78, build='f', skin='#ffe3d2', deck='Candy', role='small', attribute='WATER', type='Warrior',
          level=4, atk=1800, defense=1100, accent='#8fe4ff', range='melee', reach=2.7,
          lore='She has fought one hundred duels, all of them in midsummer. The witnesses remember only the snow, and how quiet it was afterwards.')
U = m.U
m.budget = 120000
P0, P1, P2, P3 = '#c9477f', '#ff8fc0', '#ffb3d4', '#ffe0ec'            # strawberry ice, deep to light
C0, C1, C2 = '#eab6c6', '#fff1ea', '#ffffff'                            # cream
D0, D1, D2 = '#4b1733', '#7d2c55', '#b04d7e'                            # dark cherry, the suit under the coat
W0, W1, W2 = '#a8622a', '#dd9a4a', '#f9d592'                            # waffle
I0, I1, I2, I3 = '#1c4f7c', '#4fb4e2', '#a9e9ff', '#f2fdff'            # frozen sugar
CREAM = '#fff4ec'


# ---------------------------------------------------------------- soft ice
def roll(x, p=.62):
    """Cross-section of the wound rope: 0 in the groove, 1 on the back of the roll."""
    return ((sin(pi * x) ** 2 + .012) / 1.012) ** (p / 2)


def swirl(P, R, turns, amp=.20, k=30, cols=(P0, P1, P3), up=None, phase=0.0, ends=None, close=True, starts=1, hand=1):
    """Soft ice wound along the path P into one tapering cone. R: radii, a number or a pair (side, front) a point. ends = colours at the tip."""
    P = np.asarray(P, float); n = len(P)
    R = np.asarray(R, float); R = np.stack([R, R], 1) if R.ndim == 1 else R
    T, S, N = frame_along(P, UP if up is None else up)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = d[-1]; d /= L
    a = np.arange(k) * 2 * pi / k
    rows, H, D = [], [], []
    for i in range(n):
        w = roll(starts * a / (2 * pi) + phase)
        q, b = 1 - amp + amp * w, a - hand * 2 * pi * turns * d[i] / starts          # the mesh winds with the cream, so every groove is one clean edge
        rows.append(P[i] + np.outer(q * cos(b) * R[i, 0], S[i]) + np.outer(q * sin(b) * R[i, 1], N[i]))
        H.append(w); D.append(np.full(k, d[i]))
    g = rings(rows, close)
    h, t = np.concatenate(H + ([[.5, .5]] if close else [])), np.concatenate(D + ([[0, 1]] if close else []))
    g.col[:, :3] = ramp([(0, cols[0]), (.45, cols[1]), (1, cols[2])], h)
    if ends:
        g.col[:, :3] = mix((0, 0, 0), (1, 1, 1), 0 * t) + g.col[:, :3] * (1 - smoothstep(t, .25, .95))[:, None] + ramp([(0, ends[0]), (.45, ends[1]), (1, ends[2])], h) * smoothstep(t, .25, .95)[:, None]
    g.t = t
    return g.use('bone')


def frost(R, r, arms=6, col=C2, mat='bone', two=True):
    """A snow crystal of round sugar rods looking along +Z."""
    out = []
    for i in range(arms):
        a = 2 * pi * i / arms
        e, s = A(cos(a), sin(a), 0), A(-sin(a), cos(a), 0)
        out.append(tube([e * R * .10, e * R * .55, e * R * .94, e * R * 1.02], [r, r * .95, r * .75, r * .2], 6, 1, 'none', sharp=180))
        for f, l in (((.55, .30), (.78, .19)) if two else ((.62, .28),)):
            for q in (1, -1):
                out.append(tube([e * R * f, e * R * (f + l * .62) + s * q * R * l * .8], [r * .85, r * .2], 5, 1, 'none', sharp=180))
    out.append(ball((R * .17, R * .17, r * 1.3), 12, 6))
    return many(out).paint(col).use(mat)


def lighter(n0, share):
    """Thin the parts added since n0; each hangs evenly on its bones, so the weights stay true."""
    for g in m.parts[n0:]:
        w = {k: float(np.mean(v)) for k, v in g.w[1].items()} if g.w[0] == 'map' else None
        g.decimate(int(sum(len(q) - 2 for q in g.f) * share))
        if w:
            g.w = ('map', {k: np.full(len(g.v), v) for k, v in w.items()}, 0)


def stone(at, r, col='#7fdcff', bone=None):
    """A round stone in a gold ring."""
    p, n, w = at
    r *= U
    for g in (ring(r * 1.12, r * .26, 24, 8, sharp=180).paint(GOLD).use('metal'), ball((r, r, r * .66), 18, 10).grad('#1f6fa6', '#d8f8ff', 'y').use('gem')):
        g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT)
        m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))


# ---------------------------------------------------------------- the woman, her suit
m.hands(left=232, right=232)
for i in (1, -1):
    _g, _a, _p = m.grip[i]
    m.grip[i] = (_g + (np.cross(_a, _p) * .155 * U if i < 0 else np.cross(_p, _a) * .155 * U) - _p * .205 * U, _a, _p)
m.suit(D0, lines=False)

# ---- the head: visor of frozen sugar, a crown of soft ice, a long twist of cream behind
helm_ = _h._helm_shape(m, keel=.085, muzzle=.055, wide=.98, brow=.0, top=.52, jaw=.24)
F = Form(m, helm_, 100, 58)
H_ = lambda *q: np.array([m.HC + A(*x) * U for x in q])
edge = lambda c: (1.02 - c.aa) * 10 - .16 * np.maximum(149 - c.z, 0) + .10 * np.maximum(c.z - 152, 0)
ice = lambda c: ramp([(0, I3), (.22, I2), (.50, I1), (.80, I0), (1, I0)], np.clip(1.18 - np.hypot(c.ax / 8.6, (c.z - 151.5) / 9.5) * 1.06, 0, 1))
F.shell(lambda c: lo(edge(c), c.z - 138.6 - .10 * c.ax), .045, ice, CREAM, mat='gem', trim_r=.026, trim_mat='bone', relax=2)
F.shell(lambda c: lo(-edge(c) + .8, c.z - 139.4), .026, lambda c: ramp([(0, P0), (.5, P1), (1, P2)], (c.z - 139) / 20), None, mat='bone')


def on_visor(x, z):
    x, z = np.asarray(x, float) / U, np.asarray(z, float) / U
    el = np.arcsin(np.clip(z / .52, -.98, .98))
    return helm_(np.arcsin(np.clip(x / (.43 * np.maximum(cos(el), .2)), -.98, .98)), el)


for q, n in ((1, '.L'), (-1, '.R')):                                     # two narrow lights behind the ice
    c = on_visor(q * .19 * U, -.02 * U)
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    ex, ez = cos(t) * .125, np.where(sin(t) > 0, .55, 1.0) * sin(t) * .042 * (1 - .50 * cos(t))
    for k, cc, l in ((1.16, '#2f9fe0', .050), (.86, '#a5efff', .058), (.50, '#ffffff', .066)):
        o = np.stack([q * (.195 + ex * k), -.015 + ez * k + .50 * ex * k], 1) * U
        g = onto(flat(o, .006 * U, .003 * U, 2), on_visor, l * U); g.sharp = 180
        m.add(g.paint(cc).use('glow:' + ('#ffffff' if k < .6 else '#8fe4ff')), 'eye' + n)
m.bone('shout', m.HC, m.HC + A(0, 0, .08 * U), 'head')
zb = lambda c: 153.9 + .50 * c.ax                                         # a hard brow of cream over the ice, drawn down to a point between the eyes
F.shell(lambda c: lo(c.z - zb(c) + 2.6 * np.exp(-(c.ax / 1.3) ** 2), zb(c) + 1.9 - .06 * c.ax - c.z, (1.16 - c.aa) * 10), .085, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], (c.z - 151) / 9), GOLD, mat='bone', trim_r=.013, relax=2)
e_ = np.linspace(-.10, -1.02, 18)                                       # the keel of the visor: one ridge of clear ice
P = helm_(np.zeros(18), e_); nn = np.gradient(P, axis=0); nn = np.stack([0 * e_, nn[:, 2], -nn[:, 1]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
m.add(cord(P + nn * .044 * U, nn, U * np.linspace(.008, .022, 18), .8, False, None, I3, 10, 'gem'), 'head')
for q_ in (1, -1):
    for k in range(3):                                                   # breath: three slits in the ice on each side
        P = [F.spot(q_ * (2.2 + 1.25 * k + .10 * v), 145.3 + .30 * k + v) for v in np.linspace(-1.15 + .2 * k, 1.15 - .2 * k, 7)]
        p_, nn = np.array([a[0] for a in P]), np.array([a[1] for a in P])
        m.add(cord(p_ + nn * .047 * U, nn, np.array([.3, .85, 1, 1, 1, .85, .3]) * .014 * U, .5, False, None, '#123a5e', 8, 'bone'), 'head')
q = spline(H_((0, -.10, .02), (0, -.06, .20), (0, .02, .34), (0, .15, .46), (0, .33, .55), (0, .56, .60), (0, .82, .62), (0, 1.00, .66), (0, 1.13, .78)), 6)
t = np.linspace(0, 1, len(q))
r = np.interp(t, [0, .05, .14, .30, .46, .62, .80, .93, 1], [.42, .495, .505, .445, .345, .235, .125, .050, .006])
g = swirl(q, np.stack([r * .95 * U, r * 1.02 * U], 1), 1.55, .13, 50, up=A(0, -1, .3), ends=(P1, P3, C2), starts=5)
m.add(g, 'head')
o = m.HC + A(0, -.545, .085) * U                                        # the diadem: three leaves of white sugar that sweep back from the brow over the crown
for q_ in (1, -1):
    d = unit(A(q_ * .62, -.02, .80)); nr = unit(A(q_ * .30, -1, .45))
    m.add(tone(petal(o + A(q_ * .03, .01, .01) * U, d, nr, .74 * U, .21 * U, 50, bud(15, .9, .45, .40), .036 * U, -.16, 14, -20, .014), [(0, C0), (.4, C1), (1, C2)], C0, GOLD, .13).use('bone'), 'head')
m.add(tone(petal(o - A(0, .02, .01) * U, unit(A(0, -.06, 1)), FRONT, 1.05 * U, .25 * U, 50, bud(16, .9, .45, .42), .042 * U, -.16, 16, -40, .022), [(0, C0), (.4, C1), (1, C2)], C0, GOLD, .13).use('bone'), 'head')
stone((o + A(0, -.045, .10) * U, unit(A(0, -1, .25)), None), .062, '#7fdcff', 'head')
for q_ in (1, -1):                                                       # hinge of the visor: a gold disc with a snow crystal
    o, d = m.HC + A(q_ * .43, .0, -.06) * U, unit(A(q_, -.10, .04))
    m.add(lathe([(0, -.05 * U), (.155 * U, -.05 * U), (.185 * U, .0), (.16 * U, .035 * U), (0, .04 * U)], 32, 2, 180).aim(o, d, UP).paint(GOLD).use('metal'), 'head')
    m.add(frost(.12 * U, .016 * U).aim(o + d * .05 * U, d, UP), 'head')
p = H_((0, .40, .04), (0, .74, .04), (.05, 1.02, -.36), (.12, 1.10, -1.05), (.05, 1.06, -1.80), (-.10, 1.20, -2.55), (-.06, 1.52, -3.15), (.08, 1.92, -3.45), (.14, 2.16, -3.38))
f = spline(p, 6)
C = m.chain('tail', [f[0], f[len(f) // 4], f[len(f) // 2], f[len(f) * 3 // 4], f[-1]], 'head')
m.soft.append(dict(bones=C, w=.44, gain=.75, amp=2.4, phase=1, most=20))
t = np.linspace(0, 1, len(f))
m._hang(swirl(f, U * np.interp(t, [0, .07, .25, .6, .85, 1], [.12, .17, .185, .135, .075, .006]), 3.4, .24, 24, (P0, P1, C1), up=A(1, 0, 0), ends=(P1, P3, C2), starts=3), C, p)
m.add(lathe([(.10 * U, -.06 * U), (.20 * U, -.06 * U), (.235 * U, .0), (.20 * U, .06 * U), (.10 * U, .06 * U)], 32, 2, 180).aim(p[0] + A(0, .20, .0) * U, unit(A(0, 1, -.1)), UP).paint(GOLD).use('metal'), 'head')
n0 = len(m.parts); m.gorget((P0, P2), 2, GOLD, high=142.6, point=3.0, wide=.97); lighter(n0, .55)

b_ = np.linspace(0, 2 * pi, 40, endpoint=False)                          # a rolled collar of cream closes the gap under the helmet
c_ = cord(m.P['neck'] * [0, 1, 0] + A(0, .01 * U, m.M(A(0, 0, 1.418))[2]) + np.stack([.245 * sin(b_), -.235 * cos(b_), 0 * b_], 1) * U, np.stack([sin(b_), -cos(b_), 0 * b_], 1), .068 * U, 1, True, None, CREAM, 10, 'bone')
m.add(c_.grad(C0, C2), 'neck')

# ---- the jacket of a fencer: pink, a cream plastron buttoned to one side
bust = lambda c: 134.0 - c.z - .14 * np.maximum(c.ax - 9, 0) ** 1.3
m.shell(lambda c: lo(c.z - 85 - .75 * np.minimum(c.ax, 14), bust(c), hi(c.trunk, 98 - c.z) + 1), .040, lambda c: ramp([(0, P0), (.45, P1), (1, P2)], (c.z - 90) / 38 + .14 * cos(c.x * .35)), None, mat='cloth', relax=10)
plas = lambda c: 4.4 + .20 * np.maximum(c.z - 103, 0) - np.abs(c.x)
m.shell(lambda c: lo(plas(c), bust(c) - 2.0, c.z - 101.5, -c.y + 1), .070, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], (c.z - 101) / 20), GOLD, mat='cloth', trim_r=.010, relax=14)
for k in range(5):
    z = 105.0 + 4.3 * k
    for s_ in (1, -1):
        a_ = m.spot(s_ * (3.2 + .20 * (z - 103)), z)
        m.stick(lathe([(0, 0), (.040 * U, 0), (.044 * U, .014 * U), (.030 * U, .030 * U), (0, .034 * U)], 14, 1, 180).move(0, 0, .078 * U).paint(GOLD).use('metal'), a_)
o, nn, w = m.spot(0, 121.5)
m.stick(frost(.175 * U, .017 * U, col=GOLD, mat='metal').move(0, 0, .105 * U), (o, nn, w))
stone((o + nn * .118 * U, nn, w), .056)
o, nn, w = m.spot(0, 122.5, True)                                        # the back: a great crystal of sugar
m.stick(frost(.36 * U, .026 * U, col=CREAM).move(0, 0, .058 * U), (o, nn, w))
stone((o + nn * .075 * U, nn, w), .075)
# ---- sleeves and gauntlets
m.shell(lambda c: lo((c.up - .02) * 29, (1.02 - c.up) * 29, c.arm + 3), .040, lambda c: ramp([(0, P2), (.6, P1), (1, P0)], c.up), None, mat='cloth', relax=6)
m.shell(lambda c: lo((c.fo + .02) * 24, (1.0 - c.fo) * 24, c.arm), .032, lambda c: ramp([(0, P0), (1, P1)], c.fo), None, mat='cloth', relax=5)
m.shell(lambda c: lo((c.fo - .34) * 24, (1.04 - c.fo) * 24, c.arm), .050, lambda c: ramp([(0, C2), (.5, C1), (1, C0)], (c.fo - .34) / .7), GOLD, mat='bone', trim_r=.014, double=True, lift=lambda c: .085 * smoothstep(c.fo, .72, .32))
# ---- breeches, boots
m.shell(lambda c: lo(96 - c.z, (.98 - c.th) * 40, -c.arm - 1), .022, lambda c: ramp([(0, D2), (1, D1)], c.th), None, mat='cloth')
n0 = len(m.parts); m.shoes(P0, D0, shaft=.16, trim=GOLD); lighter(n0, .6)
m.shell(lambda c: lo((c.sh + .12) * 37 + 3.2 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.93 - c.sh) * 37, c.leg), .044, lambda c: ramp([(0, P1), (.5, P0), (1, '#a5305f')], c.sh), None, mat='gem', relax=6)
leg_a = lambda c: np.arctan2((c.x * c.q - 8.5) * 1.0, -c.y)
m.shell(lambda c: lo((c.th - .24) * 40 + 6 * cos(leg_a(c)) - 5, (.80 - c.th) * 40 + 3 * cos(leg_a(c)) - 2, c.leg + 3), .048, lambda c: ramp([(0, P2), (.5, P1), (1, P0)], (c.th - .1) / .75), None, mat='gem', relax=6)


def lip(name, t, a, off, r, closed=True, col=CREAM):
    """A rolled lip of cream round a leg: heights t for the angles a."""
    q = 1 if name[-1] == 'L' else -1
    x, y = [m.J[k] * [q, 1, 1] for k in m.LIMB[name[:-2]]]
    d = unit(y - x); f_ = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, f_) * q
    P, N, W_ = [], [], []
    for u, b in zip(t, a):                                               # from the bone outwards, so that the other leg is never met
        r_ = f_ * cos(b) + sd * sin(b)
        p_, n_, w_ = m._ray(x + (y - x) * u, r_, 'leg')
        P.append(p_ + (n_ if n_ @ r_ > 0 else -n_) * off * U); N.append(r_); W_.append(w_)
    P, N, W_ = np.array(P), np.array(N), np.array(W_)
    for _ in range(3 if closed else 1):
        Q = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        P = Q if closed else np.vstack([P[:1], Q[1:-1], P[-1:]])
    g = cord(P, N, r * U, 1, closed, W_, col, 8, 'bone')
    m._put(g, g.cordw)


b_ = np.linspace(0, 2 * pi, 32, endpoint=False)
for n_ in ('.L', '.R'):
    lip('thigh' + n_, .24 + (5 - 6 * cos(b_)) / 40, b_, .045, .030)
    lip('thigh' + n_, .80 + (3 * cos(b_) - 2) / 40, b_, .045, .024)
    lip('shin' + n_, -.12 - 3.2 * cos(b_) / 37, b_, .040, .036)
    t = np.linspace(0, 1, 44)                                            # cream piped round the boots in one slow spiral
    lip('shin' + n_, .12 + .70 * t, 2.2 + 2 * pi * 1.5 * t, .038, .019 * np.minimum(1, .25 + 6 * np.minimum(t, 1 - t)), False)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.03]), np.array([0.]), np.array([.065 * U]))[0]
    stone((o, unit(FRONT + UP * .1), None), .055, bone='shin' + n_)

# ---------------------------------------------------------------- the coat: one roll of soft ice, wound down round her to a point
NB, LEN, FL, GAP, OFF = 12, 3.75, 1.08, 1.45, .055
for i in range(NB):
    b = 2 * pi * i / NB
    p = m.torso(b, 104, OFF * U); r_ = A(sin(b), -cos(b), 0)
    e = lambda q: p + (r_ * FL * (1 - (1 - q) ** 1.6) - UP * LEN * q) * U
    m.bone(f'sk{i}', e(0), e(.5), 'hips'); m.bone(f'sk{i}b', e(.5), e(1), f'sk{i}')
    m.soft.append(dict(bones=[f'sk{i}', f'sk{i}b'], w=.60, gain=.28, amp=1.2, phase=-b, axis=(cos(b), sin(b), 0), most=24))
m._sk.append(('sk', [2 * pi * i / NB for i in range(NB)], math.degrees(math.atan(FL / LEN)) * .5))


def coat_w(a, k):
    f_ = (a / (2 * pi) * NB) % NB
    j, r_ = f_.astype(int) % NB, f_ % 1
    u, u2 = smoothstep(k, .02, .36), smoothstep(k, .40, .72)
    w = {'hips': 1 - u}
    for i in range(NB):
        h = (j == i) * (1 - r_) + ((j + 1) % NB == i) * r_
        w[f'sk{i}'] = u * (1 - u2) * h; w[f'sk{i}b'] = u * u2 * h
    return w


TURNS, STARTS, NA = 1.9, 5, 112                                            # five flutes that wind round her, as the nozzle leaves them
aa = np.linspace(GAP / 2, 2 * pi - GAP / 2, NA)
ff = (aa - aa[0]) / (aa[-1] - aa[0])                                     # 0 at her left edge of the opening, 1 at her right one
top_ = m.torso(aa, 104, OFF * U)
RD = np.stack([sin(aa), -cos(aa), 0 * aa], 1)
# short at her left, long behind her, every flute with its own round end
hemk = .66 + .34 * smoothstep(ff, .10, .80) - .20 * smoothstep(ff, .84, 1) + .05 * np.abs(sin(pi * (STARTS * ff + TURNS * .8)))


body_ = np.array([np.einsum('ij,ij->i', m.torso(aa, np.full(NA, z), .10 * U) - top_, RD) for z in np.linspace(104, 80, 9)]) / U       # how far the hips push it out
zt = (m.M(A(0, 0, 1.04))[2] - np.array([m.M(A(0, 0, z / 100))[2] for z in np.linspace(104, 80, 9)])) / (LEN * U)


def coat(s_, inner=False):
    """Row s_ (0 waist .. 1 hem): points, height of the roll, depth k."""
    k = s_ * hemk
    ph = s_ * TURNS * .8 + STARTS * ff
    w = roll(ph, .58)
    amp = (.012 + .25 * smoothstep(k, 0, .8)) * w
    if inner:
        amp = 0 * w - .05 - .02 * smoothstep(k, 0, .5)
    e = smoothstep(s_, 1.0, .965)                                        # the last roll closes in a round lip
    o = FL * (.55 * (1 - (1 - np.minimum(k, 1)) ** 1.8) + .45 * k ** 2.2)
    o = np.maximum(o, np.array([np.interp(x, zt, body_[:, i] * 1.0) for i, x in enumerate(k)]) * smoothstep(k, 0, .06)) + (.02 if inner else 0) + (amp * (e if not inner else 1))
    return top_ + RD * (o * U)[:, None] - np.outer(k * LEN * U, UP), w, k


so = np.linspace(0, 1, 28)
si = np.linspace(1, 0, 10)
rows, H, K, O = [], [], [], []
for s_, inn in [(x, False) for x in so] + [(x, True) for x in si]:
    r_, w, k = coat(s_, inn); rows.append(r_); H.append(w); K.append(k); O.append(np.full(NA, not inn))
M_ = len(rows)
G = np.array(rows)
idx = np.arange(M_ * NA).reshape(M_, NA)
f = [(idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]) for i in range(M_ - 1) for j in range(NA - 1)]
g = Geo(G.reshape(-1, 3), f, mat='cloth', sharp=180)
if np.einsum('ij,ij->i', g.normals()[NA * 5:NA * 6], RD).sum() < 0:
    g.f = [x[::-1] for x in g.f]
H, K, O, AA = np.concatenate(H), np.concatenate(K), np.concatenate(O), np.tile(aa, M_)
g.col[:, :3] = ramp([(0, P0), (.40, P1), (1, P2)], H)
g.tint(P3, .75 * smoothstep(K, .55, 1.0) * smoothstep(H, .2, .9))
g.tint(D1, (~O) * 1.0)
g.w = ('map', coat_w(AA, K), 0)
m.add(g.use('bone'))
R_out = {s_: coat(s_) for s_ in so}
for j in (0, NA - 1):                                                    # its two front edges: a thick rolled lip of cream
    P = np.array([coat(s_)[0][j] for s_ in np.linspace(0, 1, 28)]); k = np.array([coat(s_)[2][j] for s_ in np.linspace(0, 1, 28)])
    c = cord(P, np.tile(RD[j], (28, 1)), .040 * U, 1, False, None, CREAM, 8, 'bone')
    c.w = ('map', coat_w(np.full(len(c.v), aa[j]), np.concatenate([np.repeat(k, 8), [k[0], k[-1]]])), 0)
    m.add(c)
P, _, k = coat(1.0)
c = cord(P, RD, .040 * U, 1, False, None, CREAM, 8, 'bone')
c.w = ('map', coat_w(np.concatenate([np.repeat(aa, 8), aa[[0, -1]]]), np.concatenate([np.repeat(k, 8), k[[0, -1]]])), 0)
m.add(c)
m.belt(101.6, .13, .085, D1, trim=GOLD, tilt=0, thick=.034)
o = m.torso(np.zeros(1), 101.0, np.array([.135 * U]))[0]
m.jewel((o, FRONT, None), .085, '#7fdcff', GOLD, 0, bone='hips')

# ---- shoulders: two flat turns of soft ice
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    c = m.P['shoulder'] * [q_, 1, 1]
    n0 = len(m.parts)
    m.pauldron(q_, .45, (P0, P2), 1, GOLD); lighter(n0, .6)
    X = lambda x, y, z: c + A(q_ * x, y, z) * U
    q = spline(np.array([X(.06, .0, .04), X(.14, .01, .16), X(.26, .04, .25), X(.42, .10, .31), X(.60, .18, .37), X(.76, .27, .47)]), 6)
    t = np.linspace(0, 1, len(q))
    r = np.interp(t, [0, .10, .25, .45, .65, .85, 1], [.30, .33, .295, .225, .145, .068, .008])
    m.add(swirl(q, r * U, .95, .16, 35, up=FRONT, ends=(P1, P3, C2), starts=5, hand=q_), 'upper' + n_)
    b_ = np.linspace(0, 2 * pi, 40, endpoint=False)
    T_, S1, N1 = frame_along(q, FRONT)
    i_ = 5
    m.add(cord(q[i_] + (np.outer(cos(b_), S1[i_]) + np.outer(sin(b_), N1[i_])) * .335 * U, np.outer(cos(b_), S1[i_]) + np.outer(sin(b_), N1[i_]), .040 * U, 1, True, None, CREAM, 10, 'bone'), 'upper' + n_)
    for g in m.parts[n0:]:                                               # they give way to the arm, but only half
        g.w = ('map', {'chest': np.full(len(g.v), .84), 'upper' + n_: np.full(len(g.v), .16)}, 0)

# ---------------------------------------------------------------- the daggers: a waffle cone in the fist, a turn of cream, a long white blade
BL = 3.0                                                                 # length of the blade in heads


def dagger(q_):
    n_ = '.L' if q_ > 0 else '.R'
    g_, ax, pn = m.grip[q_]
    sd = np.cross(ax, pn)
    B = lambda x, y, z: g_ + sd * x * U + pn * y * U + ax * z * U
    b = m.bone('blade' + n_, B(0, 0, .2), B(0, 0, BL), 'hand' + n_)
    cone = lambda z: np.interp(z, [-.62, -.30, .20, .60, .62], [.012, .042, .075, .165, .165])
    z = np.array([-.62, -.58, -.45, -.25, 0, .2, .35, .5, .6, .62])
    rr = cone(z); rr[0] = .010; rr[1] = .026
    g = rings([np.array([B(rr[i] * cos(x), rr[i] * sin(x), z[i]) for x in np.linspace(0, 2 * pi, 20, endpoint=False)]) for i in range(len(z))], True)
    m.add(g.paint(W1).use('bone'), 'hand' + n_)
    for dr in (1, -1):
        for i in range(6):
            z = np.linspace(-.42, .60, 10)
            a = 2 * pi * i / 6 + dr * np.linspace(0, 2.6, 10)
            P = np.array([B(cone(v) * cos(x), cone(v) * sin(x), v) for v, x in zip(z, a)])
            N = np.array([sd * cos(x) + pn * sin(x) for x in a])
            m.add(cord(P, N, np.interp(z, [-.42, .6], [.008, .019]) * U, .8, False, None, W2, 5, 'bone'), 'hand' + n_)
    t = np.linspace(0, 2 * pi, 32, endpoint=False)
    m.add(cord(np.array([B(.168 * cos(x), .168 * sin(x), .60) for x in t]), np.array([sd * cos(x) + pn * sin(x) for x in t]), .026 * U, 1, True, None, GOLD, 8), 'hand' + n_)
    z = np.linspace(.58, 1.12, 22)                                       # the cream that sits in the cone and runs out into the blade
    r = np.interp(z, [.58, .68, .80, .95, 1.12], [.15, .205, .165, .105, .055])
    m.add(swirl(np.array([B(0, 0, v) for v in z]), r * U, 2.6, .24, 24, (C0, C1, C2), up=pn), b)
    v = 1 - (1 - np.linspace(0, 1, 22)) ** 1.5
    wd = .108 * (1 - .10 * v) * np.minimum(1, (1 - v) / .20) ** .62 + .003
    P = np.array([B(-q_ * .10 * sin(pi * x * .9) * 0 + .10 * x * x, 0, .90 + (BL - .90) * x) for x in v])
    g = sweep(P, pn, wd * U, np.maximum(.030 * (1 - v ** 3), .004) * U, 0, 18, .010 * U, True, .85)
    g.col[:, :3] = ramp([(0, C0), (.30, C1), (1, C2)], g.t)
    g.tint('#ffb9d2', .85 * smoothstep(np.abs(g.u), .30, .14) * smoothstep(g.t, .92, .6))       # a vein of strawberry along the middle
    g.tint(I2, .55 * smoothstep(np.abs(g.u), .72, .98))
    m.add(g.use('gem'), b)
    return B


BR_, BL_ = dagger(-1), dagger(1)


# ---------------------------------------------------------------- posture
k_ = m.H / 2.5
S_ = lambda *p: A(*p) * k_


def arms(p, r, rt, rp, l, lt, lp, rpole=(-.8, .5, -.7), lpole=(.8, .5, -.7)):
    """Right hand at r with its blade along rt, palm to rp; left hand the same."""
    m.hold(p, -1, S_(*r), rt, rp, rpole)
    m.hold(p, 1, S_(*l), lt, lp, lpole)
    return p


def garde(d=0.0, b=0.0):
    p = arms(m.fight(-1, .22 + b, .84, 38, 3), (-.36, -.86 + d, 1.50 + d), (.10, -1, .16), (.5, 0, -1), (.60, .30, 2.02 + d), (-.30, -.36, .88), (-.5, -.6, -.4), (-.9, .5, -.6), (1, .5, -.1))
    p['head'] = tuple(A(*p['head']) + A(-3, 0, 0))
    return p


READY, BREATH = garde(), garde(.02, .05)
m.stance(READY)


def turned(p, ang, x=0.0, y=0.0, z=0.0):
    """The whole pose turned about her own axis by ang degrees and carried to x, y, z (metres). Hands and feet go with it."""
    q = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    M_ = np.array(Matrix.Rotation(math.radians(ang), 3, 'Z'))
    q['root'] = dict(rot=(0, 0, ang), loc=(x, y, z))
    q['_ik'] = {k: (tuple(M_ @ A(*t) + A(x, y, z)), tuple(M_ @ A(*po))) for k, (t, po) in p['_ik'].items()}
    return q


# ---------------------------------------------------------------- effects: they stand in the world and do not turn with her
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


fxb('fx_mist', (0, 0, .02))                                              # cold mist: three long curls and three short ones, so a third of a turn closes the loop
for k in range(3):
    for R_, a0, a1, w, h, al in ((.86, -52, 42, .30, .035, .62), (.62, 10, 92, .24, .075, .55), (1.06, 34, 86, .16, .02, .45)):
        g = crescent(R_, a0, a1, w, ('#ffffff', '#d9f5ff', '#a5e2ff'), 30, al)
        r_ = np.hypot(g.v[:, 0], g.v[:, 1])
        g.v[:, 2] += h + .10 * (R_ - r_) / w * .5
        m.add(g.rot(0, 0, 120 * k), 'fx_mist')
    a_ = math.radians(120 * k + 20)
    m.add(frost(.055, .0085, two=False).rot(70, 20 * k, 40).move(.96 * cos(a_), .96 * sin(a_), .26 + .09 * k), 'fx_mist')

fxb('fx_trail', (0, 0, 1.12))                                            # what the two blades leave in the air while she spins
for k in range(2):
    m.add(crescent(1.06, -150, 5, .30, ('#ffffff', '#bfeeff', '#ff9fc8'), 44, .95).rot(9, 0, 180 * k).move(0, 0, 1.12 + .10 * k), 'fx_trail')
E_ = A(0, -2.30, 1.02)                                                   # where the two cuts cross
for k, sg in enumerate((1, -1)):
    fxb(f'fx_cut{k}', E_)
    g = crescent(.98, -82, 82, .34, ('#ffffff', '#c9f2ff', '#ff8fc0'), 44, 1.0).move(0, -.62, 0)
    m.add(g.rot(0, 0, 180).rot(8, 0, 0).rot(0, sg * 44, 0).move(*(E_ + A(0, .05 * k, 0))), f'fx_cut{k}')
fxb('fx_star', E_)
m.add(star(1.05, 6, .10, '#ffffff', '#bdeeff').aim(E_, (0, .8, .6), UP).move(0, .12, .08), 'fx_star')
fxb('fx_ring', E_)
m.add(disc_ring(.80, .12, 60, '#ffffff', '#8fdcff', 1, 0).aim(E_, (0, 1, .5), UP), 'fx_ring')
FLY = []
for i in range(9):
    n = fxb(f'fx_flake{i}', E_)
    a_ = 2 * pi * i / 9 + .3
    FLY.append(unit(A(cos(a_), .15 - .35 * (i % 3), sin(a_) * .85 + .30)) * (.85 + .28 * (i % 3)))
    m.add(frost(.125 if i % 2 else .16, .015, two=i % 3 == 0, col='#eafaff' if i % 2 else '#ffd9e8', mat='gem').aim(E_, unit(A(.3 * cos(i), 1, .5)), UP), n)
ICE = []                                                                 # frozen sugar that grows where the blow lands
for i, (x, y, h, r, lx, ly) in enumerate(((0, -2.42, 1.05, .125, .02, .06), (-.30, -2.30, .78, .105, -.24, .02), (.31, -2.34, .82, .105, .26, .04), (-.14, -2.12, .50, .085, -.14, .26), (.17, -2.10, .46, .080, .18, .28),
                                          (-.48, -2.52, .48, .080, -.36, -.12), (.50, -2.56, .52, .080, .36, -.14))):
    n = fxb(f'fx_ice{i}', (x, y, -.02), A(lx, ly, 1), h)
    P_ = np.array([(x, y, -.02), (x + lx * h * .35, y + ly * h * .35, h * .35), (x + lx * h * .8, y + ly * h * .8, h * .78), (x + lx * h, y + ly * h, h)])
    g = tube(P_, [r * .85, r, r * .66, r * .05], 10, 3, sharp=180, section=[((1 + .07 * cos(5 * a_)) * cos(a_), (1 + .07 * cos(5 * a_)) * sin(a_)) for a_ in np.linspace(0, 2 * pi, 15, endpoint=False)])
    m.add(g.grad('#5fbdf0', '#f6feff', 'z', 0, h * .9).use('gem'), n)
    ICE.append(n)
SH = []                                                                  # the shell of ice sugar: eight tall leaves that close over her
for i in range(8):
    b = 2 * pi * (i + .5) / 8
    r_ = A(sin(b), -cos(b), 0)
    o = r_ * .66 + A(0, .02, .0)
    n = fxb(f'fx_shell{i}', o, UP, .5)
    d = unit(r_ * .40 + UP)
    g = petal(o, d, r_, 2.32, .78, 66, bud(15, .75, .55, .42), .010, -.34, 16)
    e_ = np.maximum(np.abs(g.u), smoothstep(g.t, .86, 1))
    g.col[:, :3] = ramp([(0, '#7fd2ff'), (.55, '#c6f1ff'), (1, '#ffffff')], g.t)
    g.tint('#ffffff', smoothstep(e_, .80, .90)); g.tint('#ffc4dd', .7 * smoothstep(np.abs(g.u), .20, .08) * smoothstep(g.t, .95, .3))
    g.col[:, 3] = .20 + .72 * smoothstep(e_, .78, .92) + .22 * smoothstep(np.abs(g.u), .16, .06)
    keep = g.top.copy()
    g.f = [q for q in g.f if all(keep[list(q)])]                         # one skin only: clear, not cloudy
    m.add(g.use('fx'), n)
    SH.append((n, b))
SG = A(0, -.93, 1.36)
fxb('fx_sign', SG)
m.add(frost(.27, .021, col='#f4fdff', mat='gem').tint('#8fdcff', lambda v, n: smoothstep(np.hypot(v[:, 0], v[:, 1]), .26, .0)).aim(SG, FRONT, UP), 'fx_sign')
fxb('fx_floor', (0, 0, .05))
m.add(disc_ring(1.05, .16, 72, '#ffffff', '#9fe2ff', .95, 0).move(0, 0, .05), 'fx_floor')
fxb('fx_whirl', (0, 0, .05))                                             # two ribbons of snow that wind up round her (summon)
for k in range(2):
    q = np.linspace(0, 1, 64)
    an = 2 * pi * 1.7 * q + pi * k
    r_ = .95 - .42 * q
    P_ = np.stack([r_ * cos(an), r_ * sin(an), .05 + 2.0 * q], 1)
    up_ = np.array([0, 0, 1.0]) * (.17 * sin(pi * np.minimum(1, q * 1.02)) ** .7 + .004)[:, None]
    v = np.vstack([P_ + up_, P_, P_ - up_])
    c = np.vstack([np.column_stack([np.tile(rgb(x), (64, 1)), np.full(64, al)]) for x, al in (('#ffffff', 1.0), ('#c4efff', .55), ('#ff9fc8', .0))])
    m.add(Geo(v, [(j * 64 + i, j * 64 + i + 1, (j + 1) * 64 + i + 1, (j + 1) * 64 + i) for j in range(2) for i in range(63)], c, mat='fx', sharp=180), 'fx_whirl')


def mist(track=None, size=None):
    """The mist turns slowly and follows her over the ground."""
    def live(a, f):
        L = a.L
        at_ = lambda t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f))) if t else 0.0
        a._set('fx_mist', quat((0, 0, 120 * f / L)), Vector((0, at_(track), 0)), at_(size) if size else 1.0)
    return live


# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 30, 72), mist(), loop=True, step=3)

ATT, HIT = 66, 27
COIL = arms(m.fight(-1, .75, .75, -28, 14), (.16, -.42, 1.02), (.55, .35, -.10), (0, .3, -1), (.44, -.02, 1.22), (.35, .80, .25), (0, 0, -1), (-.8, -.2, -.5), (.9, .5, .1))
SPIN = arms(m.fight(-1, .25, .35, 0, 4), (-.86, -.26, 1.52), (-.94, -.10, .10), (0, 0, -1), (.86, .20, 1.50), (.94, .15, .06), (0, 0, -1), (-.5, .4, -.8), (.5, .5, -.8))
CROSS = arms(m.fight(-1, 1.0, 1.25, 34, 17), (.12, -1.00, 1.22), (.42, -.90, -.10), (-.3, 0, -1), (-.02, -.98, 1.46), (-.42, -.90, .10), (.3, 0, -1), (-.9, .2, -.5), (.9, .2, -.4))
OPEN = arms(m.fight(-1, 1.05, 1.30, 40, 15), (-.98, -.62, 1.06), (-.62, -.74, -.22), (.3, 0, -1), (.96, -.55, 1.36), (.60, -.74, .22), (-.3, 0, -1), (-.8, .5, -.5), (.8, .5, -.5))
HOLD = arms(m.fight(-1, 1.0, 1.30, 42, 14), (-1.00, -.58, 1.04), (-.66, -.70, -.24), (.3, 0, -1), (.98, -.50, 1.40), (.64, -.70, .26), (-.3, 0, -1), (-.8, .5, -.5), (.8, .5, -.5))
for q in (CROSS, OPEN, HOLD):
    q['head'] = tuple(A(*q['head']) + A(4, 0, 0))
W = {0: READY, 7: turned(COIL, -34, 0, .06), 10: turned(COIL, -38, 0, .05)}
for f, an, y, z in ((14, 40, -.25, .04), (16, 105, -.48, .10), (18, 170, -.72, .13), (20, 235, -.95, .12), (22, 298, -1.14, .06)):
    W[f] = turned(SPIN, an, 0, y, z)
W[24] = turned(CROSS, 352, 0, -1.26)
W[HIT] = turned(OPEN, 360, 0, -1.36)
W[HIT + 11] = turned(HOLD, 360, 0, -1.38)
W[51] = turned(garde(.0, .10), 360, 0, -.55, .0)
W[ATT] = turned(READY, 360)
K = m.blink({}, 55)
show(K, 'fx_trail', (11, (.3, .3, .3), (0, -.05, 0), (0, 0, 0)), (14, (.9, .9, .9), (0, -.25, 0), (0, 0, 40)), (18, (1.1, 1.1, 1.1), (0, -.72, .05), (0, 0, 170)), (22, (1.1, 1.1, 1.1), (0, -1.14, 0), (0, 0, 298)), (25, (.8, .8, .1), (0, -1.3, 0), (0, 0, 360)))
for k in range(2):
    show(K, f'fx_cut{k}', (HIT - 3 + k, .35, (0, .5, 0)), (HIT + k, 1.15, (0, 0, 0)), (HIT + 6 + k, 1.25, (0, -.12, 0)), (HIT + 9 + k, 0, (0, -.18, 0)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.15), (HIT + 6, .7), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.35), (HIT + 9, 1.6), (HIT + 11, 0))
for i, d in enumerate(FLY):
    show(K, f'fx_flake{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.25, tuple(d * .8), (0, 60, 40)), (HIT + 15, 1.1, tuple(d * 1.15 - A(0, 0, .10)), (0, 130, 110)), (HIT + 25, 0, tuple(d * 1.3 - A(0, 0, .55)), (0, 200, 190)))
for i, n in enumerate(ICE):
    f = HIT + 1 + (0, 1, 1, 2, 2, 3, 3)[i]
    show(K, n, (f, (.5, .1, .5)), (f + 4, (1.05, 1.12, 1.05)), (f + 7, 1.0), (HIT + 24 + i % 3, 1.0), (HIT + 30 + i % 3, (.7, .02, .7)))
m.play('attack', ATT, W, K, mist({0: 0, 10: 0, 24: -1.2, 40: -1.35, 58: -.15, ATT: 0}), hit=HIT)

DEF, GA, GB = 66, 16, 47
WARD = arms(m.fight(-1, .85, .85, 24, 8, (0, .10)), (.13, -.60, 1.34), (.62, -.06, .78), (.1, .9, .1), (-.13, -.66, 1.30), (-.62, -.06, .78), (-.1, .9, .1), (-.9, .2, -.6), (.9, .2, -.6))
PUSH = arms(m.fight(-1, 1.0, .90, 26, 11, (0, .28)), (.13, -.54, 1.27), (.62, -.02, .78), (.1, .9, .1), (-.13, -.60, 1.23), (-.62, -.02, .78), (-.1, .9, .1), (-.9, .2, -.6), (.9, .2, -.6))
K = m.blink({}, 27, 57, shut=.35)
for i, (n, b) in enumerate(SH):
    f = 5 + (i * 3) % 8 * .55
    tilt = lambda v: tuple(v * x for x in (-cos(b), -sin(b), 0))          # negative leans out
    f = int(f)
    show(K, n, (f, (.5, .04, .5), (0, 0, 0), tilt(-24)), (GA - 2 + i % 2, (1.0, 1.06, 1.0), (0, 0, 0), tilt(3)), (GA + 2, 1.0, (0, 0, 0), tilt(0)), (26, 1.0, (0, 0, 0), tilt(0)), (29, (1.0, .97, 1.0), (0, 0, 0), tilt(5)), (34, 1.0, (0, 0, 0), tilt(0)),
         (GB + i % 2, 1.0, (0, 0, 0), tilt(0)), (GB + 5 + i % 2, (1.0, .72, 1.0), (0, 0, 0), tilt(-20)), (GB + 9 + i % 2, (.7, .03, .7), (0, 0, 0), tilt(-34)))
show(K, 'fx_sign', (GA - 2, .1, (0, 0, 0), (0, 0, 0)), (GA + 4, 1.05, (0, 0, 0), (0, 60, 0)), (27, .95, (0, 0, 0), (0, 85, 0)), (30, 1.25, (0, 0, 0), (0, 95, 0)), (35, 1.0, (0, 0, 0), (0, 110, 0)), (GB, .95, (0, 0, 0), (0, 145, 0)), (GB + 6, 0, (0, 0, 0), (0, 180, 0)))
show(K, 'fx_floor', (6, .3), (GA, 1.05), (27, .98), (31, 1.25), (38, 1.0), (GB, 1.0), (GB + 7, 0))
m.play('defend', DEF, {12: WARD, 25: WARD, 29: PUSH, 36: WARD, GB: WARD}, K, mist(), guard=(GA, GB))

# summon: she kneels in a whirl of snow with both blades crossed to the ground, turns once out of it, salutes and falls on guard
SUM = 62
KNEEL = arms(m.fight(-1, 1.75, .72, 6, 22, (0, .05)), (.05, -.56, .98), (.30, -.30, -.90), (.8, .3, 0), (-.05, -.62, 1.02), (-.30, -.30, -.90), (-.8, .3, 0), (-1, .1, .1), (1, .1, .1))
KNEEL['head'] = (24, 0, 0); KNEEL['neck'] = (14, 0, 0)
RISE = arms(m.fight(-1, .55, .60, -20, 6), (.10, -.52, 1.30), (.70, -.10, -.55), (.2, .3, -.9), (-.08, -.58, 1.36), (-.70, -.10, -.55), (-.2, .3, -.9), (-.9, .1, -.4), (.9, .1, -.4))
SAL = arms(m.stand(1, -6, .95, 0), (.02, -.58, 1.62), (.05, -.10, 1), (.6, .8, 0), (.66, .02, 1.14), (.72, .10, -.68), (-.3, .2, -.6), (-1, .1, -.7), (.8, .5, -.2))
SAL['chest'] = (-7, 3, 2); SAL['head'] = (-4, 0, 0)
W = {0: KNEEL, 10: KNEEL, 18: turned(RISE, -20)}
for f, an, z in ((22, 40, .02), (24, 105, .06), (26, 170, .08), (28, 235, .06), (30, 298, .02)):
    W[f] = turned(SPIN, an, 0, 0, z)
W[36] = turned(SAL, 360); W[46] = turned(SAL, 360); W[SUM] = turned(READY, 360)
MID = garde(); arms(MID, (-.52, -.60, 1.36), (-.30, -.80, .52), (.5, 0, -1), (.80, .10, 1.62), (.50, -.30, .81), (-.5, -.6, -.3))
W[54] = turned(MID, 360)
K = {}
for f_, v in ((0, .06), (12, .06), (19, 1.3), (32, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_whirl', (1, (1.25, .30, 1.25), (0, 0, 0), (0, 0, 0)), (10, (1.1, .75, 1.1), (0, 0, 0), (0, 0, 120)), (20, (1.0, 1.05, 1.0), (0, 0, 0), (0, 0, 250)), (28, (1.15, 1.1, 1.15), (0, 0, 0), (0, 0, 380)), (33, (1.7, .5, 1.7), (0, 0, 0), (0, 0, 450)), (36, (2.0, .05, 2.0), (0, 0, 0), (0, 0, 480)))
show(K, 'fx_trail', (19, (.4, .4, .4), (0, 0, 0), (0, 0, -20)), (22, (.9, .9, .9), (0, 0, 0), (0, 0, 40)), (26, (1.05, 1.05, 1.05), (0, 0, 0), (0, 0, 170)), (30, (1.05, 1.05, 1.05), (0, 0, 0), (0, 0, 298)), (33, (.8, .1, .8), (0, 0, 0), (0, 0, 350)))
show(K, 'fx_floor', (26, .3), (34, 1.35), (39, 1.6), (41, 0))
o_ = A(0, -.62, 1.78) - E_
show(K, 'fx_star', (36, .15, tuple(o_)), (40, .85, tuple(o_)), (46, .3, tuple(o_)), (48, 0, tuple(o_)))
for i, d in enumerate(FLY):
    o_ = A(0, .1, 1.15) - E_
    show(K, f'fx_flake{i}', (27, .3, tuple(o_), (0, 0, 0)), (34, 1.0, tuple(o_ + d * .85), (0, 60, 40)), (46, .9, tuple(o_ + d * 1.05 - A(0, 0, .30)), (0, 130, 110)), (57, 0, tuple(o_ + d * 1.15 - A(0, 0, .85)), (0, 200, 190)))
m.play('summon', SUM, W, K, mist(None, {0: .5, 20: 1.15, SUM: 1}))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 6), ('body', 155, 8), ('head', 25, 3), ('chest', 20, 4))
        if os.environ.get('VIEWS'):                                      # close looks: x,y,z,width,yaw,pitch;...
            v = [((q[:3], q[3]), q[4], q[5]) for q in (tuple(map(float, x.split(','))) for x in os.environ['VIEWS'].split(';'))]
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-2, zoom=1.32, shift=(-.01, -.02)), ao_tint='#7a2a4a', ao=0 if '--draft' in sys.argv else .5, soft=1)

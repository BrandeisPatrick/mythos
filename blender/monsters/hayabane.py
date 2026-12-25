"""Hayabane, Falcon Courier: a lean runner in smooth indigo cloth and a few round plates. The helmet is a peregrine's head, dark hood, pale cheeks and
a hooked beak over two amber lights; the scarf round the neck splits at the nape into two wings of cloth feathers; a short talon blade in each hand.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

_kit_ring = ring

m = Human('hayabane', 'Hayabane, Falcon Courier', H=1.80, build='m', attribute='WIND', type='Warrior', level=4, atk=1900, defense=900,
          range='melee', reach=3.3, deck='Shadow', role='small', accent='#a8f0e6',
          lore='No gate was ever opened to him, and no letter he carried ever came too late. '
               'Those who hear the wings have already received the message.')
m.budget = 120000
U = m.U
N0, N1, N2, N3 = '#24215a', '#3d398a', '#625dbd', '#a7a5ec'             # midnight indigo, dark to light
SIL, SIL2, PALE = '#e4e8f8', '#b9bfe0', '#f7f8ff'                       # pale trim, its shade, breast white
INK, RED, RED2 = '#2a2858', '#d8392f', '#84161c'                        # undersuit, vermilion cord
GOLD_, HORN = '#f0b04a', '#2b2a4c'
M0, M1, M2, M3 = '#ffffff', '#d2fff6', '#7fe0dc', '#3a62b8'             # wind

m.hands(left=232, right=232)
for q in (1, -1):                                                        # the hilt lies where the closed fingers really meet
    g_, ax, pn = m.grip[q]
    m.grip[q] = (g_ - q * np.cross(ax, pn) * .150 * U - pn * .19 * U, ax, pn)
m.suit(INK, lines=False)
_sl = Human._smooth_line
Human._smooth_line = lambda s, P, N, W, closed, n=10, step=None: _sl(s, P, N, W, closed, n, step or (.046 if isinstance(s, _hk.Form) else .072) * U)      # finer trim: no corners


def line(S, pts, off=.03, r=.009, col=SIL, back=False, mirror=False, ends=.25, n=None, mat='metal', flat=.8):
    """Fine raised line work on the body or the helmet, thin at both ends. pts in cm as seen from the front."""
    Q = spline(np.array([(x, 0, z) for x, z in pts], float), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = n or int(np.clip(d[-1] * 1.6, 12, 60))
    Q = np.stack([np.interp(np.linspace(0, d[-1], n), d, Q[:, i]) for i in range(3)], 1)
    for sx in ((1, -1) if mirror else (1,)):
        h = [S.spot(sx * x + .017, z + .011, back) for x, _, z in Q]
        h = [x for x in h if x is not None]
        if len(h) < 6:
            print('  a line misses the surface', pts[0]); continue
        P, N, Wt = (np.array([x[i] for x in h]) for i in range(3))
        for _ in range(3):
            P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .7
        k = np.linspace(0, 1, len(P))
        g = cord(P + N * off * U, N, r * U * np.minimum(1, ends + 5 * np.minimum(k, 1 - k)), flat, False, Wt, col, 6 if r < .02 else 8, mat)
        m._put(g, g.cordw)


def stone(at, r, col, bone, set_=SIL):
    p, n, _ = at
    R = r * U
    m.add(_kit_ring(R * 1.10, R * .26, 20, 8).aim(p + n * R * .06, n).paint(set_).use('metal'), bone)
    g = ball((R, R, R * .62), 16, 8).grad(tuple(np.array(rgb(col)) * .30), tuple(mix(col, '#ffffff', .10)), 'y')
    m.add(g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT).use('gem'), bone)


def feather(o, d, nr, L, W, bend=0, cols=(N1, N2, N3), tip=PALE, bars=0, curl=0, cup=-.16, thick=.022, n=18, sides=12, rim=SIL, shape=None, rib=True, pointed=.28):
    """A broad cloth feather: smooth vane, pale border, a fine midrib, soft dark bars. L and W in heads."""
    s_ = shape or bud(n, pointed, .50, .58)
    if bars:                                                             # rows of points on both sides of every bar: clean borders
        e = np.array([.30 + .62 * (i + q) / bars for i in range(bars) for q in (.26, .74)])
        t = np.sort(np.concatenate([np.linspace(0, .96, n), e - .006, e + .006, [.978, .992, 1]]))
        s_ = (t, np.interp(t, *bud(60, pointed, .50 - .25 * (pointed > .5), .58)))
    g = petal(o, d, nr, L * U, W * U, bend, s_, thick * U, cup, sides, curl, 0)
    for side_, k in ((g.top, 0), (~g.top, 1)):
        c = ramp([(0, cols[0]), (.45, cols[1]), (.86, cols[2]), (1, tip)], np.clip(g.t + .10 * k, 0, 1))
        g.col[side_, :3] = c[side_]
    if bars:
        t = (g.t - .30) / .62 * bars
        b = smoothstep(np.abs(t % 1 - .5), .235, .245)
        g.tint(N0, (1 - b) * (t > 0) * (t < bars) * .62 * (np.abs(g.u) < .82))
    if rim:
        g.tint(rim, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .93, 1.0)), .82, .93))
    if rib:
        g.tint(cols[2], smoothstep(np.abs(g.u), .10, .04) * smoothstep(g.t, .95, .7) * .8)
    return g.use('cloth')


# ---------------------------------------------------------------- the helmet: a peregrine's head
def skull_(az, el):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    low, fr = smoothstep(-z, .05, 1.0), smoothstep(-y, .0, .8)
    r = np.stack([x * .405 * (1 - .40 * low ** 1.25), y * np.where(y < 0, .450 * (1 - .10 * low), .560 * (1 - .34 * low)), z * np.where(z > 0, .515, .50)], -1) * U
    r[..., 1] -= U * fr * (.060 * np.exp(-(az / .26) ** 2) + .085 * np.exp(-((el + .30) / .30) ** 2) * np.exp(-(az / .34) ** 2) + .050 * np.exp(-((el - .16) / .13) ** 2))
    r[..., 1] -= U * -.030 * np.exp(-((np.abs(az) - .50) / .24) ** 2 - ((el + .05) / .15) ** 2) * fr
    return m.HC + r


F = Form(m, skull_, 90, 50)
SL = .46
ez = lambda c: 151.5 + SL * (c.ax - 4.5)
hole = lambda c: 9 * (c.y > 0) + (np.sqrt(((c.ax - 4.6) / 3.1) ** 2 + ((c.z - ez(c)) / np.where(c.z > ez(c), 1.15, 1.55)) ** 2) - 1) * 1.6
malar = lambda c: 2.0 - .10 * np.maximum(150 - c.z, 0) - np.abs(c.ax - 5.6 - .16 * (150 - c.z)) - .02 * np.maximum(c.y, 0)        # the dark streak under the eye
cap = lambda c: hi(c.z - (149.6 + .10 * c.ax + 1.2 * smoothstep(c.aa, .9, 1.5) - 9.5 * smoothstep(c.aa, 1.75, 2.35)), lo(malar(c), c.z - 141.6, (1.3 - c.aa) * 9))
rim_ = lambda c: c.z - 139.8 - .9 * cos(c.az * 2) - 1.8 * smoothstep(c.aa, 1.9, 2.8)
F.shell(lambda c: lo(hole(c), rim_(c)), .034, lambda c: ramp([(0, SIL), (.5, PALE), (1, '#ffffff')], (c.z - 139) / 11), SIL2, mat='bone', trim_r=.010, relax=2)
F.shell(lambda c: lo(hole(c) - .15, cap(c), rim_(c) - .2), .062, lambda c: ramp([(0, N0), (.45, N1), (1, N2)], (c.z - 141) / 23), SIL, mat='bone', trim_r=.011, relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(g.paint('#0b0a1c').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes('#ffb52e', z=-.066, x=.205, w=.108, h=.047, slant=SL, lift=.020)
HP = lambda x, y, z: m.HC + A(x, y, z) * U
# the beak: a gold cere that runs into a dark hook
P = spline([HP(0, -.45, .030), HP(0, -.565, -.005), HP(0, -.665, -.080), HP(0, -.712, -.175), HP(0, -.695, -.275), HP(0, -.668, -.325)], 6)
k = np.linspace(0, 1, len(P))
g = sweep(P, A(0, -.6, 1), U * (.125 * (1 - k ** 1.35) + .010), U * (.110 * (1 - k ** 1.5) + .010), .10 * (1 - k), 26, U * .030 * (1 - k))
g.col[:, :3] = ramp([(0, '#c9822c'), (.30, GOLD_), (.42, '#f7cf86'), (.50, '#4b4a78'), (1, HORN)], g.t)
g.tint('#8d8cc0', smoothstep(g.u, .3, -.6) * .0 + smoothstep(np.abs(g.u), .22, .05) * g.top * (g.t > .5) * .45)
m.add(g.use('bone'), 'head')
for q in (1, -1):                                                        # nostrils: two smooth inlays; the lower bill under the hook
    m.add(ball((.012 * U, .030 * U, .017 * U), 12, 8).move(*HP(q * .096, -.575, -.030)).paint('#5a3312').use('bone'), 'head')
P = spline([HP(0, -.46, -.165), HP(0, -.570, -.195), HP(0, -.635, -.245)], 6)
k = np.linspace(0, 1, len(P))
g = sweep(P, A(0, -.5, -1), U * (.084 * (1 - k ** 2) + .010), U * (.050 * (1 - k ** 2) + .008), .1, 20)
m.add(tone(g, [(0, GOLD_), (.4, '#5a5986'), (1, HORN)]).use('bone'), 'head')
# brows: two long smooth blades from the beak over the eyes to behind the temples
for q in (1, -1):
    az = np.linspace(.10, 1.75, 22); kk = np.linspace(0, 1, 22)
    P = np.array([skull_(q * a, e) for a, e in zip(az, -.085 + .46 * kk ** .80)])
    N = P - m.HC
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    P = P + N * U * (.072 + .034 * sin(pi * kk) ** .8)[:, None] + np.outer(kk ** 3, A(q * .06, .26, .15)) * U
    w = .012 + .070 * sin(pi * np.clip(kk * .93 + .07, 0, 1)) ** .9
    g = sweep(P, N + A(0, 0, .15), U * w, U * (.008 + .030 * sin(pi * kk)), -.25, 16, U * .012)
    g.col[:, :3] = ramp([(0, N1), (.5, N2), (1, N3)], g.t)
    g.tint(SIL, smoothstep(np.abs(g.u), .80, .92) * g.top)
    m.add(g.use('bone'), 'head')
# the crest: broad feathers in three steps along the crown, each grows out of the hood and lifts only at its tip
def crown(phi, side=0.0):
    """Point and normal over the middle of the hood: phi 0 = brow, 90 = top, 180 = nape."""
    d = unit(A(side, -cos(math.radians(phi)), sin(math.radians(phi))))
    r_ = [skull_(math.atan2(d[0], -d[1]), math.asin(d[2]))][0]
    return r_, d


for j, (ph, sd_, L, W, lift_) in enumerate(((128, .50, .92, .34, .10), (128, -.50, .92, .34, .10), (104, .26, 1.05, .36, .13), (104, -.26, 1.05, .36, .13), (72, 0, 1.30, .42, .17))):
    kk = np.linspace(0, 1, 18)
    P = np.array([crown(ph + 78 * k * L / 1.1, sd_ * (1 + .5 * k))[0] for k in kk])
    n_ = np.array([crown(ph + 78 * k * L / 1.1, sd_ * (1 + .5 * k))[1] for k in kk])
    P = P + n_ * U * (-.02 + (.075 + .014 * j) * smoothstep(kk, 0, .22) + lift_ * kk ** 2.2 * 2.6)[:, None]
    w = np.interp(kk, *bud(40, .35, .42, .55)) * W / 2
    g = sweep(P, n_, U * w, U * np.minimum(.026, w * .5), -.30, 14, .012 * U)
    g.col[:, :3] = ramp([(0, N1), (.55, N2), (1, N3)], g.t)
    g.tint(SIL, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .92, 1)), .82, .93) * g.top)
    m.add(g.use('bone'), 'head')
o = skull_(0., .74); n_ = unit(o - m.HC)                                  # a stone on the brow, tied by a vermilion cord
stone((o + n_ * .075 * U, n_, None), .058, RED, 'head')

# ---------------------------------------------------------------- body: barred breast, crossed tunic, wound cords
lap = lambda c: 8.6 - (136 - c.z) * .30 - c.ax                           # inside the V
m.shell(lambda c: lo(lap(c) + 1.5, 137.5 - c.z, c.z - 104, -c.y + 3), .024, lambda c: ramp([(0, SIL), (1, PALE)], (c.z - 108) / 22), None, mat='cloth', relax=5)
for k in range(6):                                                       # the bars of the breast
    z = 131.2 - 3.5 * k; x = 7.4 - (135 - z) * .30
    line(m, [(-x, z + .9), (-x * .5, z + .1), (0, z - .7), (x * .5, z + .1), (x, z + .9)], off=.044, r=.026, col=N2, ends=.3, mat='cloth', flat=.40, n=18)
m.shell(lambda c: lo(hi(-lap(c), c.y * 1.0 - 1), c.z - 94, 135.0 - c.z + .10 * c.ax, c.trunk + 3), .046, lambda c: ramp([(0, N0), (.55, N1), (1, N2)], (c.z - 95) / 38), SIL, mat='cloth', trim_r=.013, relax=8, double=True)
m.belt(99.6, .46, .062, N0, None, thick=.045, mat='cloth')
a = np.linspace(-pi, pi, 48, endpoint=False)
for z in (102.4, 99.8, 97.2):                                            # three turns of cord
    P = m.torso(a, z, .125 * U)
    m.fit(cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), .030 * U, 1, True, None, RED, 8, 'cloth'))
# the harness on the back: two cords cross under a round crest
for s_ in (1, -1):
    line(m, [(s_ * 10.5, 131.5), (s_ * 5.5, 124.5), (0, 118.0), (-s_ * 5.5, 111.5), (-s_ * 9.5, 105.5)], off=.072 + .012 * (s_ > 0), r=.021, col=RED, back=True, ends=1, mat='cloth', n=26)
    line(m, [(s_ * 9.6, 134.0), (s_ * 11.0, 128.5), (s_ * 12.3, 121.5), (s_ * 12.0, 113.5), (s_ * 11.6, 104.5)], off=.070, r=.021, col=RED, ends=1, mat='cloth', n=18)
p, n, w_ = m.spot(0, 118.0, True)
c_ = p + n * .115 * U
m.add(lathe([(0, -.05 * U), (.20 * U, -.05 * U), (.235 * U, -.01 * U), (.225 * U, .030 * U), (.185 * U, .035 * U), (.17 * U, .020 * U), (0, .030 * U)], 36, 2, 180).aim(c_, n, UP).paint(SIL).use('metal'), 'chest')
for a_ in (-52, 0, 52):                                                  # its sign: three feathers that rise from one point
    d = UP * cos(math.radians(a_)) + A(1, 0, 0) * sin(math.radians(a_))
    m.add(feather(c_ - UP * .115 * U + n * .034 * U, d, n, .25 if a_ else .29, .105, 0, (N0, N1, N1), N2, 0, 0, .1, .020, 10, 10, None, rib=False).use('bone'), 'chest')
stone((c_ - UP * .125 * U + n * .045 * U, n, None), .034, RED, 'chest')
f_ = m.torso(np.array([.42]), 99.8, np.array([.155 * U]))[0]                 # the knot in front, two short ends with tassels
for q in (1, -1):
    t = np.linspace(-.42 * pi, 1.42 * pi, 18)
    P = f_ + np.stack([q * (.15 + .135 * sin(t)), -.030 - .020 * np.cos(t), .012 + .075 * cos(t)], 1) * U
    P[0] = P[-1] = f_ + A(0, -.03, 0) * U
    m.add(tube(P, .021 * U, 10, 2, sharp=180).paint(RED).use('cloth'), 'hips')
    e = f_ + A(q * .03, -.03, -.02) * U
    b = m.chain('knotL' if q > 0 else 'knotR', [e, e + A(q * .06, -.05, -.28) * U, e + A(q * .09, -.05, -.62) * U], 'hips')
    m.soft.append(dict(bones=b, w=.6, gain=.8, amp=4, phase=q, most=45))
    m.add(rod([e, e + A(q * .05, -.05, -.16) * U, e + A(q * .07, -.05, -.34) * U], .021 * U, 10, 4).paint(RED).use('cloth'), bones=b)
    m.add(ball(.038 * U, 14, 9).move(*(e + A(q * .07, -.05, -.345) * U)).paint(SIL).use('metal'), b[1])
    m.add(lathe([(.012 * U, 0), (.045 * U, -.03 * U), (.060 * U, -.17 * U), (.052 * U, -.29 * U), (0, -.28 * U)], 16, 3, 180).move(*(e + A(q * .07, -.05, -.365) * U)).grad(RED2, RED, 'z').use('cloth'), b[1])
m.add(ball((.055 * U, .040 * U, .055 * U), 16, 10).move(*(f_ + A(0, -.035, 0) * U)).paint(RED).use('cloth'), 'hips')

# hips: two broad feather plates at each side, the barred tail of the falcon behind
m.skirt(97.5, 1.15, .34, gap=1.3, pleats=9, col=(N0, N1), inside=N2, trim=SIL, off=.09, deep=.045, nb=8, seg=50, line=False, hem=lambda a: .86 + .22 * float(smoothstep(abs(a), .8, 2.8)))
for a_, L, W in ((.98, 1.22, .66), (-.98, 1.22, .66), (1.78, 1.32, .70), (-1.78, 1.32, .70)):
    r_ = A(sin(a_), -cos(a_), 0)
    o = m.torso(np.array([a_]), 98.0, np.array([(.155 + .03 * (abs(a_) < 1)) * U]))[0]
    b = f'sk{int(round((a_ % (2 * pi)) / (2 * pi) * 8)) % 8}'
    m.add(feather(o, -UP + r_ * .30, r_, L, W, 4, (N0, N1, N2), N2, 0, 8, -.30, .036, 16, 16, rib=False).use('bone'), b)
m.panel(0, 98, 1.20, .92, (N0, N1), SIL, off=.085, flare=.10, tip=.30, inside=N0, mat='cloth', prefix='front')      # a broad apron closes the skirt in front
TAILF = []
for j, (a_, L) in enumerate(((-.42, 2.05), (.42, 2.05), (0, 2.45))):
    o = m.torso(np.array([pi]), 98.5, np.array([(.17 + .035 * (j == 2)) * U]))[0] + A(a_ * .22, 0, 0) * U
    d = unit(A(a_ * .42, .36, -1))
    nm = f'tail{j}'
    ch = m.chain(nm, [o, o + d * L * .5 * U, o + d * L * U], 'hips')
    m.soft.append(dict(bones=ch, w=.5, gain=.6, amp=2, phase=j, most=30))
    g = feather(o, d, A(0, 1, .35), L, .54, 6, (N1, N2, N3), PALE, 4, -8, -.14, .026, 9, 12)
    w1 = smoothstep(g.t, .3, .7); g.w = ('map', {ch[0]: 1 - w1, ch[1]: w1}, 0)
    m.add(g)

# ---------------------------------------------------------------- shoulders, arms, legs: one smooth plate each
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    S, E = m.P['shoulder'] * [q, 1, 1], m.P['elbow'] * [q, 1, 1]
    d = unit(E - S); ou = unit(A(q, 0, .60)); ou = unit(ou - d * (ou @ d)); fr = np.cross(ou, d) * q
    for k, (a_, L) in enumerate(((-.62, .72), (.62, .72), (0, .92))):
        nr = unit(ou * cos(a_) + fr * sin(a_))
        o = S + ou * .20 * U + nr * (.075 + .03 * (k == 2)) * U - d * .02 * U
        m.add(feather(o, unit(d + nr * .16), nr, L, .56, 8, (N0, N1, N2), N2, 0, 6, -.42, .034, 16, 14, rib=False).use('bone'), 'upper' + n_)
    m.pauldron(q, .42, (N2, N3), 1, SIL, None, 'bone', .78)
m.shell(lambda c: lo((c.up - .20) * 29, (1.03 - c.up) * 29, c.arm + 1), .030, lambda c: ramp([(0, N1), (1, N0)], .5 + .5 * sin(c.up * 20)), None, lift=lambda c: .045 * sin(np.clip((c.up - .2) / .83, 0, 1) * pi))
m.shell(lambda c: lo((c.fo - .16) * 24, (1.00 - c.fo) * 24, c.arm), .036, lambda c: ramp([(0, N3), (.45, N2), (1, N1)], (c.fo - .16) / .84), SIL, mat='bone', trim_r=.012, lift=lambda c: .030 * smoothstep(c.fo, .60, .16))
for f0 in (.46, .56, .66):
    m.seam(lambda c, f0=f0: (c.fo - f0) * 24, lambda c: c.arm + 1, .064, RED, .016, 'cloth')
fold = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y) * 6)
m.shell(lambda c: lo((c.th + .16) * 40, (1.10 - c.th) * 40, c.leg + 9, 92 - c.z, -c.arm - 2), .040, lambda c: ramp([(0, N0), (1, N1)], .5 + .5 * fold(c)), None,
        lift=lambda c: (.17 * (.42 + .58 * smoothstep(c.ax, 4, 10)) * sin(np.clip((c.th + .02) / 1.10, 0, 1) ** 1.35 * pi) ** .8 + .020 * fold(c) * smoothstep(c.th, 0, .3)))
m.shoes(N1, INK, trim=SIL)
m.shell(lambda c: lo((c.sh - .12) * 37 + 3.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.90 - c.sh) * 37, c.leg), .052, lambda c: ramp([(0, N3), (.45, N2), (1, N1)], c.sh), SIL, mat='bone', trim_r=.013, double=False)
for f0 in (.50, .58):
    m.seam(lambda c, f0=f0: (c.sh - f0) * 37, lambda c: c.leg, .068, RED, .015, 'cloth')
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.40]), np.array([0.]), np.array([.066 * U]))[0]
    m.add(feather(o, UP, FRONT, .80, .50, -10, (N1, N2, N2), N2, 0, 22, -.30, .034, 14, 14, rib=False).use('bone'), 'shin' + n_)
    an, to = m.P['ankle'] * [q, 1, 1], m.P['toe'] * [q, 1, 1]            # talons over the toes
    f = unit((to - an) * [1, 1, 0]); sd = np.cross(UP, f)
    for x in (-.075, 0, .075):
        o = to * [1, 1, 0] + f * (.13 - abs(x) * .5) * U + sd * x * U + UP * .115 * U
        m.add(tone(sweep(spline([o - f * .08 * U, o + f * .045 * U + UP * .012 * U, o + f * .125 * U - UP * .055 * U], 5), UP, U * np.linspace(.036, .010, 11), U * np.linspace(.032, .010, 11), 0, 12), [(0, SIL2), (1, PALE)]).use('bone'), 'foot' + n_)

# ---------------------------------------------------------------- the scarf: two rolls round the neck, then the wings
a = np.linspace(0, 2 * pi, 36, endpoint=False)
zz = lambda z: m.M(A(0, 0, z / 100))[2]
for i, (r0, z, r, dz, ph) in enumerate(((.335, 140.3, .110, 1.0, .3), (.44, 135.6, .130, 1.6, 2.2))):
    P = np.stack([r0 * 1.12 * sin(a) * U, m.P['neck'][1] + .02 * U - r0 * .95 * cos(a) * U, zz(z) + (dz * .010 * sin(a + ph) - .055 * np.maximum(cos(a), 0) ** 3) * U], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    O = np.stack([sin(a), -cos(a), 0 * a], 1); V_ = np.cross(T, O)
    sec = np.linspace(0, 2 * pi, 15)
    rad_ = lambda b: r * U * (1 + .10 * cos(b * 3 + 2.0 * sin(a + ph)))
    g = rings([P + (O * cos(b) + V_ * sin(b) * .92) * (rad_(b) * np.ones(36))[:, None] for b in sec])
    b_ = np.repeat(sec, 36)
    g.col[:, :3] = ramp([(0, N1), (1, N2)], .5 + .5 * cos(b_ * 3 + np.tile(2.0 * sin(a + ph), 15)))
    k_ = .35 if i == 0 else .85
    g.w = ('map', {'chest': np.full(len(g.v), k_), 'neck': np.full(len(g.v), 1 - k_)}, 0)
    m.add(g.use('cloth'))
NAPE = A(0, m.P['neck'][1] + .46 * U, zz(136.5))
m.add(ball((.20 * U, .13 * U, .15 * U), 22, 14).move(*NAPE).paint(N2).use('cloth'), 'chest')
m.add(_kit_ring(.155 * U, .026 * U, 28, 10).scale(1.15, 1, .9).aim(NAPE + A(0, .055, 0) * U, A(0, 1, .1), UP).paint(RED).use('cloth'), 'chest')
NB = 5
WING = {}
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    C = spline(np.array([(.06, .02, .02), (.62, .34, .52), (1.35, .72, .98), (2.20, 1.06, .98), (2.95, 1.42, .42), (3.40, 1.80, -.42)]) * [q, 1, 1], 10) * U + NAPE
    d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); d_ /= d_[-1]
    at_ = lambda s: np.array([np.interp(s, d_, C[:, i]) for i in range(3)])
    tan = lambda s: unit(at_(min(s + .03, 1)) - at_(max(s - .03, 0)))
    ch = m.chain('wing', [at_(i / NB) for i in range(NB + 1)], 'chest', n_)
    WING[q] = ch

    def wts(f, n):
        """Weights of n points for the place f (0..1) along the wing."""
        f = np.clip(np.broadcast_to(np.asarray(f, float), n) * NB, 0, NB - 1e-6)
        w = {}
        for i, b in enumerate(ch):
            up = smoothstep(f, i - .35, i + .35) if i else np.ones(n)
            dn = smoothstep(f, i + .65, i + 1.35) if i < NB - 1 else 0
            w[b] = up * (1 - dn)
        return ('map', w, 0)
    BACK = unit(A(q * .10, 1, .28))                                      # the side that faces the sky and the player
    n1 = 9
    for j in range(n1):                                                  # flight feathers: short at the body, long at the tip
        k = j / (n1 - 1)
        s_ = .20 + .775 * k ** .92
        T_ = tan(s_)
        dn = unit(A(q * .10, .20, -1))
        d = unit(dn * (1 - k ** 1.6 * .80) + T_ * (.10 + .95 * k ** 1.7))
        L = 1.05 + 1.35 * sin(pi / 2 * min(k / .86, 1)) ** 1.5 - .28 * (k > .95)
        nr = unit(np.cross(T_, d) * q * 1.0); nr = nr if nr @ BACK > 0 else -nr
        o = at_(s_) + nr * (.004 + .020 * (n1 - 1 - j) / 3 % .045) * U
        g = feather(o - d * .05 * U, d, nr, L, .60 - .10 * k, 7, (N1, N2, N3), PALE, 3, -6, -.12, .022, 9, 10)
        g.w = wts(s_, len(g.v))
        m.add(g)
    for sd_ in (1, -1):                                                  # coverts on both sides
        n2 = 7
        for j in range(n2):
            k = j / (n2 - 1)
            s_ = .13 + .74 * k
            T_ = tan(s_)
            d = unit(unit(A(q * .12, .20, -1)) * (1 - k * .62) + T_ * (.12 + .85 * k ** 1.4))
            nr = unit(np.cross(T_, d) * q); nr = (nr if nr @ BACK > 0 else -nr) * sd_
            o = at_(s_) + nr * (.045 + .012 * (j % 2)) * U
            g = feather(o + d * .05 * U, d, nr, .70 + .26 * sin(pi * k), .60, 9, (N1, N2, N3), N3, 0, 0, -.22, .026, 10, 10, rib=False)
            g.w = wts(s_, len(g.v))
            m.add(g)
    s_ = np.linspace(0, 1, 34)                                           # the scarf itself runs along the front edge and ends in a long point
    P = np.array([at_(x) for x in s_]) + UP * .03 * U
    nr = np.array([unit(BACK * .5 + UP * .75 + A(q * .3, 0, 0) * x) for x in s_])
    g = sweep(P, nr, U * (.10 + .085 * sin(pi * np.minimum(s_ * 1.25, 1)) + .02) * (1 - .80 * smoothstep(s_, .82, 1)), U * (.055 - .030 * s_), -.45, 18, .02 * U)
    g.col[:, :3] = ramp([(0, N2), (.6, N2), (1, N3)], g.t)
    g.w = wts(g.t, len(g.v))
    m.add(g.use('cloth'))
    T_, S_, N_ = frame_along(P, nr)
    for x in (.07, -.07):
        g = cord((P + N_ * (.050 + .225 * .16 * sin(pi * np.minimum(s_ * 1.25, 1)))[:, None] * U + S_ * (x * (1 - .5 * s_))[:, None] * U)[:-3], nr[:-3], .017 * U, .9, False, None, RED, 6, 'cloth')
        g.w = wts(np.concatenate([np.repeat(s_[:-3], 6), [0, s_[-4]]]), len(g.v))
        m.add(g)
    m.soft.append(dict(bones=ch[1:], w=.60, gain=.55, amp=2.6, phase=.6, lag=.7, most=20, axis=(0, 1, 0)))

# ---------------------------------------------------------------- two talon blades
BL = {}
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    g_, ax, pn = m.grip[q]
    side = np.cross(ax, pn) * -q                                         # towards the knuckles: the cutting side
    B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
    m.bone('blade' + n_, B(0, 0, .2), B(0, 0, 2.0), 'hand' + n_)
    h = 'hand' + n_
    m.add(rod(np.array([B(0, 0, z) for z in (-.42, -.2, 0, .22)]), [.044 * U, .040 * U, .044 * U, .048 * U], 16, 4).paint(N0).use('skin'), h)
    u = np.linspace(0, 1, 26)
    for sgn in (1, -1):
        b = sgn * u * 15
        m.add(cord(np.array([B(.046 * cos(x), .046 * sin(x), -.38 + .56 * k) for x, k in zip(b, u)]), np.outer(cos(b), side) + np.outer(sin(b), pn), .012 * U, .7, False, None, RED, 6, 'cloth'), h)
    z = np.linspace(0, 1, 34)
    L = 1.70
    cen = lambda v: .10 * v - .84 * v ** 2.0                              # hooks forward like a claw
    wb = np.maximum((.075 + .105 * sin(pi * np.clip(z * .90 + .10, 0, 1)) ** .8) * (1 - z ** 6), .008)
    P = np.array([B(-cen(v), 0, .26 + L * (v - .20 * v ** 3)) for v in z])
    g = sweep(P, pn, U * wb, U * np.maximum(.028 * (1 - z ** 5), .005), 0, 18, U * .012 * (1 - z), True, .75)
    g.col[:, :3] = ramp([(0, SIL2), (.3, SIL), (1, '#ffffff')], g.t)
    m.add(g.use('metal'), 'blade' + n_)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    sd = np.cross(T, pn); sd *= np.sign((sd * side).sum(1, keepdims=True))
    g = sweep((P + sd * (wb * U)[:, None] * .90)[2:-1], pn, U * np.maximum(.024 * (1 - z[2:-1] ** 6), .006), U * .012, 0, 10)
    m.add(g.paint(M1).use('glow:#a8f0e6'), 'blade' + n_)
    for s_ in (1, -1):                                                   # the guard: two small wings of horn
        m.add(feather(B(0, 0, .17), side * s_ + ax * .55, ax * -.4 + side * s_ * .2 + pn * .01, .30, .13, 0, (N1, N2, N2), N3, 0, 30, .2, .045, 12, 12, SIL, rib=False).use('bone'), h)
    m.add(ball((.062 * U, .062 * U, .050 * U), 18, 10).aim(B(0, 0, .19), ax).paint(SIL).use('metal'), h)
    m.add(_kit_ring(.070 * U, .022 * U, 24, 10).aim(B(0, 0, -.50), pn, ax).paint(SIL).use('metal'), h)


# ---------------------------------------------------------------- posture
def blades(p, right, rdir, left, ldir, rpalm=(0, 0, -1), lpalm=(0, 0, -1), rpole=(-.8, .5, -.7), lpole=(.8, .5, -.7)):
    m.hold(p, -1, right, rdir, rpalm, rpole)
    m.hold(p, 1, left, ldir, lpalm, lpole)
    return p


def wings(p, *rots):
    """Pose the wings: one (x, y, z) a bone for her left side, mirrored on the right."""
    for i, r in enumerate(rots):
        p.update({k: dict(v) for k, v in both(f'wing{i + 1}', *r).items()})
    return p


def ready(b=0.0, look=0.0):
    p = m.fight(1, .56 + .04 * b, 1.22, 34, 12)
    p['head'] = (p['head'][0] - 1, p['head'][1] + look * .3, p['head'][2] + look)
    return blades(p, A(-.36, -.40, 1.02 - .012 * b), (-.55, -.75, .35), A(.33, -.50, 1.12 - .015 * b), (-.78, -.55, .16), (.4, -.1, -.9), (.0, .5, -.9), (-.9, .4, -.5), (.9, .2, -.7))


READY = ready()
m.stance(READY)



# ---------------------------------------------------------------- effects: cloth feathers and two crescents of wind
def slim(g, keep):
    """Fewer triangles for a part whose shape is calm; weights come from the nearest old points."""
    w = g.w
    if w[0] == 'map':                                                    # left and right are kept apart: the thighs lie against each other at rest
        side = sum((np.asarray(x) * (1 if b.endswith('.L') else -1) for b, x in w[1].items() if b[-2:] in ('.L', '.R')), np.zeros(len(g.v)))
        g.p0 = g.v + np.outer(side, [1.0, 0, 0])
        old = g.p0.copy()
    g.decimate(int(sum(len(f) - 2 for f in g.f) * keep))
    if w[0] == 'map':
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        ix, iw = [], []
        for v in g.p0:
            n = kd.find_n(v, 4)
            ix.append([x[1] for x in n]); iw.append([1 / (x[2] ** 2 + 1e-8) for x in n])
        ix, iw = np.array(ix), np.array(iw); iw /= iw.sum(1, keepdims=True)
        g.w = ('map', {b: (np.asarray(x)[ix] * iw).sum(1) for b, x in w[1].items()}, 0)
        g.p0 = g.v.copy()


_dress = m._dress


def dress():
    if not m._wear:
        return _dress()
    _dress()
    for f in m._forms:
        f._dress()
    for g in m.parts:
        n = sum(len(f) - 2 for f in g.f)
        if n > 950 and not getattr(g, 'fx', False) and g.mat in ('skin', 'cloth', 'bone') and 'head' not in g.w[1]:
            slim(g, .46 if g.mat == 'skin' else .50)


m._dress = dress


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


END = A(0, -3.20, 1.00)                                                  # where the two blades cross
for i, sg in enumerate((1, -1)):
    n = fxb(f'fx_cut{i}', END)
    nr = unit(A(.55 * sg, -.62, .56))                                    # the plane of the cut falls from above, tilted to one side
    out = unit(np.cross(np.cross(nr, unit(A(-.62 * sg, -.50, -.60))), nr))
    for j, (R, wd, c, al) in enumerate(((1.55, .50, (M0, M2, M3), .95), (1.60, .12, (M0, M0, M1), 1.0), (1.22, .09, (M1, M2, M3), .75))):
        g = crescent(R, -80, 80, wd, c, 36, al)
        g.v = g.v + A(0, -1.10, 0)
        m.add(g.aim(END + nr * (.07 * i + .03 * j), nr, -out), n)
fxb('fx_star', END)
m.add(star(1.35, 4, .10, M0, M1).aim(END + A(0, .10, .10), unit(A(0, .75, .65)), UP), 'fx_star')
fxb('fx_ring', END * [1, 1, 0] + UP * .04)
m.add(disc_ring(1.0, .20, 64, M1, M2, .9, 0).move(*(END * [1, 1, 0] + UP * .04)), 'fx_ring')
for i in range(3):                                                       # streaks of the dive: long blades of wind from the sky to the blow
    n = fxb(f'fx_dive{i}', END)
    x = (-.38, 0, .38)[i]
    P = spline([END + A(x * 1.0, 2.5, 2.15 + .1 * (i == 1)), END + A(x * .8, 1.45, 1.35), END + A(x * .4, .60, .45), END + A(x * .1, 0, 0)], 7)
    k = np.linspace(0, 1, len(P))
    g = sweep(P, A(0, .6, .8), .070 * sin(pi * k ** .8) ** .7 + .003, .008, 0, 6)
    g.col = np.concatenate([ramp([(0, M3), (.6, M2), (1, M0)], g.t), (.85 * smoothstep(g.t, 0, .7))[:, None]], 1)
    m.add(g.use('fx'), n)
FLY = []
rnd = np.random.default_rng(4)
for i in range(14):                                                      # loose feathers
    n = fxb(f'fx_feather{i}', (0, 0, 1.0))
    a_ = 2 * pi * i / 14
    FLY.append((n, a_, rnd.uniform(-.55, .75), i % 3))
    g = feather(A(0, 0, .86), UP, FRONT, 1.15 + .25 * (i % 3), .42, 26, (N1, N2, N3), PALE, 2, 0, -.14, .022, 7, 8, pointed=.75)
    m.add(g, n)
for i, (R, w_, h0, h1, k0) in enumerate(((.92, .13, .30, 1.15, .6), (1.04, .09, .75, 1.60, 3.7))):      # a band of wind that climbs round him
    n = fxb(f'fx_gale{i}', (0, 0, .9))
    t = np.linspace(0, 1, 46)
    b = 2 * pi * 1.15 * t + k0
    P = np.stack([R * cos(b), R * sin(b), h0 + (h1 - h0) * t], 1)
    g = sweep(P, np.stack([cos(b), sin(b), 0 * b + .5], 1), w_ * sin(pi * t) ** 1.1 + .002, .006, .1, 6)
    g.col = np.concatenate([ramp([(0, M3), (.5, M2), (1, M0)], g.t), (.80 * sin(pi * np.clip(g.t, .03, .97)) ** .7)[:, None]], 1)
    m.add(g.use('fx'), n)
fxb('fx_ward', (0, 0, .03))
m.add(disc_ring(1.30, .16, 72, M1, M2, .9, 0).move(0, 0, .03), 'fx_ward')


# ---------------------------------------------------------------- moves
def strike(lead, deep, wide, turn, lean, at, right, rdir, left, ldir, size=1.0, **kw):
    """A fighting pose carried to `at` (metres); the hands are given from there."""
    o = A(at[0], at[1], 0)
    p = m.fight(lead, deep, wide, turn, lean, (at[0] / U, at[1] / U))
    blades(p, o + A(*right), rdir, o + A(*left), ldir, **kw)
    p['hips'] = dict(p['hips'], scale=size)
    return p


def air(at, z, pitch, right, rdir, left, ldir, tuck=.5, size=1.0, turn=0, **kw):
    """In the air: the body leans by `pitch`, the legs trail behind (tuck 0) or are drawn up (1). at, z: the hips."""
    p = m.stand(1, 0, 1, 0, .4)
    zh = m.P['hips'][2]
    p['hips'] = dict(rot=(pitch, 0, turn), loc=(at[0], at[1], z - zh), scale=size)
    p['spine'] = (pitch * .10, 0, 0); p['chest'] = (pitch * .05, 0, 0)
    p['neck'] = (-pitch * .30, 0, -turn * .4); p['head'] = (-pitch * .38, 0, -turn * .5)
    D = m._D(p, 'hips')
    R = D.to_3x3()
    for q, n_ in ((1, 'leg.L'), (-1, 'leg.R')):
        h = D @ Vector(m.bones['thigh' + ('.L' if q > 0 else '.R')][0])
        up = tuck if q > 0 else tuck * .45
        d = R @ Vector((q * .10, -.62 * up + .10, -1 + .52 * up))
        L = (np.linalg.norm(m.P['thigh'] - m.P['knee']) + np.linalg.norm(m.P['knee'] - m.P['ankle'])) * (.97 - .34 * up)
        m.place(p, n_, h + d.normalized() * L, R @ Vector((q * .3, -1, .1)), quat((pitch * .8 + 34, 0, -q * 6)))
    o = D @ Vector(m.P['hips'])
    M_ = lambda v: tuple(R @ Vector(v))
    blades(p, np.array(o) + np.array(M_(right)), M_(rdir), np.array(o) + np.array(M_(left)), M_(ldir), **kw)
    return p


# the wings: turn of each of the five parts. +y lowers, -z swings forward, +z back
W_REST = [(0, 0, 0)] * 5
W_UP = [(0, -26, 10), (0, -12, 4), (0, -8, 0), (0, 4, 0), (0, 6, 0)]
W_WIDE = [(0, -8, -16), (0, -14, -8), (0, -24, -6), (0, -30, -4), (0, -26, 0)]
W_DOWN = [(0, 34, -12), (0, 10, -10), (0, 4, -10), (0, -4, -8), (0, -8, -6)]
W_STOOP = [(0, 18, 42), (0, 8, 14), (0, -2, 6), (0, -10, 4), (0, -12, 0)]
W_WRAP = [(0, 22, -12), (0, 20, -36), (0, -6, -46), (0, -22, -44), (0, -14, -42)]
W_FLARE = [(0, -14, -26), (0, -12, -14), (0, -14, -10), (0, -16, -8), (0, -10, 0)]

G_UP = dict(rpalm=(0, -1, 0), lpalm=(0, -1, 0))
SNAP = wings(ready(.4, 16), *[(0, -2, 0)] * 5)
m.play('idle', 90, {0: READY, 38: ready(1.0), 52: ready(.8), 57: SNAP, 72: SNAP, 78: ready(.1)}, m.blink({}, 30, 64), loop=True, step=3)

ATT, HIT = 66, 31
CROUCH = lambda k: wings(strike(1, .98, .95, 30, 22, (0, .06), (-.42, .10, .74), (-.35, .85, .35), (.46, .02, .84), (.35, .85, .35), k), *W_UP)
LEAP = lambda k: wings(air((0, -.20), 1.70, 8, (-.42, -.10, .10), (-.5, .2, -.7), (.42, -.10, .10), (.5, .2, -.7), .5, k), *W_DOWN)
SKY = lambda k: wings(air((0, -1.20), 2.20, 30, (-.40, .10, .86), (-.35, .30, .90), (.40, .10, .86), (.35, .30, .90), .85, k, **G_UP), *W_WIDE)
STOOP = wings(air((0, -1.95), 1.75, 66, (-.36, -.18, .72), (-.35, .35, .85), (.36, -.18, .72), (.35, .35, .85), .15, 1.0, **G_UP), *W_STOOP)
LAND = lambda k, y=-2.35, d=1.0: wings(strike(-1, d, 1.18, 14, 26, (0, y), (.20, -.62, .66), (.66, -.62, -.12), (-.18, -.70, .80), (-.66, -.62, -.12), k, rpole=(-1, .2, -.1), lpole=(1, .2, -.1)), *W_WIDE)
HOME = lambda k: wings(strike(1, .75, 1.02, 34, 16, (0, .05), (-.40, -.30, .92), (-.55, -.65, .40), (.34, -.46, 1.08), (-.40, -.55, .55), k), *W_UP)
K = m.blink({}, 60)


def burst(K, f0, at, r0=.25, r1=1.15, n=14, life=13, down=.45, size=1.0, first=0):
    """Feathers fly from a point and sink."""
    for i in range(n):
        nm, a_, h, j = FLY[(first + i) % 14]
        a_ = 2 * pi * i / n + .4 * first
        o = A(at[0], at[1], at[2] - 1.0)
        q = lambda r, dz: tuple(o + A(cos(a_) * r, sin(a_) * r, h * r * .75 + dz))
        show(K, nm, (f0, .3 * size, q(r0, 0), (20 * j, 40 * i, 50 * i)), (f0 + 4 + j % 2, 1.0 * size, q(r1 * .75, .05), (80, 60 + 40 * i, 50 * i + 60)),
             (f0 + life - 3, .95 * size, q(r1, -down * .5), (150, 80 + 40 * i, 50 * i + 130)), (f0 + life, 0, q(r1 * 1.08, -down), (190, 90 + 40 * i, 50 * i + 170)))


burst(K, 11, (0, -.2, 1.45), .2, 1.05, 14, 11)
show(K, 'fx_ward', (7, .2), (11, .85), (15, 1.15), (17, 0))
show(K, 'fx_gale0', (9, (.5, .5, .5), (0, 0, 0), (0, 0, 0)), (12, .9, (0, 0, .3), (0, 0, 100)), (16, 0, (0, 0, 1.0), (0, 0, 230)))
for i in range(3):
    show(K, f'fx_dive{i}', (HIT - 6, (.7, .25, .7), (0, .9, .85)), (HIT - 1, 1.0, (0, 0, 0)), (HIT + 2, (.8, 1, .8), (0, 0, 0)), (HIT + 6, 0, (0, .1, .1)))
show(K, 'fx_cut0', (HIT - 3, .35, (0, .8, .5)), (HIT, 1.0, (0, 0, 0)), (HIT + 5, 1.12, (0, -.10, 0)), (HIT + 11, 0, (0, -.25, 0)))
show(K, 'fx_cut1', (HIT - 1, .35, (0, .8, .5)), (HIT + 2, 1.0, (0, 0, 0)), (HIT + 7, 1.14, (0, -.10, 0)), (HIT + 13, 0, (0, -.25, 0)))
show(K, 'fx_star', (HIT, .2), (HIT + 2, 1.15), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.35), (HIT + 10, 1.6), (HIT + 12, 0))
burst(K, HIT + 1, (0, -2.9, 1.0), .3, 1.5, 14, 12, .7, 1.1, 0)
burst(K, 45, (0, -.1, 1.0), .15, .95, 7, 12, .5, .9, 0)
m.play('attack', ATT, {6: CROUCH(1.0), 8: CROUCH(1.0), 12: LEAP(1.0), 14: LEAP(.02), 15: SKY(.02), 18: SKY(1.0), 22: SKY(1.0), 27: STOOP, HIT: LAND(1.0), 43: LAND(1.0, -2.60, .92), 45: LAND(.02, -2.60, .92),
                       46: HOME(.02), 49: HOME(1.0)}, K, hit=HIT)

DEF, GA, GB = 66, 13, 46
GUARD = lambda d=.80, l=16: wings(strike(1, d, .98, 24, l, (0, .10), (.10, -.30, 1.34 - .16 * d), (.62, -.16, .78), (-.08, -.37, 1.40 - .16 * d), (-.62, -.16, .78), rpalm=(0, -1, 0), lpalm=(0, -1, 0), rpole=(-1, .2, -.5), lpole=(1, .2, -.5)), *W_WRAP)
K = m.blink({}, 27, 58, shut=.35)
for i, (n, a_, h, j) in enumerate(FLY):                                  # the feathers circle him, then fall away
    q = lambda t, r_, z: ((r_ * cos(a_ + t), r_ * sin(a_ + t), z + .42 * h + .06))
    e = lambda t: (0, 0, math.degrees(a_ + t) + 90)
    show(K, n, (GA - 5, .3, q(0, .35, -.2), e(0)), (GA + 3, 1.0, q(1.2, 1.05, 0), e(1.2)), (26, 1.0, q(2.3, 1.12, .05), e(2.3)), (30, 1.12, q(2.8, 1.30, .05), e(2.8)),
         (38, 1.0, q(3.6, 1.12, .02), e(3.6)), (GB, 1.0, q(4.4, 1.10, 0), e(4.4)), (GB + 9, 0, q(5.0, 1.55, -.55), e(5.0)))
for i in range(2):
    s_ = 1 if i == 0 else -1
    show(K, f'fx_gale{i}', (GA - 4, (.4, .4, .6), (0, 0, 0), (0, 0, 0)), (GA + 2, 1.0, (0, 0, 0), (0, 0, 120 * s_)), (30, 1.10, (0, 0, .04), (0, 0, 300 * s_)), (GB, 1.0, (0, 0, 0), (0, 0, 460 * s_)), (GB + 6, 0, (0, 0, .1), (0, 0, 540 * s_)))
show(K, 'fx_ward', (GA - 3, .2), (GA + 4, 1.0), (26, .94), (30, 1.14), (GB, 1.0), (GB + 6, 0))
m.play('defend', DEF, {4: wings(strike(1, .60, 1.0, 30, 8, (0, .04), (-.38, -.36, 1.0), (-.4, -.7, .5), (.36, -.46, 1.14), (-.3, -.6, .6)), *W_FLARE), 13: GUARD(), 26: GUARD(), 30: GUARD(1.0, 22), 37: GUARD(), GB: GUARD(), 55: wings(ready(.6), *W_FLARE)}, K, guard=(GA, GB))

# Summon: he falls out of the sky wrapped in his wings, lands on one knee, and opens them.
SUM, TD = 58, 11


def knee(lift=0.0, bow=1.0, w=W_WRAP):
    p = m.stand(1, -8, 1, 0, .4)
    p['hips'] = dict(rot=(16 * bow + 4, 0, -10), loc=(0, .10, -(1.92 - lift) * U))
    p['spine'] = (12 * bow, 0, 3); p['chest'] = (10 * bow, 0, 4); p['neck'] = (6 * bow, 0, 0); p['head'] = (14 * bow, 0, 3)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.17, -.30, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.15, .46, an + .13), (-.15, -1, -.8), quat((58, 0, -6)))
    blades(p, A(-.34, -.10, .52 + lift * .2), (-.45, .75, -.10), A(.40, -.04, .58 + lift * .2), (.45, .75, .05))
    return wings(p, *w)


FALL_ = wings(air((0, .10), 2.15, 10, (-.30, -.16, .12), (-.4, .5, -.4), (.30, -.16, .12), (.4, .5, -.4), .75, 1.0), *W_UP)
OPEN = wings(strike(1, .50, 1.0, 26, 2, (0, 0), (-.62, .02, 1.02), (-.70, .10, .55), (.62, -.10, 1.06), (.70, .05, .55)), *W_WIDE)
K = {}
for f_, v in ((0, .06), (22, .06), (27, 1.3), (38, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_ward', (TD - 1, .2), (TD + 5, 1.15), (TD + 9, 1.35), (TD + 12, 0))
burst(K, 28, (0, 0, 1.05), .3, 1.45, 14, 20, .8, 1.05, 3)
show(K, 'fx_gale0', (26, .4, (0, 0, -.1), (0, 0, 0)), (31, 1.15, (0, 0, 0), (0, 0, 130)), (38, 0, (0, 0, .5), (0, 0, 280)))
show(K, 'fx_gale1', (27, .4, (0, 0, -.2), (0, 0, 0)), (32, 1.1, (0, 0, -.1), (0, 0, -130)), (39, 0, (0, 0, .4), (0, 0, -280)))
m.play('summon', SUM, {0: FALL_, 5: FALL_, TD: knee(-.06, 1.1), 15: knee(), 23: knee(), 30: OPEN, 40: OPEN, SUM: READY}, K)

if '--parts' in sys.argv:
    sys.argv.remove('--parts')
    m._dress(); [f._dress() for f in m._forms]
    T_ = {}
    for p_ in m.parts:
        k = (p_.mat, ' '.join(list(p_.w[1])[:2]), len(p_.f)); T_[k] = T_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(T_.items(), key=lambda x: -x[1])[:45]:
        print(v, k)
    sys.exit()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 24, 4), ('body', 165, 10), ('body', -135, 58), ('body', 45, 58), ('head', 24, 0), ('head', 80, 5), ('chest', 20, 4), ('hand.R', -20, 10))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='attack', frame=23, yaw=-28, pitch=-9, zoom=1.19, shift=(.145, .15)), ao_tint='#2a2850', ao=0 if '--draft' in sys.argv else .5, soft=1)

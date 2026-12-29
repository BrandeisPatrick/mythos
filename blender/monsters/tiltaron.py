"""Tiltaron, Silver-Ball Knight: a table that was played too hard and got up. Round cyan plate with white shells, lit bumpers as shoulders and knees,
a score window as visor under a crest of chrome ramp rails, two flippers as short blades, and a great chrome ball that never stops rolling round him.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape

m = Human('tiltaron', 'Tiltaron, Silver-Ball Knight', H=1.90, build='m', deck='Arcade', role='small', attribute='THUNDER', type='Warrior', level=4,
          atk=1800, defense=1100, accent='#35d0f2', range='melee', reach=2.7,
          lore='He was given three silver balls and has never needed the second. '
               'Those who faced him recall two flashes and a bell, and then a long row of numbers that would not stop.')
m.budget = 120000
_ring = ring
ring = lambda *a, **k: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(*a, **k))
U = m.U
C0, C1, C2, C3 = '#0c6f9c', '#1fb0dc', '#43d8f7', '#c4f7ff'              # cyan, dark to light
INK, NAVY, SLATE = '#14203f', '#22366a', '#4a69a8'
WHITE, SIL, CHR = '#f6fbff', '#d3e4ee', '#e9f1f6'
MAG, MAG0, YEL = '#ff2f7e', '#b01258', '#ffdf4a'
GC, GY, GM = 'glow:#7fe9ff', 'glow:' + YEL, 'glow:' + MAG
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U
seen = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)


def lamp(p, n, r, c, mt, bone, up=UP, tri=False, trim=True):
    """A lamp let into the armour, round or as an arrow: a white frame and a domed light."""
    n = unit(n); up = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n))
    if tri:
        o = np.array([(0, 1.15), (.92, -.62), (-.92, -.62)]) * r
        o = np.vstack([o[i] * (1 - k) + o[(i + 1) % 3] * k for i in range(3) for k in (.16, .84)])
        if trim:
            m.add(plate(o * 1.32, .030 * U, .008 * U, 2, 2, 180).aim(p, up, n).paint(WHITE).use('bone'), bone)
        return m.add(plate(o * .94, .036 * U, .018 * U, 3, 2, 180).aim(p + n * .016 * U, up, n).paint(c).use(mt), bone)
    if trim:
        m.add(ring(r * 1.12, r * .22, 20, 6).aim(p + n * .004 * U, n).paint(WHITE).use('bone'), bone)
    t = np.linspace(0, pi / 2, 5)
    return m.add(lathe([(0, -.1 * r)] + [(r * cos(x), r * .5 * sin(x)) for x in t[:-1]] + [(0, r * .5)], 18, 1, 180).aim(p, n, up).paint(c).use(mt), bone)


def strip_round(pf, seg):
    """A band turned about Z from a profile [(radius, height)] that runs inwards over the top: an open strip, faces outwards."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False); n = len(pf)
    v = np.vstack([np.stack([max(r, 1e-4) * cos(a), max(r, 1e-4) * sin(a), np.full(seg, z)], 1) for r, z in pf])
    return Geo(v, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)], mat='bone', sharp=180)


def bumper(o, e, R, bone, c=C2, mt=GC, seg=36, ring_=MAG, height=1.0, foot=True):
    """A pop bumper: a steel foot, a skirt of light, a broad smooth cap with painted rings and a lit button in its middle."""
    e = unit(e); up = UP if abs(e[2]) < .9 else FRONT
    H_ = height
    if foot:
        m.add(lathe([(0, -.05), (.84, -.05), (.90, .02), (.86, .09), (.74, .12), (0, .12)], seg, 2, 180).scale(R).aim(o, e, up).paint(CHR).use('metal'), bone)
    m.add(lathe([(.74, .10), (.78, .12 + .12 * H_), (.74, .12 + .26 * H_)], seg, 2, 180).scale(R).aim(o, e, up).paint(c).use(mt), bone)
    z0 = .12 + .24 * H_
    top_ = lambda r: np.interp(r, [0, .24, .46, .70, .86, .95, 1.03], [.34, .335, .325, .285, .235, .19, .08]) + z0
    under = [(.70, z0), (.96, z0 - .02), (1.03, z0 + .04)]
    for r0_, r1_, col, pre in ((.93, 1.03, WHITE, under), (.76, .93, ring_, []), (.58, .76, WHITE, []), (.0, .58, C2, [])):    # every colour is a piece of its own: hard borders
        pf = pre + [(r, top_(r)) for r in np.linspace(r1_, r0_, 4 if r0_ else 5)]
        m.add(strip_round(pf, seg).paint(col).scale(R).aim(o, e, up).use('bone'), bone)
    lamp(o + e * (z0 + .335) * R, e, .24 * R, YEL, GY, bone, up)


m.hands(left=205, right=205)
m.suit(SLATE, lines=False)

# ---------------------------------------------------------------- helmet: a round dome, a broad window like a score display, a jaw like a ram
SH = dict(keel=.030, muzzle=.050, wide=1.0, brow=.02, top=.54, jaw=.22)
shape = _helm_shape(m, **SH)
F = Form(m, shape, 128, 72)
lowg, upg = (lambda c: 147.6 + .05 * c.ax), (lambda c: 154.0 + .10 * c.ax)
win = lambda c: lo(c.z - lowg(c), upg(c) - c.z, (1.12 - c.aa) * 9)
F.shell(lambda c: lo(hi(c.z - upg(c), (c.aa - 1.12) * 9), c.z - 140.8 - 1.5 * cos(c.az * 2)), .042, lambda c: ramp([(0, C0), (.45, C1), (1, C2)], (c.z - 143) / 20), None, mat='bone')
F.shell(lambda c: lo(c.z - lowg(c) + .5, upg(c) + .5 - c.z, (1.17 - c.aa) * 9), .018, lambda c: ramp([(0, '#101a3a'), (1, '#0b1026')], (c.z - 147) / 7), None, mat='bone', relax=5)
F.shell(lambda c: lo(win(c) + 1.15, .25 - win(c)), .078, (SIL, WHITE), None, mat='bone', relax=2)                       # the frame of the window, one thick soft band
F.shell(lambda c: lo(lowg(c) - 1.5 - c.z, (1.16 - c.aa) * 9 - .28 * np.maximum(147 - c.z, 0), c.z - 139.6 + .24 * c.ax), .058, lambda c: ramp([(0, SIL), (1, WHITE)], (c.z - 139) / 8), None, mat='bone', relax=5)
F.shell(lambda c: lo(2.0 - c.ax, lowg(c) - 1.9 - c.z, c.z - 139.8), .092, (C0, C2), None, mat='bone', relax=3)           # a keel down the jaw
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(g.decimate(700).paint(INK).use('cloth').surface('smooth', 0, 0), 'head')


def on_form(xs, zs, off):
    """Points and normals on the helmet at x, z in cm."""
    S = [F.spot(x, z) for x, z in zip(xs, zs)]
    return np.array([s[0] + s[1] * off * U for s in S]), np.array([s[1] for s in S])


def seg_(xs, zs, w, c, mt, bone, off=.040):
    """One stroke of the display."""
    P, N = on_form(np.asarray(xs, float), np.asarray(zs, float), off)
    m.add(sweep(P, N, w * U, .009 * U, 0, 10, 0, True, .6).paint(c).use(mt), bone)


for q, n in SIDES:                                                       # eyes written like digits: a hard slanted stroke, a white-hot core in it
    c = m.on_face(q * .20, -.12)
    m.bone('eye' + n, c, c + UP * .12 * U, 'head')
    x = np.linspace(1.2, 6.9, 12); k = (x - 1.2) / 5.7
    seg_(q * x, 149.3 + 2.7 * k, .012 + .040 * np.minimum(1, k * 1.6 + .25) * np.minimum(1, (1 - k) * 6 + .35), YEL, GY, 'eye' + n)
    seg_(q * x[4:10], 149.5 + 2.7 * k[4:10], .015, '#fffbe0', 'glow:#ffffff', 'eye' + n, .050)
for n in ('mouth', 'shout'):
    m.bone(n, m.on_face(0, -.3), m.on_face(0, -.3) + UP * .08 * U, 'head')
for q, n in SIDES:
    bumper(m.HC + V(q * .40, .06, -.06), A(q, .02, .05), .225 * U, 'head', seg=32, ring_=C2)

# the crest: two chrome rails that leave the brow, climb over the dome and swing out behind like a plume, held by hoops; a small ball rests in them
phi = np.linspace(.62, 1.62, 9)
d = np.stack([0 * phi, -cos(phi), sin(phi)], 1)
on = shape(np.arctan2(d[:, 0], -d[:, 1]), np.arcsin(np.clip(d[:, 2], -1, 1)))
lift = .09 + .07 * smoothstep(phi, .62, 1.3)
Q = np.vstack([on + (on - m.HC) / np.linalg.norm(on - m.HC, axis=1, keepdims=True) * (lift * U)[:, None],
               m.HC + np.array([(0, .46, .68), (0, .80, .52), (0, 1.02, .20), (0, 1.12, -.22), (0, 1.30, -.60), (0, 1.62, -.84), (0, 1.98, -.90)]) * U])
RAIL = spline(Q, 5)
Tn = np.gradient(RAIL, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True); Nn = np.cross(Tn, A(1, 0, 0)); Nn *= np.sign((Nn[len(Nn) // 4] @ UP) or 1)
k = np.linspace(0, 1, len(RAIL))
half = U * (.10 + .085 * sin(pi * np.clip(k * 1.05, 0, 1)) ** .8)
for q in (1, -1):
    m.add(tube(RAIL + np.outer(half * q, A(1, 0, 0)) + Nn * .05 * U, .046 * U, 10, 1, sharp=180).paint(CHR).use('metal'), 'head')
m.add(tube(RAIL - Nn * .055 * U, .026 * U, 10, 1, sharp=180).paint(C2).use('bone'), 'head')
for i in np.linspace(6, len(RAIL) - 3, 7).astype(int):
    a = np.linspace(-pi * .10, pi * 1.10, 11) + pi
    P = RAIL[i] + np.outer(cos(a) * (half[i] + .012 * U), A(1, 0, 0)) + np.outer(sin(a) * .10 * U + .055 * U, Nn[i])
    m.add(tube(P, .028 * U, 6, 1, sharp=180).paint(CHR).use('metal'), 'head')
j = int(len(RAIL) * .40)
m.add(ball(.115 * U, 26, 16).move(*(RAIL[j] + Nn[j] * .075 * U)).grad(SIL, '#ffffff').use('metal'), 'head')
o = RAIL[0]; m.add(lathe([(0, -.03), (.13, -.03), (.15, .02), (.12, .08), (0, .09)], 28, 2, 180).scale(U).aim(o - Nn[0] * .02 * U, unit(o - m.HC), UP).paint(WHITE).use('bone'), 'head')
lamp(o + unit(o - m.HC) * .068 * U, unit(o - m.HC), .070 * U, MAG, GM, 'head', trim=False)

# ---------------------------------------------------------------- trunk: one great round shell, white side shells, a target on the heart, drop targets below
bust = lambda c: 132.0 - c.z - .14 * np.maximum(c.ax - 9, 0) ** 1.3
vee = lambda c: np.maximum(10 - c.ax, 0) * (c.y < 2)
m.shell(lambda c: lo(c.z - 95, 117 - c.z, c.trunk + 1), .030, lambda c: ramp([(0, C0), (1, C1)], (c.z - 96) / 20), None, mat='bone', relax=14,
        lift=lambda c: .030 * np.abs(sin((c.z - 96 + .16 * vee(c)) * pi / 7.0)) ** .7)
m.shell(lambda c: lo(c.z - 110.5 + .34 * vee(c), bust(c), c.trunk + 1.6), .085, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], (c.z - 107) / 25), WHITE, mat='bone', trim_r=.022, trim_mat='bone', relax=22)
m.shell(lambda c: lo(c.z - 114.0 + .10 * c.ax, 129.6 - c.z - .10 * np.maximum(c.ax - 9, 0) ** 1.3, c.ax - 9.4 + .16 * (c.z - 121), -c.y + 7, c.trunk + 1.6), .125, (SIL, WHITE), None, mat='bone', relax=10)    # white shells at the sides
m.gorget((C0, C2), 2, trim=WHITE, high=140.2, point=1.8)
at = lambda x, z, off, back=False: (lambda s: (s[0] + s[1] * off * U, s[1]))(m.spot(x, z, back))
p, n_ = at(0, 121.4, .10); n_ = unit(n_ * [0, 1, .5])
bumper(p - n_ * .02 * U, n_, .35 * U, 'chest', c=MAG, mt=GM, height=.35)
for q in (1, -1):                                                        # arrows that point to it
    for x, z, r_ in ((7.0, 127.0, .080), (9.4, 124.0, .064)):
        pp, nn = at(q * x, z, .118); lamp(pp, nn, r_ * U, C2, GC, 'chest', unit(p - pp), True)
for i in range(3):                                                       # three drop targets on the belly
    pp, nn = at((i - 1) * 4.6, 105.4 + .5 * abs(i - 1), .085)
    nn = unit(nn * [1, 1, .1])
    m.add(block((.185 * U, .10 * U, .34 * U), bevel=.035 * U, seg=3, sharp=180).aim(pp, UP, nn).grad(SIL, WHITE).use('bone'), 'spine')
    lamp(pp + nn * .052 * U + UP * .04 * U, nn, .055 * U, (YEL, MAG, YEL)[i], (GY, GM, GY)[i], 'spine', trim=False)
# the back is a small table of its own: a great bumper, a fan of arrows, a lane of lamps down the spine
p, n_ = at(0, 121.0, .10, True); n_ = unit(n_ * [0, 1, .3])
m.add(plate(np.array([(-.62, .50), (.62, .50), (.74, .15), (.46, -.62), (.16, -.86), (-.16, -.86), (-.46, -.62), (-.74, .15)]) * U, .08 * U, .05 * U, 4, 4, 180).aim(p, UP, n_).grad(SIL, WHITE).use('bone'), 'chest')
bumper(p + n_ * .075 * U + UP * .06 * U, n_, .40 * U, 'chest', height=.5)
for i in range(5):
    a = (i - 2) * .52
    lamp(p + n_ * .060 * U + UP * .06 * U - A(-sin(a), 0, cos(a)) * .575 * U, n_, .062 * U, (C2, YEL, MAG, YEL, C2)[i], (GC, GY, GM, GY, GC)[i], 'chest', A(-sin(a), 0, cos(a)), True)
# belt and hip plates
m.belt(99.6, .20, .100, NAVY, None, thick=.055)
f0 = m.torso(np.zeros(1), 99.6, np.array([.165 * U]))[0]
m.add(block((.66 * U, .12 * U, .30 * U), bevel=.055 * U, seg=3, sharp=180).move(*f0).grad(SIL, WHITE).use('bone'), 'hips')
m.add(block((.54 * U, .05 * U, .18 * U), bevel=.022 * U, seg=2, sharp=180).move(*(f0 + V(0, -.055, 0))).paint(INK).use('bone'), 'hips')
for i in range(5):                                                       # a counter in the buckle
    m.add(block((.062 * U, .03 * U, .105 * U), bevel=.013 * U, seg=2, sharp=180).move(*(f0 + V((i - 2) * .098, -.080, 0))).paint(YEL if i != 2 else MAG).use(GY if i != 2 else GM), 'hips')
for i, (aa, L, W) in enumerate(((.62, .82, .66), (-.62, .82, .66), (1.55, .92, .80), (-1.55, .92, .80), (pi, .86, .98), (2.45, .88, .70), (-2.45, .88, .70))):
    r_ = A(sin(aa), -cos(aa), 0)
    o = m.torso(np.array([aa]), 97.5, np.array([.15 * U]))[0]
    b = f'pl{i}0'; m.bone(b, o, o - UP * L * .5 * U + r_ * .1 * U, 'hips'); m.bone(b + 'b', o - UP * L * .5 * U + r_ * .1 * U, o - UP * L * U + r_ * .16 * U, b)
    m._sk.append((f'pl{i}', [aa % (2 * pi)], 12))
    g = petal(o, -UP + r_ * .30, r_, L * U, W * U, 6, (np.array([0, .08, .25, .45, .62, .76, .87, .95, 1.0]), np.array([.80, .90, .98, 1.0, .99, .93, .78, .55, .22])), .075 * U, -.26, 22, 6)
    m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], C0, WHITE, .10).use('bone'), b)
    lamp(o + (-UP + r_ * .22) * L * .60 * U + r_ * .055 * U, unit(r_ + UP * .25), .080 * U, (YEL, MAG)[i > 3], (GY, GM)[i > 3], b)

# ---------------------------------------------------------------- shoulders: a white and a cyan shell, a great bumper on top
for q, n in SIDES:
    S = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n, S, S + V(q * .5, 0, 0), 'chest')
    e = unit(A(q * .62, -.02, .78))
    for k_, (R_, off, lean, cols) in enumerate(((.50, -.12, 1.0, (C0, C2)), (.44, -.34, .55, (SIL, WHITE)))):
        e2 = unit(A(q * (.62 + .5 * k_), 0, .78 - .45 * k_))
        v = np.linspace(.15 if k_ == 0 else 0, 1.36, 11)
        pf = [(R_ * sin(x), R_ * .80 * cos(x)) for x in v] + [((R_ - .07) * sin(x), (R_ - .07) * .80 * cos(x)) for x in v[::-1]]
        g = lathe(pf + pf[:1] if k_ == 0 else pf, 40, 1, 180); g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], np.clip(g.v[:, 2] / (R_ * .8), 0, 1))
        o = S + V(q * (.13 + .13 * k_), 0, off * .9 + .02)
        m.add(g.scale(U).aim(o, e2, FRONT).use('bone'), pad if k_ == 0 else 'upper' + n)
        t = np.linspace(0, 2 * pi, 40, endpoint=False)
        P = np.stack([R_ * sin(1.36) * cos(t), R_ * sin(1.36) * sin(t), np.full(40, R_ * .8 * cos(1.36))], 1) * U
        m.add(cord(P, np.stack([cos(t), sin(t), 0 * t + .5], 1), .026 * U, 1, True, None, (WHITE, C1)[k_], 8, 'bone').aim(o, e2, FRONT), pad if k_ == 0 else 'upper' + n)
    bumper(S + V(q * .13, 0, -.09) + e * .36 * U, e, .47 * U, pad)

# ---------------------------------------------------------------- arms and legs: long round shells, white over cyan, lamps in a row
def tube_on(a, b, prof, cols, bone, sq=.88, n=36):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); f = unit(FRONT - d * (FRONT @ d)); s = np.cross(d, f); L = np.linalg.norm(b - a)
    t = np.linspace(0, 2 * pi, n, endpoint=False); ca, sa = np.sign(cos(t)) * np.abs(cos(t)) ** sq, np.sign(sin(t)) * np.abs(sin(t)) ** sq
    pr = spline(np.array(prof, float), 3)
    rows = [a + d * k * L + (np.outer(ca, s) + np.outer(sa, f)) * r * U for k, r in pr]
    g = rings([rows[0] + (a + d * pr[0, 0] * L - rows[0]) * .25] + rows + [rows[-1] + (a + d * pr[-1, 0] * L - rows[-1]) * .25])
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.repeat(np.concatenate([[0], np.linspace(0, 1, len(rows)), [1]]), n))
    m.add(g.use('bone'), bone)
    for i in (1, -2):
        m.add(cord(rows[i], rows[i] - rows[i].mean(0), .022 * U, 1, True, None, WHITE, 8, 'bone'), bone)
    return lambda k, an, o=0: (a + d * k * L + (s * sin(an) + f * cos(an)) * (np.interp(k, pr[:, 0], pr[:, 1]) + o) * U, s * sin(an) + f * cos(an))


m.shell(lambda c: lo((c.th - .12) * 40 + 4 * cos(seen(c)) - 4, (.84 - c.th) * 40, c.leg + 4), .070, lambda c: ramp([(0, C2), (.5, C1), (1, C0)], c.th), WHITE, mat='bone', trim_r=.022, trim_mat='bone', relax=16)
m.shell(lambda c: lo(99 - c.z, c.z - 74 - .10 * c.ax, c.trunk + 6), .052, lambda c: ramp([(0, C0), (1, C1)], (c.z - 76) / 22), None, mat='bone', relax=14)
m.shoes(SLATE, NAVY, shaft=None, trim=None)
for q, n in SIDES:
    E, Wr = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    m.add(ball((.225 * U,) * 3, 24, 14).move(*E).paint(SLATE).use('skin'), 'fore' + n)
    at_ = tube_on(E, Wr, [(.12, .20), (.17, .27), (.40, .315), (.72, .29), (.98, .235), (1.04, .19)], (C2, C1, C0), 'fore' + n)
    fd = unit(Wr - E); g_, ax, pn = m.grip[q]; kd = unit(-pn - fd * (-pn @ fd)); L = np.linalg.norm(Wr - E)
    P = np.array([E + fd * L * k + kd * np.interp(k, [.12, .40, .72, .98], [.235, .335, .310, .250]) * U for k in np.linspace(.20, .94, 12)])
    m.add(sweep(P, kd, U * np.interp(np.linspace(0, 1, 12), [0, .3, 1], [.10, .17, .12]), .038 * U, 0, 16, 0, True, .7).grad(SIL, WHITE).use('bone'), 'fore' + n)
    for i, k in enumerate((.36, .56, .76)):
        lamp(E + fd * L * k + kd * (np.interp(k, [.12, .40, .72, .98], [.235, .335, .310, .250]) + .036) * U, kd, .052 * U, (YEL, C2, YEL)[i], (GY, GC, GY)[i], 'fore' + n, fd, trim=False)
    c0 = Wr + fd * .33 * U
    m.add(block((.40 * U, .15 * U, .40 * U), bevel=.065 * U, seg=3, sharp=180).aim(c0 + kd * .15 * U - fd * .06 * U, fd, kd).grad(C0, C2, tuple(kd)).use('bone'), 'hand' + n)
    m.add(block((.42 * U, .20 * U, .16 * U), bevel=.065 * U, seg=3, sharp=180).aim(c0 + fd * .20 * U + kd * .09 * U, fd, kd).paint(WHITE).use('bone'), 'hand' + n)
    # thighs: a white inlay with arrows of light that run to the knee
    P = np.array([m.limb('thigh' + n, np.array([k]), np.array([.32]), np.array([.070 * U]))[0] for k in np.linspace(.22, .74, 11)])
    fr_ = unit(FRONT + A(q * .32, 0, 0))
    m.add(sweep(P, fr_, U * np.interp(np.linspace(0, 1, 11), [0, .3, 1], [.12, .19, .13]), .030 * U, 0, 16, 0, True, .7).grad(SIL, WHITE).use('bone'), 'thigh' + n)
    for i in range(3):
        j = 2 + 3 * i
        lamp(P[j] + fr_ * .036 * U, fr_, (.085 - .008 * i) * U, (C2, C2, YEL)[i], (GC, GC, GY)[i], 'thigh' + n, P[j + 1] - P[j], True, False)
    Kn, An = m.P['knee'] * [q, 1, 1], m.P['ankle'] * [q, 1, 1]
    at_ = tube_on(Kn, An, [(.16, .25), (.21, .32), (.42, .345), (.70, .285), (.93, .27), (1.00, .24)], (C2, C1, C0), 'shin' + n)
    P = np.array([at_(k, 0, .018)[0] for k in np.linspace(.26, .90, 12)])
    m.add(sweep(P, FRONT, U * np.interp(np.linspace(0, 1, 12), [0, .3, 1], [.12, .16, .11]), .034 * U, 0, 16, 0, True, .7).grad(SIL, WHITE).use('bone'), 'shin' + n)
    for i, k in enumerate((.42, .58, .74)):
        p, _ = at_(k, 0, .055); lamp(p, FRONT, .050 * U, (C2, YEL, C2)[i], (GC, GY, GC)[i], 'shin' + n, trim=False)
    for i, k in enumerate((.32, .47, .62)):                               # arrows of light climb the calves and the backs of the thighs
        p, r_ = at_(k, pi, .012); lamp(p, r_, (.080, .070, .060)[i] * U, (YEL, C3, C3)[i], (GY, GC, GC)[i], 'shin' + n, UP, True)
        p = m.limb('thigh' + n, np.array([(.40, .54, .68)[i]]), np.array([pi]), np.array([.062 * U]))[0]
        lamp(p, A(0, 1, .05), (.060, .070, .080)[i] * U, (C3, C3, YEL)[i], (GC, GC, GY)[i], 'thigh' + n, UP, True)
    p = m.limb('shin' + n, np.array([.02]), np.array([0.]), np.array([.030 * U]))[0]
    bumper(p, FRONT + UP * .12, .285 * U, 'shin' + n, seg=36)
    an, to = An, m.P['toe'] * [q, 1, 1]; f_ = unit((to - an) * [1, 1, 0]); Lf = np.linalg.norm((to - an)[:2]); yaw = math.degrees(math.atan2(f_[0], -f_[1]))
    prof = [(-.30, .10, .15), (-.24, .20, .22), (.02, .235, .27), (.30, .225, .235), (.62, .215, .175), (.95, .20, .135), (1.22, .15, .10), (1.36, .05, .06)]      # a round shoe of two shells
    pr = spline(np.array(prof), 3)
    rows = []
    t = np.linspace(0, pi, 15)
    sd_ = np.cross(UP, f_)
    for y, w, h in pr:
        c = an * [1, 1, 0] + f_ * y * Lf
        rows.append(np.vstack([c + np.outer(cos(t) * w * U, sd_) + np.outer(sin(t) ** .8 * h * U + .055 * U, UP), c + np.outer(-cos(t[1:-1]) * w * .9 * U, sd_) + UP * .035 * U]))
    g = rings(rows, True); yy = np.repeat(pr[:, 0], len(rows[0])); yy = np.concatenate([yy, [yy[0], yy[-1]]])
    g.col[:, :3] = ramp([(0, C1), (.70, C1), (.76, WHITE), (1, WHITE)], (yy + .3) / 1.66)
    m.add(g.use('bone'), 'foot' + n)

# ---------------------------------------------------------------- the flippers: two short blades, round at the hand, slim at the tip, a rubber band round each
BLADE = {}
np0 = len(m.parts)
for q, n in SIDES:
    g_, ax, pn = m.grip[q]
    nr = unit(np.cross(ax, pn)); b = m.bone('blade' + n, g_, g_ + ax * .4, 'hand' + n)
    m.add(rod(np.array([g_ - ax * .34 * U, g_ + ax * .30 * U]), .052 * U, 14, 1).paint(NAVY).use('skin'), b)
    m.add(ball((.085 * U, .085 * U, .070 * U), 18, 10).aim(g_ - ax * .36 * U, ax).paint(CHR).use('metal'), b)
    r0, r1, L = .31, .085, 2.75                                           # hub, tip, distance of their centres
    o = g_ + ax * .56 * U
    th = math.acos((r0 - r1) / L)

    def flip(k):
        """Outline of the flipper, grown by k: two arcs and the straight flanks between them."""
        a0 = np.linspace(th, 2 * pi - th, 22); a1 = np.linspace(-th, th, 12)
        A_ = np.stack([(r0 + k) * cos(a0), (r0 + k) * sin(a0)], 1); B_ = np.stack([L + (r1 + k) * cos(a1), (r1 + k) * sin(a1)], 1)
        side = lambda p, q_: [p + (q_ - p) * t for t in (.12, .3, .5, .7, .88)]
        return np.vstack([A_, side(A_[-1], B_[0]), B_, side(B_[-1], A_[0])])
    lay = lambda k, h: (lambda q_: o + np.outer(q_[:, 0], ax) * U + np.outer(q_[:, 1], pn) * U + nr * h * U)(flip(k))
    body = rings([lay(-.075, -.092), lay(-.050, -.100), lay(-.012, -.080), lay(0, -.040), lay(0, .040), lay(-.012, .080), lay(-.055, .100), lay(-.075, .092)], False)
    m.add(body.paint(WHITE).use('bone'), b)
    band = rings([lay(-.004, -.050), lay(.034, -.046), lay(.050, -.022), lay(.050, .022), lay(.034, .046), lay(-.004, .050)], False)
    m.add(band.paint(MAG).use('bone'), b)
    for s_ in (1, -1):                                                   # the faces: a cyan inlay in a white rim, three arrows and the lit hub
        # a closed smooth face: rows across from flank to flank
        fr = []
        for i, x0 in enumerate(np.concatenate([-(r0 - .10) * cos(np.linspace(0, pi / 2, 5)), np.linspace(.2, L - .1, 8), L + .04 * sin(np.linspace(0, pi / 2, 4)) * 1.0])):
            hw = math.sqrt(max((r0 - .10) ** 2 - x0 ** 2, 1e-6)) if x0 < 0 else (r0 - .10) + ((r1 - .035) - (r0 - .10)) * min(x0 / L, 1)
            if x0 > L:
                hw = (r1 - .035) * math.sqrt(max(1 - ((x0 - L) / .06) ** 2, .02))
            u = np.linspace(-1, 1, 7)
            fr.append(o + ax * x0 * U + np.outer(u * hw * U, pn) + nr * s_ * (.094 + .016 * (1 - u ** 2))[:, None] * U)
        G = np.array(fr); a_, b_ = G.shape[:2]
        f = [(i * b_ + j, i * b_ + j + 1, (i + 1) * b_ + j + 1, (i + 1) * b_ + j) for i in range(a_ - 1) for j in range(b_ - 1)]
        g = Geo(G.reshape(-1, 3), f, mat='bone', sharp=180)
        if (g.normals() @ (nr * s_)).sum() < 0:
            g.f = [z[::-1] for z in g.f]
        g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], np.repeat(np.linspace(0, 1, a_), b_))
        m.add(g, b)
        for i, x0 in enumerate((.62, 1.12, 1.58)):
            lamp(o + ax * x0 * U + nr * s_ * .104 * U, nr * s_, (.085 - .015 * i) * U, C3, GC, b, ax, True, False)
        lamp(o + nr * s_ * .116 * U, nr * s_, .125 * U, YEL, GY, b, ax)
    for g in m.parts[np0:]:                                              # the whole blade sweeps back a little, like a sabre
        if g.w[1] == [b]:
            x_ = np.maximum((g.v - o) @ ax / U, 0) / L
            g.v = g.v + np.outer(-.42 * U * x_ ** 1.8, pn)
    BLADE[q] = (b, o + ax * L * U - pn * .42 * U)

# ---------------------------------------------------------------- the ball: chrome, two inlaid rings that show how it rolls, a bolt on each pole
BR, OR, TH0 = .34, 1.02, -.80
orb = lambda th_, r=OR, z=BR: A(r * sin(th_), -r * cos(th_), z)
B0 = orb(TH0)
m.bone('ball', B0, B0 + UP * .3, 'root')
g = ball(BR, 48, 30); h_ = g.v[:, 2] / BR
g.col[:, :3] = ramp([(0, '#9fb4c4'), (.5, '#ffffff'), (1, '#b9cbd8')], np.abs(h_) * .5 + .25)
tilt = quat((0, 62, 25))
T_ = np.array(tilt.to_matrix())
g.v = g.v @ T_.T
m.add(g.move(*B0).use('metal'), 'ball')
for h0, w_, c_, k_ in ((.42, .050, C1, 1.006), (-.42, .050, C1, 1.006), (.42, .080, WHITE, 1.003), (-.42, .080, WHITE, 1.003)):
    pf = [(BR * k_ * math.sqrt(1 - z * z), BR * k_ * z) for z in np.linspace(h0 - w_, h0 + w_, 4)]
    b_ = strip_round(pf, 48); b_.v = b_.v @ T_.T
    m.add(b_.move(*B0).paint(c_).use('bone'), 'ball')
bolt = np.array([(.10, .30), (-.20, -.05), (-.02, -.03), (-.11, -.32), (.21, .06), (.03, .04)])
for s_ in (1, -1):
    e = T_ @ A(0, 0, s_)
    m.add(lathe([(.150, 0), (.150, .014), (.135, .020), (.0, .026)], 32, 1, 180).aim(B0 + e * (BR * .975 - .014), e).paint(NAVY).use('bone'), 'ball')
    m.add(extrude(bolt * .33, .014, .003, 1, 180).aim(B0 + e * (BR * .975 + .014), unit(np.cross(e, A(1, 0, .2))), e).paint(YEL).use(GY), 'ball')

def arms(p, L, La, Lp, R, Ra, Rp, lpole=None, rpole=None):
    """Both flippers by their grips: place (in heads), where the blade points, where the palm looks."""
    m.hold(p, 1, A(*L) * U, La, Lp, lpole); m.hold(p, -1, A(*R) * U, Ra, Rp, rpole)
    return p


READY = arms(m.fight(1, .24, .95, 24, 4), (1.12, -1.60, 4.80), (.55, -.50, .70), (-1, .1, .1), (-1.25, -.55, 4.05), (-.40, -.85, -.30), (1, -.2, .2), (.9, .4, -.7), (-.9, .6, -.5))
m.stance(READY)
m._dress()
for f_ in m._forms:
    f_._dress()


def lighten(g, k):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    if g.w[0] != 'map' or sum(len(q) - 2 for q in g.f) < 420:
        return
    v0, w0 = g.v.copy(), g.w[1]
    g.decimate(int(sum(len(q) - 2 for q in g.f) * k))
    kd = KDTree(len(v0))
    for i, p in enumerate(v0):
        kd.insert(p, i)
    kd.balance()
    near = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)


for g in m.parts:
    if g.mat == 'skin' and g.w[0] == 'skin':
        g.decimate(1600)
    if g.mat in ('skin', 'bone', 'metal') and g.w[0] == 'map' and sum(len(q) - 2 for q in g.f) > 600:
        lighten(g, dict(skin=.24, bone=.36 if 'head' in g.w[1] else .42, metal=.45)[g.mat])

# ---------------------------------------------------------------- effects: flat light of 'fx', solid props of enamel and chrome
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def halo_(R_, w, c0, c1, al=1.0, seg=56):
    """A flat ring of light with a crisp outer edge and a soft inner one."""
    return disc_ring(R_, w, seg, c0, c1, al, 0)


def strip(P, w, c, face=(0, -.6, .8), al=1.0):
    """A drawn bolt: one flat strip with thin ends, white in the middle."""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); S_ = np.cross(T, unit(face)); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-9
    k = np.linspace(0, 1, n); hw = w * np.maximum(1 - np.abs(2 * k - .8) ** 2, .06)
    v = np.vstack([P + S_ * hw[:, None], P, P - S_ * hw[:, None]])
    col = np.vstack([np.tile([*rgb(c), al], (n, 1)), np.tile([1, 1, 1, al], (n, 1)), np.tile([*rgb(c), al], (n, 1))])
    f = [(r_ * n + i, r_ * n + i + 1, (r_ + 1) * n + i + 1, (r_ + 1) * n + i) for r_ in (0, 1) for i in range(n - 1)]
    return Geo(v, f, col, 'fx', 180)


HIT, HIT2, ATT = 42, 58, 86
FLICK, STR = 15, 34                                                      # the ball goes up; both blades meet it
TG1, TG2 = A(.05, -2.85, 1.15), A(-.10, -2.80, .95)
SP = A(0, -1.55, 1.42)                                                   # where the blades strike
for i, (p, R_, c) in enumerate(((SP, .75, C2), (TG1, 1.35, YEL), (TG2, 1.05, MAG))):
    n = fxb(f'fx_star{i}', p, FRONT); m.add(star(R_, (4, 8, 6)[i], .14, '#ffffff', c).aim(p, unit(A(0, -.72, .69)), UP), n)
    for j in range(2):                                                   # a bumper's rings leap out of the blow
        n = fxb(f'fx_ping{i}{j}', p, FRONT); m.add(halo_((.62, .90)[j] * (.7, 1.1, .9)[i], (.17, .10)[j], '#ffffff', (c, C2)[j]).aim(p, unit(A(0, -.80, .60)), UP), n)
fxb('fx_dust', TG1 * [1, 1, 0] + A(0, 0, .04)); m.add(halo_(1.15, .22, '#ffffff', C2).move(TG1[0], TG1[1], .04), 'fx_dust')
ZIG = []
for i in range(6):
    a_ = 2 * pi * i / 6 + .35
    d = unit(A(cos(a_), -.40, sin(a_) * .9 + .2)); s_ = unit(np.cross(d, (0, -.6, .8)))
    P = [TG1 + d * (.22 + .19 * j) * (1 + .15 * (i % 2)) + s_ * (.10 if j % 2 else -.10) * (0 if j in (0, 6) else 1) for j in range(7)]
    n = fxb(f'fx_zig{i}', TG1, d); m.add(strip(P, .065, (YEL, C2)[i % 2]), n); ZIG.append(n)
PATH_ = []
for i in range(6):                                                       # arrows light up on the floor, one after the other, towards the rival
    p = A(0, -.85 - .36 * i, .025); r_ = .20 - .012 * i
    n = fxb(f'fx_way{i}', p); PATH_.append(n)
    for k_, c, al, h in ((1.0, '#ffffff', 1, 0), (.74, (C2, YEL)[i % 2], 1, .006)):
        v = np.array([p + A(0, -1.1 * r_ * k_, h), p + A(1.0 * r_ * k_, .65 * r_ * k_, h), p + A(-1.0 * r_ * k_, .65 * r_ * k_, h)])
        m.add(fxg(Geo(v, [(0, 1, 2)], sharp=180), c, al), n)
for q, n in SIDES:                                                       # the trails of the two blades
    b = fxb('fx_cut' + n, SP); g = crescent(.95, -78, 66, .34, ('#ffffff', C2, C1), 36, .95)
    m.add(g.rot(z=q * 14).aim(SP + A(0, .25, 0), unit(A(q * .30, -.35, .88)), A(0, 1, 0)).move(0, 0, q * .06), b)
SPK = []
for i in range(12):                                                      # small chrome balls fly from the blow
    d = unit(A(cos(2.4 * i), -.30 + .6 * sin(2.4 * i), .40 + .8 * ((i * 5) % 6) / 6))
    n = fxb(f'fx_spk{i}', TG1); m.add(ball((.075, .05, .062)[i % 3], 10, 6).move(*TG1).paint((CHR, '#ffd257', CHR)[i % 3]).use('metal'), n); SPK.append((n, d))
# the ring of bumpers (defend)
NB_, RB = 8, 1.60
BA = [TH0 + 2 * pi * (i + .5) / NB_ for i in range(NB_)]
BUM = []
for i, a_ in enumerate(BA):
    p = A(RB * sin(a_), -RB * cos(a_), .02)
    n = fxb(f'fx_bum{i}', p); BUM.append((n, p))
    bumper(p, UP, .26, n, seg=16, height=1.5, foot=False, ring_=(MAG, C1)[i % 2], c=(C2, YEL)[i % 2], mt=(GC, GY)[i % 2])
    n = fxb(f'fx_lit{i}', p + UP * .30); m.add(halo_(.46, .16, '#ffffff', (YEL, C2)[i % 2], 1, 32).move(*(p + UP * .30)), n)
n = fxb('fx_wall', A(0, 0, .05))                                         # a low band of light from bumper to bumper
t = np.linspace(0, 2 * pi, 96, endpoint=False); zs = (.05, .30, .75, 1.30)
v = np.vstack([np.stack([RB * sin(t), -RB * cos(t), np.full(96, z)], 1) for z in zs])
al = np.repeat([.55, .28, .11, 0], 96); cc = np.repeat(np.array([rgb('#ffffff'), rgb(C2), rgb(C2), rgb(C1)]), 96, 0)
m.add(Geo(v, [(r_ * 96 + i, r_ * 96 + (i + 1) % 96, (r_ + 1) * 96 + (i + 1) % 96, (r_ + 1) * 96 + i) for r_ in range(3) for i in range(96)], np.column_stack([cc, al]), 'fx', 180), n)
fxb('fx_edge', A(0, 0, .04)); m.add(halo_(RB + .10, .16, '#ffffff', C2, 1, 96).move(0, 0, .04), 'fx_edge')
for i in range(2):                                                       # his own shoulders flash with them
    n = fxb(f'fx_sho{i}', A(0, 0, 1.4)); m.add(halo_(.30, .13, '#ffffff', YEL, 1, 32).move(0, 0, 1.4), n)

# ---------------------------------------------------------------- the ball's roads
def spin(ax_, a_):
    return Quaternion(Vector(ax_), float(a_))


def roll(th):
    """On the floor round him: its place at angle th, turned as far as it has rolled."""
    u = orb(TH0, 1, 0)
    return Vector(orb(th)), Quaternion((0, 0, 1), th - TH0) @ spin(u, -(th - TH0) * OR / BR)


def road(keys, f):
    """{frame: (point, height of the arc to the next point)} -> where it is."""
    t = sorted(keys); j = max(0, min(len(t) - 2, int(np.searchsorted(t, f, 'right')) - 1))
    w = min(1.0, max(0.0, (f - t[j]) / (t[j + 1] - t[j])))
    (p, h), (q_, _) = keys[t[j]], keys[t[j + 1]]
    return Vector(np.asarray(p, float) * (1 - w) + np.asarray(q_, float) * w + A(0, 0, 4 * h * w * (1 - w)))


def live(fn):
    def run(a, f):
        for n in ('.L', '.R'):                                           # the shoulders turn a part of the way with the arms
            a.turn('pad' + n, a.d('chest').to_quaternion().slerp(a.d('upper' + n).to_quaternion(), .25))
        p, W = fn(f)
        a.put('ball', p, W)
        for i, (q, n) in enumerate(SIDES):                               # the flash sits on the shoulder bumper
            b = f'fx_sho{i}'
            e = unit(A(q * .62, -.02, .78)); at_ = a.at('pad' + n, m.P['shoulder'] * [q, 1, 1] + V(q * .13, 0, -.09) + e * .70 * U)
            if max(a.P.get(b, (0, 0, (0, 0, 0)))[2]) > 1e-4:
                a.put(b, at_, Vector(UP).rotation_difference(a.d('pad' + n).to_quaternion() @ Vector(e)))
    return run


# ---------------------------------------------------------------- moves
BREATH = arms(m.fight(1, .21, .95, 26, 3), (1.13, -1.62, 4.88), (.53, -.46, .74), (-1, .1, .1), (-1.27, -.55, 4.12), (-.42, -.84, -.27), (1, -.2, .2), (.9, .4, -.7), (-.9, .6, -.5))
m.play('idle', 120, {0: READY, 60: BREATH}, m.blink({}, 40, 96), live(lambda f: roll(TH0 + 2 * pi * f / 120)), loop=True, step=3)

SCOOP = arms(m.fight(1, .78, 1.05, 10, 26, (0, -.25)), (.62, -2.30, 2.75), (-.42, -.88, -.12), (-.6, .2, .75), (-.62, -2.15, 2.65), (.42, -.88, -.12), (.6, .2, .75), (1, .4, -.4), (-1, .4, -.4))
TOSS = arms(m.fight(1, .22, 1.05, 8, -10, (0, -.35)), (.85, -2.35, 6.30), (-.10, -.62, .80), (-.3, .8, .6), (-.85, -2.25, 6.20), (.10, -.62, .80), (.3, .8, .6), (1, .3, -.6), (-1, .3, -.6))
WIND = arms(m.fight(1, .40, 1.15, 34, -12, (0, .10)), (.55, .05, 7.10), (.30, .80, .55), (-.6, -.6, .5), (-.95, .45, 6.75), (-.20, .92, .35), (.4, -.5, .7), (1, .1, .2), (-1, .3, .2))
STRIKE = arms(m.fight(1, .70, 1.40, -4, 22, (0, -1.35)), (.62, -3.75, 5.35), (-.52, -.84, -.12), (-.2, .3, -.9), (-.62, -3.70, 5.15), (.52, -.84, -.12), (.2, .3, -.9), (1, .4, -.3), (-1, .4, -.3))
SWEPT = arms(m.fight(1, .76, 1.45, -8, 24, (0, -1.45)), (1.55, -2.75, 3.95), (.62, -.60, -.50), (-.4, .2, -.9), (-1.55, -2.70, 3.85), (-.62, -.60, -.50), (.4, .2, -.9), (1, .5, -.3), (-1, .5, -.3))
WATCH = arms(m.fight(1, .42, 1.10, 14, 6, (0, -1.0)), (1.30, -2.55, 4.55), (.45, -.80, .30), (-1, -.2, .1), (-1.35, -2.10, 4.35), (-.45, -.85, .05), (1, -.2, .1), (1, .4, -.6), (-1, .5, -.5))
RD = {0: (B0, 0), 9: ((0, -.98, BR), 0), FLICK: ((0, -1.02, BR), 0), STR: (SP, 1.05), HIT: (TG1, .10), 50: ((.30, -1.80, 2.55), .0), HIT2: (TG2, .35), 70: ((-.75, -1.45, BR), .55), 80: (B0, 0), ATT: (B0, 0)}
TURNS = lambda f: 2 * pi * float(np.interp(f, [0, 9, FLICK, STR, HIT, 50, HIT2, 70, 80, ATT], [0, .45, .55, 2.2, 4.2, 5.0, 6.2, 7.3, 8, 8]))
K = m.blink({}, 74)
for e in ('eye.L', 'eye.R'):
    for f, v in ((STR - 6, 1), (STR - 1, 1.3), (HIT + 6, 1.15), (HIT2 + 6, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
for i, n in enumerate(PATH_):
    show(K, n, (14 + 3 * i, .2), (17 + 3 * i, 1.15), (20 + 3 * i, 1.0), (HIT - 4 + i, 1.0), (HIT - 1 + i, 1.5), (HIT + 4 + i, 0))
for i, f in enumerate((STR, HIT, HIT2)):
    show(K, f'fx_star{i}', (f - 1, .25), (f + 2, 1.25), (f + 5, .8), (f + 10, 0))
    for j in range(2):
        show(K, f'fx_ping{i}{j}', (f + 2 * j, .25), (f + 5 + 2 * j, 1.2), (f + 9 + 2 * j, 1.5), (f + 12 + 2 * j, 0))
show(K, 'fx_dust', (HIT, .2), (HIT + 6, 1.15), (HIT + 11, 1.5), (HIT + 14, 0))
for q, n in SIDES:
    show(K, 'fx_cut' + n, (STR - 3, .55, (0, .10, .12), (0, 0, q * 40)), (STR, 1.0, (0, 0, 0), (0, 0, 0)), (STR + 4, 1.12, (0, -.08, -.04), (0, 0, -q * 12)), (STR + 8, (1.15, .1, 1), (0, -.10, -.06), (0, 0, -q * 18)))
for i, n in enumerate(ZIG):
    j = i % 2 * 3
    show(K, n, (HIT + j, (.6, .2, .6)), (HIT + 2 + j, 1.1), (HIT + 4 + j, (.8, 1.2, .8)), (HIT + 6 + j, 1.2), (HIT + 9 + j, (.05, 1.3, .05)))
for i, (n, d) in enumerate(SPK):
    q = d * (1.0 + .35 * (i % 3)); f0 = HIT if i % 2 == 0 else HIT2
    o = A(0, 0, 0) if i % 2 == 0 else TG2 - TG1
    show(K, n, (f0, .4, tuple(o)), (f0 + 7, 1.15, tuple(o + q * .8)), (f0 + 14, 1, tuple(o + q * 1.15 - A(0, 0, .30))), (f0 + 21, 0, tuple(o + q * 1.3 - A(0, 0, .95))))
m.play('attack', ATT, {9: SCOOP, 12: SCOOP, FLICK + 3: TOSS, STR - 7: WIND, STR - 5: WIND, STR: STRIKE, STR + 6: SWEPT, HIT + 8: SWEPT, HIT2 + 2: WATCH, 72: WATCH}, K,
       live(lambda f: (road(RD, f), spin((1, 0, 0), TURNS(f)))), step=1, hit=HIT)

DEF, GA, GB = 72, 16, 52
CROSS = arms(m.fight(1, .62, 1.10, 12, 8, (0, .15)), (.42, -2.05, 5.00), (-.55, -.25, .80), (-.3, 1, .1), (-.42, -2.25, 4.90), (.55, -.25, .80), (.3, 1, .1), (1, .3, -.6), (-1, .3, -.6))
JOLT = arms(m.fight(1, .76, 1.15, 12, 4, (0, .45)), (.44, -1.75, 4.80), (-.58, -.15, .80), (-.3, 1, .1), (-.44, -1.95, 4.70), (.58, -.15, .80), (.3, 1, .1), (1, .3, -.6), (-1, .3, -.6))
CON = [GA + 2 + 4 * i for i in range(NB_)]                                # the ball runs round and rings every bumper
RC = RB - .27 - BR


def ring_road(f):
    keys = {0: (B0, 0), 8: (B0, 0)}
    for i, c in enumerate(CON):
        keys[c] = (orb(BA[i], RC), 0)
    keys[CON[-1] + 5] = (B0, 0); keys[DEF] = (B0, 0)
    return road(keys, f)


K = m.blink({}, 62)
for i, (n, p) in enumerate(BUM):
    s0 = 5 + i
    out = CON[-1] + 6 + i // 2
    c = CON[i]
    show(K, n, (s0, (.8, .05, .8)), (s0 + 5, (1, 1.18, 1)), (s0 + 8, 1.0), (max(c, s0 + 9), 1.0), (max(c, s0 + 9) + 2, (1.16, .82, 1.16)), (max(c, s0 + 9) + 5, 1.0), (out, 1.0), (out + 5, (.8, .05, .8)))
    show(K, f'fx_lit{i}', (c - 1, .5, (0, 0, 0)), (c + 2, 1.25, (0, 0, .03)), (c + 6, 1.5, (0, 0, .05)), (c + 9, 0, (0, 0, .05)))
show(K, 'fx_wall', (GA - 4, (1, .05, 1)), (GA + 1, (1, 1.1, 1)), (GA + 4, 1.0), (32, 1.0), (35, (1.05, 1.35, 1.05)), (40, 1.0), (GB, 1.0), (GB + 6, (1, .03, 1)))
show(K, 'fx_edge', (GA - 6, .2), (GA, 1.04), (GA + 3, 1.0), (32, 1.0), (35, 1.08), (40, 1.0), (GB, 1.0), (GB + 6, (.05, 1, .05)))
for i in range(2):
    show(K, f'fx_sho{i}', (GA, .4), (GA + 3, 1.3), (GA + 9, .1), (32, .4), (35, 1.5), (41, .1))
m.play('defend', DEF, {GA - 3: CROSS, 31: CROSS, 34: JOLT, 40: CROSS, GB: CROSS}, K, live(lambda f: (ring_road(f), roll(TH0 + 2 * pi * float(np.interp(f, [8, CON[0], CON[-1], CON[-1] + 5], [0, .06, .94, 1])))[1])), step=1, guard=(GA, GB))

# the entrance: he kneels over his crossed blades; the ball comes down the lane round him, every turn lights him up; he throws the blades open
SUM, OPN = 60, 30


def kneel(up=0.0, bow=1.0):
    p = m.stand(1, -4, 1, 0, .4)
    p['hips'] = dict(rot=(8 * bow, 0, -6), loc=(0, .15 * U, -(1.95 - up) * U)); p['spine'] = (12 * bow, 0, 2); p['chest'] = (12 * bow, 0, 3)
    p['neck'] = (12 * bow, 0, 0); p['head'] = (16 * bow, 0, 2)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.62 * U, -1.20 * U, an), (.30, -1, .3), 8)
    m.place(p, 'leg.R', (-.50 * U, 1.75 * U, an + .45 * U), (-.20, -1, -.8), quat((56, 0, -6)))
    return p


DOWN = arms(kneel(), (.42, -1.75, 3.40), (-.50, -.45, -.74), (-.3, .9, -.3), (-.42, -1.95, 3.30), (.50, -.45, -.74), (.3, .9, -.3), (1, .2, -.4), (-1, .2, -.4))
WAKE = arms(kneel(.35, .5), (.46, -1.95, 4.05), (-.55, -.45, .55), (-.3, 1, .1), (-.46, -2.10, 3.95), (.55, -.45, .55), (.3, 1, .1), (1, .2, -.4), (-1, .2, -.4))
OPEN = arms(m.fight(1, .30, 1.20, 6, -10, (0, .10)), (2.15, -.95, 5.90), (.62, -.35, .70), (-.5, -.6, .3), (-2.15, -.85, 5.75), (-.62, -.35, .70), (.5, -.6, .3), (.8, .8, -.6), (-.8, .8, -.6))
OPEN['head'] = (-9, 0, OPEN['head'][2])


def lane(f):
    """Down a winding ramp of air: two turns and a half, faster and faster, then it rolls out to its place."""
    w = float(np.interp(f, [0, 34, 46, SUM], [0, .84, 1, 1])); w = w if f > 34 else .84 * (f / 34) ** 1.35
    th = TH0 - 2 * pi * 2.5 * (1 - w)
    z = BR + 2.05 * max(0, 1 - f / 30) ** 1.2
    return Vector(orb(th, OR * (1 + .12 * min(1, max(0, 1 - f / 30))), z)), roll(TH0 - 6 * pi * (1 - w))[1]


K = {}
for e in ('eye.L', 'eye.R'):
    for f, v in ((0, .04), (OPN - 8, .04), (OPN - 4, 1.35), (OPN + 10, 1.15), (SUM, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_edge', (3, .15), (14, .72), (OPN - 2, .70), (OPN + 5, 1.15), (OPN + 12, 1.3), (OPN + 15, 0))
at_ = lambda p_: tuple(A(0, -.40, 1.35) - p_)
show(K, 'fx_star1', (OPN - 1, .2, at_(TG1)), (OPN + 3, .95, at_(TG1)), (OPN + 10, 0, at_(TG1)))
for j in range(2):
    show(K, f'fx_ping1{j}', (OPN + 2 * j, .2, at_(TG1)), (OPN + 6 + 2 * j, 1.15, at_(TG1)), (OPN + 11 + 2 * j, 1.5, at_(TG1)), (OPN + 14 + 2 * j, 0, at_(TG1)))
for i in range(2):
    show(K, f'fx_sho{i}', (OPN - 14 + 5 * i, .4), (OPN - 11 + 5 * i, 1.35), (OPN - 6 + 5 * i, .1), (OPN + 1, .4), (OPN + 4, 1.6), (OPN + 11, .1))
for i, n in enumerate(ZIG):
    show(K, n, (OPN + i % 3, (.5, .2, .5), at_(TG1)), (OPN + 3 + i % 3, 1.0, at_(TG1)), (OPN + 7 + i % 3, (.05, 1.2, .05), at_(TG1)))
m.play('summon', SUM, {0: DOWN, 14: DOWN, OPN - 5: WAKE, OPN - 2: WAKE, OPN + 5: OPEN, OPN + 15: OPEN, SUM: READY}, K, live(lane), step=1)

CARD = dict(clip='idle', frame=0, yaw=-20, pitch=-7, zoom=1.38, shift=(.035, -.040))
if '--count' in sys.argv:
    t_ = sorted(((sum(len(f_) - 2 for f_ in g.f), g.mat, list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])
    print(sum(x[0] for x in t_), t_[:45]); sys.exit()
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', -16, 4), ('body', 165, 8), ('head', 12, 3), ('chest', 10, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .38, soft=1)

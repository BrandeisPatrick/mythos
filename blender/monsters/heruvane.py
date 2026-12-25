"""Heruvane, a peregrine in the dress of a temple guard: wings of inlaid stone, a sun disc, a sickle sword."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Guardian('heruvane', 'Heruvane, Falcon of the High Noon', H=2.42, heads=7.1, build='m', deck='Egypt', role='medium', attribute='WIND', type='Winged Warrior', level=6, atk=2400, defense=1700,
             accent='#ffc63a', range='melee', reach=2.9,
             lore='He casts no shadow at noon and considers this good manners. Thieves are advised to work in the evening, when he is merely very fast.')
m.hands(left=38, right=150, spread=.6)
U, P, HC = m.U, m.P, m.HC
K_ = m.k
m.body(lapis)


def cuirass(t):                                                            # a corselet of feathers; two wings close round the chest
    k = np.clip((t.wz / m.H - .55) / .28, 0, 1)
    lapis(t, k)
    a = np.arctan2(t.wx, -(t.wy - P['chest'][1])); u = a * .20 * K_
    plumage(t, u, t.wz, .082 * K_, 1.5, rows=[BLUES, BLUES, GREENS, BLUES, BLUES, REDS])
    t.shade(.35, t.hollow, '#1a0a40')
    for z in (.565, .592):
        ridge(t, t.wz - z * m.H, .026, .010)


m.corselet(cuirass)
m.collar()


m.linen(1.72, .40)
m.tabard(1.60, .62, 4, .40)
m.girdle()

# ---- the head: a peregrine. Dark cap and moustache, pale cheek, yellow round the eye, a short hooked bill
q_ = lambda x, y, z: HC + A(x, y - .03, z + .03) * U
sk = [ball((.42 * U, .50 * U, .44 * U), 30, 20).move(*q_(0, -.06, .06)), ball((.30 * U, .30 * U, .28 * U), 24, 16).move(*q_(0, -.38, -.06)),
      tube([q_(0, .02, -.9), q_(0, 0, -.45), q_(0, -.05, 0)], [.34 * U, .34 * U, .36 * U], 24, 4)]
for s_ in (1, -1):
    sk.append(tube([q_(s_ * .30, -.16, .28), q_(s_ * .27, -.40, .21), q_(s_ * .13, -.60, .07)], [.05 * U, .085 * U, .04 * U], 12, 5))


MARK = [(-.58, .13), (-.40, .16), (-.28, .02), (-.34, -.22), (-.37, -.46), (-.44, -.24), (-.50, -.04)]


def peregrine(t):
    x, y, z = np.abs(t.wx) / U, (t.wy - HC[1]) / U, (t.wz - HC[2]) / U
    t.paint(t.ramp(z, [(-.8, '#d8b482'), (-.2, '#fff3da'), (.3, '#fff8ea')]))
    cap = np.maximum(t.soft((z - .13 - .10 * np.clip(y + .3, -1, 1)) * U), t.soft((y + .02) * U + .02))
    t.paint(t.ramp(z, [(-.6, LAP0), (.2, LAP), (.6, LAP2)]), cap)
    m_ = t.shape(MARK, 'side', on=(0 * x, y, z), size=1, soft=.004 / U)
    g_ = t.shape(MARK, 'side', on=(0 * x, y, z), size=1, grow=.030, soft=.004 / U)
    gold(t, g_ * (1 - cap)); t.raise_(.004, g_)
    t.paint(t.ramp(z, [(-.5, LAP0), (.1, LAP)]), m_)
    d, r, k, f = feathers(x * U * 1.0 + 0 * y, z * U - .3 * y * U, .055, 1.5)
    t.shade(.22, t.soft(.006 - d) * (1 - m_) * (1 - g_) * (z < .35), '#6a4a90')
    t.shade(.4, t.hollow, '#2a1040')


m.add(beast(sk, .035 * U * 1.0, 6, 5200).brush(peregrine), 'head')
beak = tube([q_(0, -.52, .02), q_(0, -.72, .03), q_(0, -.88, -.07), q_(0, -.93, -.20), q_(0, -.90, -.31)], [(.17 * U, .19 * U), (.145 * U, .16 * U), (.10 * U, .115 * U), (.055 * U, .07 * U), (0, 0)], 24, 6)


def bill(t):
    y, z = (t.wy - HC[1]) / U, (t.wz - HC[2]) / U
    t.paint(t.ramp(-y, [(.55, GOLD1), (.66, GOLD2), (.74, '#5a7ac0'), (.95, LAP0)]))
    l = t.line([(-.50, -.10), (-.66, -.10), (-.80, -.13), (-.88, -.20)], .030, 'side', on=(0 * y, y, z), soft=.006)
    t.paint(KOHL, l); t.raise_(-.006, l)
    n = t.line([(-.68, .07), (-.72, .08)], .045, 'side', on=(0 * y, y, z), soft=.006)
    t.paint(KOHL, n)


m.add(beak.use('bone').paint('#ffffff').surface('smooth').brush(bill), 'head')
for s_ in (1, -1):
    almond(m, q_(s_ * .325, -.42, .10), (s_ * .80, -.55, .05), (0, .05, 1), 'head', .26 * U)


def hair(t):                                                               # heavy strands of lapis, each end in gold
    t.paint(t.ramp(t.q, [(0, LAP2), (.35, LAP), (1, LAP0)]))
    nemes(t, t.a * .215, .0675, t.soft(t.q * U - .10 * U))
    bands(t, t.d, .085 * K_, 1, .030, .012)
    lo_ = t.band(t.q, .10, .05, .01)
    gold(t, np.maximum(lo_, t.soft(.022 - t.d))); t.raise_(.006, lo_)
    t.shade(.4, t.hollow, '#1a0a40')


m.wig(hair, high=1.03, y=.10)

# ---- the sun he carries on his head
R = .48 * U
disc = lathe([(0, -.05 * U), (R * .5, -.05 * U), (R * .86, -.05 * U), (R * .97, -.035 * U), (R, 0), (R * .97, .035 * U), (R * .86, .05 * U), (R * .5, .05 * U), (0, .05 * U)], 48, 1, 180).rot(90, 0, 0)
SC = A(0, HC[1] + .02 * U, m.H + .06 * U + R * .92)
m.add(disc.use('bone').paint('#ffffff').surface('smooth').brush(lambda t: sun(t, np.hypot(t.x, t.y), R)).move(*SC), 'head')

# ---- wings: one curved sheet each, five rows of small feathers above, the long ones below
SH = P['shoulder']
W0 = A(.18 * U, SH[1] + .62 * U, SH[2] - .10 * U)
nf = 15
S1 = np.linspace(0, 1, nf * 4 + 1)
E_ = spline([W0, W0 + A(1.00, .30, .62) * U, W0 + A(2.15, .32, .92) * U, W0 + A(3.05, .22, .42) * U], 40)
e_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E_, axis=0), axis=1))]); WL = e_[-1]
E_ = np.stack([np.interp(S1 * WL, e_, E_[:, i]) for i in range(3)], 1)
ang = np.radians(np.interp(S1, [0, .5, .8, 1], [-4, 12, 28, 62]))
D_ = np.stack([sin(ang), .10 * sin(S1 * pi), -cos(ang)], 1)
LN = np.interp(S1, [0, .25, .6, .85, 1], [1.7, 2.15, 2.75, 2.75, 1.7]) * U
tipk = 1 - .085 * (2 * np.abs((S1 * nf) % 1 - .5)) ** 2.2
V1 = np.linspace(0, 1, 11)
pts = np.stack([E_ + D_ * (LN * tipk * v)[:, None] + A(0, 1, 0) * (.22 * U * (v - v * v) * 2)[..., None] for v in V1], 1)
uv = np.stack([np.stack([S1 * WL, LN * tipk * v], 1) for v in V1], 1)
wing = sheet(pts, uv, (.055 - .030 * V1)[None] * U * 1.4)


def pinion(t):
    u, v = t.x, t.z
    top = .40 * np.interp(u / WL, S1, LN)
    lapis(t, .75 - .3 * v / (2.6 * U))
    end = np.interp(u / WL, S1, LN)
    low = t.soft(v - top)
    quills(t, u, v, WL / nf, top, end, low, BLUES, GREENS)
    plumage(t, u, -v, .105 * K_, 1.35, 1 - low, rows=[BLUES, REDS, BLUES, GREENS, BLUES])
    ridge(t, v - top, .026, .010)
    n = t.soft(.045 * K_ - v); gold(t, n); t.raise_(.010, n)


for s_, sd in ((1, '.L'), (-1, '.R')):
    f = A(s_, 1, 1)
    i1 = np.argmin(np.abs(S1 - .42))
    m.bone('wing1' + sd, W0 * f, E_[i1] * f, 'chest'); m.bone('wing2' + sd, E_[i1] * f, E_[-1] * f, 'wing1' + sd)
b_ = smoothstep(wing.p0[:, 0] / WL, .28, .62)
wing.w = ('map', {'wing1.L': 1 - b_, 'wing2.L': b_}, 0)
wing.whole = True


class _W:                                                                   # exact weights survive the mirror
    pass


wing.brush(pinion)
m.add(wing)
r_ = wing.copy(); r_.v[:, 0] *= -1; r_.f = [q[::-1] for q in r_.f]; r_.w = ('map', {'wing1.R': 1 - b_, 'wing2.R': b_}, 0); r_.whole = True
m.add(r_)

# ---- the sickle sword
g_, ax_, pn_ = m.grip[-1]
# its middle line (x, z) and half width, from the pommel to the tip
C_ = spline(np.array([(0, -.17), (0, .0), (0, .16), (.0, .30), (.045, .43), (.115, .56), (.150, .70), (.125, .86), (.045, 1.00), (-.075, 1.08)]) * K_, 6)
W_ = np.interp(np.linspace(0, 1, len(C_)), np.linspace(0, 1, 10), np.array([.030, .024, .024, .040, .062, .072, .074, .072, .060, .004])) * K_
T_ = np.gradient(C_, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N_ = np.stack([T_[:, 1], -T_[:, 0]], 1)
cw = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))])
ks = np.array([-1, -.72, -.3, .3, .72, 1.])
sP = np.stack([np.stack([C_[:, 0] + N_[:, 0] * W_ * k, 0 * W_, C_[:, 1] + N_[:, 1] * W_ * k], 1) for k in ks], 1)
sw = sheet(sP, np.stack([np.stack([W_ * k, cw], 1) for k in ks], 1), (np.array([.010, .034, .042, .042, .034, .006]) * K_)[None], 'metal')


def khopesh(t):
    x, z = t.x / K_, t.z / K_
    w = np.interp(t.z, cw, W_) / K_
    gold(t, v=.35 + .5 * np.clip(z / 1.3, 0, 1))
    t.paint('#fff4cc', t.soft((x - w + .024) * K_) * (z > .46))
    blade = t.soft((z - .50) * K_) * t.soft((1.10 - z) * K_)
    d = (.018 - np.abs(x + .004)) * K_
    inlay(t, d, BLUES, blade * t.soft(d + .008), .010)
    grip = t.soft((.30 - z) * K_)
    t.paint(LAP, grip); s_ = t.stripes(z + x, .06, .34) * grip; gold(t, s_); t.raise_(.005, s_)
    ridge(t, (z - .34) * K_, .045, .010); ridge(t, (z - .03) * K_, .030, .010)


m.add(sw.paint('#ffffff').brush(khopesh).aim(g_, ax_, pn_), 'hand.R')

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_arc{i}'); m.add(crescent((1.05 + .22 * i), -70 + 8 * i, 62 - 6 * i, .30 - .06 * i, ('#fff2c0', '#ffc34a', '#d2762a'), 40, .85 - .15 * i).move(0, 0, .5), f'fx_arc{i}')
fxbone(m, 'fx_dust'); m.add(sandring(.75, .5, .26, 48, 1).move(0, 0, .5), 'fx_dust')
fxbone(m, 'fx_sun'); m.add(sunring(.62, .14).move(0, 0, .5), 'fx_sun'); m.add(sunring(.40, .06, al=.7).move(0, 0, .5), 'fx_sun')
for i in range(3):
    fxbone(m, f'fx_grain{i}'); m.add(grains(12, .42, .030, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- posture
Z = P['shoulder'][2] / U


def wings(p, up=0, open_=0, back=0, fold=0):
    """up: raises the whole wing; open_: swings it forward (+) ; fold: the outer half hangs."""
    p.update(both('wing1', 0, -up, back)); p.update(both('wing2', 0, fold - up * .3, open_))
    return p


def ready(b=0.0):
    p = m.lean((-.05, 0, -.16 + .015 * b), (3, 0, -14), (2 - b, 0, 4), (1 - 1.2 * b, 0, 5), (-2, 0, 3), (-3 + b, 0, 4))
    m.feet(p, (.52, -.42, 0, 16, 0), (-.52, .30, 0, -38, 0))
    m.hold(p, -1, A(-1.28, -.62, Z - 1.50 + .02 * b) * U, (-.30, -.42, .86), (.9, -.45, .1), (-.9, .6, -.4))
    m.place(p, 'arm.L', A(1.12, -.72, Z - 1.72 + .02 * b) * U, (.9, .7, -.3)); p['hand.L'] = (-10, 20, 0)
    return wings(p, -16 + 3 * b, 0, 24, 10 - 2 * b)


READY = ready()
m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(1)}, loop=True, step=3)

ATT, HIT = 60, 28
CROUCH = m.lean((-.05, .22, -.95), (16, 0, -30), (8, 0, -4), (6, 0, -6), (-8, 0, 12), (-12, 0, 20))
m.feet(CROUCH, (.50, -.50, 0, 14, 0), (-.56, .55, 0, -40, 0)); m.hold(CROUCH, -1, A(-1.35, .55, Z - 1.35) * U, (-.35, .72, .55), (.9, .4, .1), (-.9, .7, -.3))
m.place(CROUCH, 'arm.L', A(.55, -1.35, Z - 1.55) * U, (.9, .2, -.6)); wings(CROUCH, 34, 0, 8, -6)
LEAP = m.lean((0, -1.9, 1.25), (-8, 0, -34), (-8, 0, -6), (-10, 0, -10), (4, 0, 14), (10, 0, 24))
m.feet(LEAP, (.34, -2.35, 1.95, 6, 20), (-.36, -.95, .75, -20, 62)); m.hold(LEAP, -1, A(-.95, -1.55, Z + 2.35) * U, (-.25, .75, .62), (.85, .5, .1), (-1, .3, .2))
m.place(LEAP, 'arm.L', A(1.15, -2.75, Z + .55) * U, (.9, .3, -.4)); wings(LEAP, 40, 0, -6, -14)
CUT = m.lean((.05, -3.35, -.62), (30, 0, 26), (10, 0, 8), (10, 0, 12), (-14, 0, -14), (-24, 0, -20))
m.feet(CUT, (.62, -2.55, .06, 26, 30), (-.32, -4.45, 0, -8, 0)); m.hold(CUT, -1, A(.05, -5.05, Z - 1.75) * U, (.30, -.93, -.18), (.6, .1, -.8), (-.9, .2, .3))
m.place(CUT, 'arm.L', A(1.45, -2.35, Z - .75) * U, (.9, .7, .2)); wings(CUT, -6, -26, 40, 18)
LOW = m.lean((.05, -3.40, -.78), (32, 0, 32), (11, 0, 9), (11, 0, 14), (-14, 0, -16), (-24, 0, -24))
m.feet(LOW, (.62, -2.55, .06, 26, 32), (-.32, -4.45, 0, -8, 0)); m.hold(LOW, -1, A(.35, -4.75, Z - 2.35) * U, (.62, -.72, -.32), (.6, .1, -.8), (-.9, .2, .3))
m.place(LOW, 'arm.L', A(1.45, -2.30, Z - .85) * U, (.9, .7, .2)); wings(LOW, -12, -20, 44, 22)
BACK = m.lean((0, -1.2, .45), (4, 0, -6), (0, 0, 0), (0, 0, 0), (0, 0, 0), (-4, 0, 0))
m.feet(BACK, (.46, -1.55, .70, 14, 24), (-.46, -.85, .62, -30, 34)); m.hold(BACK, -1, A(-1.15, -2.0, Z - .75) * U, (-.30, -.42, .86), (.9, -.45, .1), (-.9, .6, -.4))
m.place(BACK, 'arm.L', A(1.2, -1.9, Z - .95) * U, (.9, .7, -.3)); wings(BACK, 30, 0, 4, -8)
K = {}
HP = A(0, -4.6 * U, .72)
for i in range(3):
    show(K, f'fx_arc{i}', (HIT - 3 + i, .55, to(HP + A(0, .5, .15)), (0, 0, 90)), (HIT + i, 1.0, to(HP), (28, 0, 90)), (HIT + 5 + i, 1.08, to(HP), (44, 0, 90)), (HIT + 10 + i, (1.1, 1.1, .05), to(HP), (50, 0, 90)))
for f0, y in ((8, 0), (HIT + 1, -3.5 * U)):
    show(K, 'fx_dust', (f0, .35, to((0, y, .02))), (f0 + 4, 1.05, to((0, y, .02))), (f0 + 9, (1.5, 1.5, .5), to((0, y, .02))), (f0 + 13, (1.7, 1.7, .03), to((0, y, .02))))
for i in range(3):
    o_ = HP + A((i - 1) * .25, 0, -.2)
    show(K, f'fx_grain{i}', (HIT, .3, to(o_)), (HIT + 6, 1.1 + .2 * i, to(o_ + A(0, -.2, .15))), (HIT + 14, (1.5, 1.5, 1.2), to(o_ + A(0, -.3, -.15))), (HIT + 18, .05, to(o_ + A(0, -.3, -.4))))
m.play('attack', ATT, {9: CROUCH, 12: CROUCH, 21: LEAP, HIT: CUT, HIT + 9: LOW, 48: BACK}, K, step=1, hit=HIT)

DEF, GA, GB = 60, 12, 44
WRAP = m.lean((0, .18, -.80), (12, 0, 0), (6, 0, 0), (5, 0, 0), (-6, 0, 0), (-10, 0, 0))
m.feet(WRAP, (.55, -.48, 0, 16, 0), (-.55, .42, 0, -34, 0)); m.hold(WRAP, -1, A(-.30, -1.45, Z - 1.35) * U, (.72, -.25, .62), (.3, .95, 0), (-.9, .2, -.6))
m.place(WRAP, 'arm.L', A(.45, -1.30, Z - 1.20) * U, (.9, .2, -.6))
wings(WRAP, -6, -40, -104, 14)
PUSH = m.lean((0, .34, -.95), (16, 0, 0), (8, 0, 0), (7, 0, 0), (-8, 0, 0), (-14, 0, 0))
m.feet(PUSH, (.55, -.48, 0, 16, 0), (-.55, .42, 0, -34, 0)); m.hold(PUSH, -1, A(-.30, -1.25, Z - 1.55) * U, (.72, -.25, .62), (.3, .95, 0), (-.9, .2, -.6))
m.place(PUSH, 'arm.L', A(.45, -1.15, Z - 1.40) * U, (.9, .2, -.6)); wings(PUSH, -8, -44, -108, 14)
K = {}
show(K, 'fx_sun', (GA, .3, to((0, -1.05, 1.2))), (GA + 6, 1.15, to((0, -1.10, 1.25))), (GB - 4, 1.2, to((0, -1.10, 1.25))), (GB + 5, (1.5, 1, 1.5), to((0, -1.1, 1.25))), (GB + 6, .05, to((0, -1.1, 1.25))))
show(K, 'fx_dust', (8, .4, to((0, 0, .02))), (13, 1.1, to((0, 0, .02))), (19, (1.5, 1.5, .4), to((0, 0, .02))), (23, (1.6, 1.6, .03), to((0, 0, .02))))
m.play('defend', DEF, {GA: WRAP, 24: WRAP, 28: PUSH, 35: WRAP, GB: WRAP}, K, step=2, guard=(GA, GB))

SUM = 62
BOW = m.lean((0, .25, -1.70), (18, 0, 0), (12, 0, 0), (12, 0, 0), (12, 0, 0), (16, 0, 0))
m.feet(BOW, (.42, -.62, 0, 10, 0), (-.42, 1.15, .14, -14, 58, (-.15, -1, -.4))); m.hold(BOW, -1, A(-.75, -.95, 1.55) * U, (-.05, -.30, -.95), (.9, -.3, 0), (-.9, .6, -.1))
m.place(BOW, 'arm.L', A(.55, -.85, 2.35) * U, (.9, .3, -.2)); wings(BOW, -34, -58, -66, 12)
OPEN = m.lean((0, 0, .05), (-5, 0, 0), (-5, 0, 0), (-7, 0, 0), (0, 0, 0), (0, 0, 0))
m.feet(OPEN, (.50, -.42, 0, 16, 0), (-.50, .30, 0, -38, 0)); m.hold(OPEN, -1, A(-1.55, -.55, Z + .65) * U, (-.35, -.25, .90), (.9, -.35, .1), (-.9, .5, -.4))
m.place(OPEN, 'arm.L', A(1.65, -.55, Z - .55) * U, (.8, .8, -.4)); wings(OPEN, 30, 0, 0, -14)
K = {}
show(K, 'fx_sun', (22, .2, to(SC + A(0, -.02, 0))), (32, 1.0, to(SC + A(0, .05, .05))), (42, (1.6, 1, 1.6), to(SC + A(0, .05, .05))), (48, (1.9, 1, 1.9), to(SC + A(0, .05, .05))), (49, .05, to(SC)))
show(K, 'fx_dust', (24, .4, to((0, 0, .02))), (31, 1.2, to((0, 0, .02))), (40, (1.7, 1.7, .5), to((0, 0, .02))), (45, (1.9, 1.9, .03), to((0, 0, .02))))
m.play('summon', SUM, {0: BOW, 14: BOW, 30: OPEN, 42: OPEN}, K, step=2)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=22, yaw=-28, pitch=2, zoom=1.12), ao=0 if '--draft' in sys.argv else .5)

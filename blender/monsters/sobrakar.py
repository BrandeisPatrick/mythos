"""Sobrakar, keeper of the sluice: a broad crocodile guard with a door for a shield. Scutes, belly plates and the shield's picture are paint."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Guardian('sobrakar', 'Sobrakar, Keeper of the Sluice', H=2.45, heads=6.7, build='big', deck='Egypt', role='medium', attribute='WATER', type='Beast-Warrior', level=6, atk=2100, defense=2700,
             accent='#5fe0cc', range='melee', reach=2.7,
             lore='The river rises when he opens the gate and falls when he closes it. The priests hold a festival for this. He would prefer a chair.')
m.hands(left=150, right=150)
U, P, HC, K_ = m.U, m.P, m.HC, m.k


def hide(t, v, hollow=.5):                                                  # scutes on the limbs, in even rows
    lapis(t, v, hollow)
    d, c, r, dv = cells(np.arctan2(t.wx - np.sign(t.wx) * .3, -t.wy) * .16, t.wz, .070, .062, .5)
    e = t.soft(.008 - np.minimum(d, dv), .005)
    t.shade(.42, e, '#0a0a40'); t.raise_(-.005, e)


m.body(hide, under=(76, 92))


def corslet(t):                                                             # broad gold and lapis scales, with a plain leather waist
    k = np.clip((t.wz / m.H - .53) / .28, 0, 1)
    a = np.arctan2(t.wx, -(t.wy - P['chest'][1])); u = a * .26 * K_
    plumage(t, u, t.wz, .118 * K_, 1.15, rows=[GREENS, GREENS, BLUES, GOLDS], shaft=False)
    t.shade(.35, t.hollow, '#1a0a40')
    ridge(t, t.wz - .56 * m.H, .034, .010)


m.corselet(corslet)
m.collar(27, off=.085)
m.linen(1.62, .50, 34)
m.tabard(1.50, .66, 2, .50)
m.girdle(98.5, .20)

# ---- the head of a Nile crocodile: a long flat snout, eyes high on the skull, the teeth of the lower jaw outside
H0 = HC + A(0, -.02, .02) * U
q_ = lambda x, y, z: H0 + A(x, y, z) * U
sk = [ball((.40 * U, .46 * U, .29 * U), 30, 20).move(*q_(0, .02, .08)),
      tube([q_(0, -.10, .08), q_(0, -.52, .03), q_(0, -.95, -.02), q_(0, -1.36, -.03), q_(0, -1.56, -.02)], [(.36 * U, .20 * U), (.255 * U, .135 * U), (.185 * U, .100 * U), (.180 * U, .095 * U), (.13 * U, .075 * U)], 30, 6),
      ball((.115 * U, .11 * U, .06 * U), 16, 10).move(*q_(0, -1.44, .065)),
      tube([q_(0, .20, -1.0), q_(0, .12, -.55), q_(0, .04, -.05)], [(.42 * U, .42 * U), (.40 * U, .40 * U), (.36 * U, .34 * U)], 26, 4)]
for s_ in (1, -1):
    sk.append(tube([q_(s_ * .24, .22, .28), q_(s_ * .25, -.05, .34), q_(s_ * .20, -.32, .22), q_(s_ * .12, -.60, .13)], [.06 * U, .105 * U, .07 * U, .03 * U], 14, 5))


def scute(t):
    x, y, z = np.abs(t.wx) / U, (t.wy - H0[1]) / U, (t.wz - H0[2]) / U
    lapis(t, np.clip(.50 + .9 * z + .15 * t.n[:, 2], 0, 1))
    top = smoothstep(t.n[:, 2], .1, .4)
    d, i, e = t.cells(.105, 3, on=(t.wx * 1.0, t.wy, t.wz * .4), jitter=.45)
    j = (1 - smoothstep(i, .05, .16)) * top * t.soft((y + 1.35) * U)
    t.shade(.5, j, '#0a0a40'); t.raise_(-.006, j)
    side = (0 * y, y, z)
    lip = t.line([(-1.62, -.075), (-1.36, -.105), (-1.0, -.095), (-.62, -.10), (-.30, -.12), (.02, -.06)], .055, 'side', side, soft=.01)
    gold(t, lip); t.raise_(.006, lip)
    kohl(t, [(-.46, .15), (-.30, .245), (-.12, .25), (.06, .17), (.24, .14)], 'side', .045, side)
    kohl(t, [(-.46, .15), (-.28, .12), (-.10, .13), (.06, .17)], 'side', .045, side)
    n = t.soft((.035 - np.hypot(x - .055, y + 1.47)) * U) * (t.n[:, 2] > .2); t.paint(KOHL, n)
    g = t.soft((.045 - np.abs(x - .0)) * U) * top * t.soft((y + 1.22) * U) * t.soft((-.25 - y) * U)
    gold(t, g); t.raise_(.006, g)
    p = t.soft(-t.n[:, 2] - .70) * t.soft((-.30 - y) * U); t.paint(CARN0, p)
    t.paint(SAND1, t.soft((-.42 - z) * U) * smoothstep(-t.n[:, 1], .1, .4))
    t.shade(.35, t.hollow, '#1a0a40')


m.add(beast(sk, .036 * U, 6, 6500).brush(scute), 'head')
m.bone('jawc', q_(0, .0, -.13), q_(0, -1.0, -.20), 'head')
jw = beast([tube([q_(0, .06, -.17), q_(0, -.45, -.20), q_(0, -.95, -.19), q_(0, -1.34, -.185), q_(0, -1.49, -.175)], [(.33 * U, .12 * U), (.235 * U, .085 * U), (.165 * U, .062 * U), (.155 * U, .058 * U), (.10 * U, .045 * U)], 28, 6)], .030 * U, 4, 2200)
m.add(jw.brush(lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, SAND2), (.0, SAND1), (.35, SAND1), (.55, CARN), (1, CARN0)])),
                          t.shade(.35, t.stripes(t.wy, .085, .16, soft=.005) * (t.n[:, 2] < .2), '#7a3a1a'))), 'jawc')
for s_ in (1, -1):                                                          # each row of teeth is one zigzag strip
    for up_, yy, x0, z0, h, bn in ((1, np.linspace(-1.40, -.42, 57), None, -.085, -.095, 'head'), (0, np.linspace(-1.30, -.50, 41), None, -.165, .085, 'jawc')):
        w_ = np.interp(yy, [-1.5, -1.36, -.95, -.52, -.1], [.125, .172, .180, .245, .34]) - (.0 if up_ else .022)
        z_ = np.abs((np.arange(len(yy)) / 8) % 1 - .5) * 2
        big = np.interp(yy, [-1.4, -1.15, -.95, -.42], [1.15, .8, 1.15, .7])
        pp = np.stack([np.stack([s_ * w_, yy, z0 + h * k * (1 - .92 * z_) * big], 1) for k in (0, .5, 1)], 1)
        m.add(sheet(H0 + pp * U, np.stack([np.stack([yy, 0 * yy + k], 1) for k in (0, .5, 1)], 1), np.array([.030, .022, .008])[None] * U).paint('#fff6dc'), bn)
    almond(m, q_(s_ * .325, -.17, .205), (s_ * .90, -.40, .18), (0, .05, 1), 'head', .24 * U)

# ---- the tail
T0 = m.M(A(0, .10, .93))
tp = [T0 + A(0, .02, 0), T0 + A(0, .30, -.14) * K_, T0 + A(0, .62, -.42) * K_, T0 + A(0, .98, -.72) * K_, T0 + A(0, 1.40, -.92) * K_, T0 + A(0, 1.85, -.98) * K_]
tp[-1][2] = max(tp[-1][2], .06)
m.chain('tail', tp, 'hips')
TB = [f'tail{i}' for i in range(1, 6)]
tr = [(.175, .165), (.165, .170), (.130, .150), (.095, .115), (.058, .070), (.010, .014)]
tl = tube(tp, [(a * K_, b * K_) for a, b in tr], 26, 7, up=(0, 0, 1), sharp=180); TLN = tl.p0[:, 2].max()


def tailp(t):
    s = t.z
    lapis(t, np.clip(.45 + .45 * t.n[:, 2], 0, 1))
    u = np.arctan2(t.wx, .001 + (t.n[:, 2])) * .14
    d, c, r, dv = cells(np.arctan2(t.x, t.y) * .13, s, .082, .105, 0)
    e = t.soft(.009 - np.minimum(d, dv), .005); t.shade(.45, e, '#0a0a40'); t.raise_(-.006, e)
    b = t.soft(-.45 - t.n[:, 2], .05); t.paint(t.ramp((s / .105) % 1, [(0, SAND0), (.3, SAND1), (1, SAND2)]), b)
    for q in (.30, .58):
        bands(t, s, q * TLN, 1, .036, .012)


m.add(tl.paint('#ffffff').use('bone').surface('smooth').brush(tailp), bones=['hips'] + TB, power=5)
cv = spline(np.array(tp), 12); tt = np.linspace(0, 1, len(cv)); hh = np.interp(tt, np.linspace(0, 1, 6), [b * K_ for _, b in tr])  # one crest, notched like the real one
tz = np.abs((tt * 11) % 1 - .5) * 2
cp = np.stack([cv + A(0, .25, 1) / 1.03 * (hh * .8 + k * (.030 + .085 * (1 - tz)) * K_ * np.interp(tt, [0, .12, .8, 1], [0, 1, .8, .1]))[:, None] for k in (0, .5, 1)], 1)
cr = sheet(cp, np.stack([np.stack([tt, 0 * tt + k], 1) for k in (0, .5, 1)], 1), np.array([.050, .034, .014])[None] * K_)
m.add(cr.brush(lambda t: (t.paint(t.ramp(t.z, [(0, TURQ0), (.5, TURQ), (1, GOLD1)])))), bones=['hips'] + TB, power=5)

# ---- the shield, tall as a door: rounded above, the whole face one picture
g_, ax_, pn_ = m.grip[1]
fr_ = unit(np.cross(ax_, pn_)); xr_ = np.cross(-fr_, ax_)
SW, SB, ST = .43 * K_, -.86 * K_, .74 * K_                                    # half width, foot and head measured from the grip
nu, nv = 25, 31
uu, vv = np.linspace(-1, 1, nu), np.linspace(0, 1, nv)
top = lambda x: (ST - SW * .55) + SW * .55 * np.sqrt(np.clip(1 - np.abs(x) ** 2.4, 0, 1))
sp = np.array([[[u * SW * (1 - .10 * (1 - v)), 0, SB + (top(u) - SB) * v] for v in vv] for u in uu])
depth = .11 * K_ + .085 * K_ * (1 - (sp[..., 0] / SW) ** 2)                  # it stands before the fist and is bowed
w3 = lambda x, d, z: g_ + x[..., None] * xr_ + d[..., None] * fr_ + z[..., None] * ax_
pts = w3(sp[..., 0], depth, sp[..., 2])
shd = sheet(pts, np.stack([sp[..., 0], sp[..., 2]], -1), .040 * K_)


def door(t):
    x, z, ax = t.x, t.z, np.abs(t.x)
    front = 1 - t.soft(t.y - .5, .1)
    lapis(t, (z - SB) / (ST - SB))
    e = np.minimum(np.minimum(SW * (1 - .10 * (1 - np.clip((z - SB) / (ST - SB), 0, 1))) - ax, z - SB), (top(np.clip(x / SW, -1, 1)) - z) * np.clip(1.25 - (ax / SW) ** 4, .3, 1))
    b = t.soft(.050 * K_ - e); gold(t, b); t.raise_(.010, t.soft(.050 * K_ - e, .012))
    inlay(t, .028 * K_ - np.abs(e - .085 * K_), GREENS, t.soft(.030 * K_ - np.abs(e - .085 * K_)), .010)
    inn = t.soft(e - .13 * K_) * front
    # the sun between two wings
    c = .36 * K_; r = np.hypot(x, z - c)
    wx = ax / (.30 * K_); v = c + .055 * K_ + .05 * K_ * np.sin(np.clip(wx, 0, 1) * 2.4) - z; ln = (.20 - .09 * wx) * K_
    on = inn * t.soft(np.minimum(v, ln - v)) * t.soft((1 - wx) * .3)
    dd = cells(ax, v, .056 * K_, 9)[0]; f = v / ln
    inlay(t, np.minimum(np.minimum(dd, np.minimum(v, ln - v)), np.abs(f - .5) * ln), [GREENS, REDS], on, .010, np.where(f < .5, .2, .8))
    R = .088 * K_; s_ = t.soft(R - r) * front; gold(t, s_); inlay(t, R * .84 - r, REDS, s_ * t.soft(R * .86 - r), .012)
    # three waves of the river, and signs below
    m_ = inn * t.soft(.03 * K_ - z) * t.soft(z + .60 * K_)
    column(t, x, z, .30 * K_, m_, '#ffe9b8', LAP, 8, .145 * K_)
    for q in (.09, .13, .17):
        d = .012 * K_ - np.abs(z - q * K_ - .016 * K_ * np.sin(x * 2 * pi / (.13 * K_)))
        g = t.soft(d) * inn; gold(t, g); t.raise_(.006, g)
    bk = 1 - front; t.paint(t.ramp((z - SB) / (ST - SB), [(0, '#6a3a1e'), (1, '#b8763e')]), bk)
    for q in (-.40, .30):
        ridge(t, z - q * K_, .045, .010, bk)


m.add(shd.brush(door), 'hand.L')
m.add(tube([w3(A(0.)[0], A(.135 * K_)[0], A(z)[0]) if False else g_ + fr_ * d * K_ + ax_ * z * K_ for z, d in ((-.20, .17), (-.13, .02), (0, 0), (.13, .02), (.20, .17))], .022 * K_, 12, 5, sharp=180).paint(GOLD1).use('metal'), 'hand.L')

# ---- the mace: a pear of stone on a banded shaft
h_, ay_, py_ = m.grip[-1]
mc = lathe([(0, -.30), (.030, -.295), (.036, -.27), (.022, -.24), (.022, .0), (.024, .52), (.030, .58), (.085, .62), (.125, .70), (.130, .78), (.095, .87), (.040, .92), (0, .93)], 28, 4, 180).scale(K_)


def mace(t):
    z = t.z / K_
    t.paint(t.ramp(z, [(-.3, LAP0), (.5, LAP)]))
    st = t.stripes(z, .075, .3) * t.soft(.18 - z) * t.soft(z + .24); gold(t, st); t.raise_(.005, st)
    bands(t, t.z, .40 * K_, 1, .026, .010)
    hd = t.soft(z - .57); t.paint(t.ramp(z, [(.55, SAND0), (.75, SAND1), (.95, SAND2)]), hd)
    a = np.arctan2(t.x, t.y)
    d = np.minimum(cells(a / (2 * np.pi) * 10 * .07, 0 * a, .07, 9)[0], .045 - np.abs(z - .745))
    inlay(t, d, [BLUES, REDS], t.soft(.05 - np.abs(z - .745)), .012, (np.floor(a / (2 * np.pi) * 10) % 2 + .5) / 2)
    ridge(t, (z - .59) * K_, .03, .009); gold(t, t.soft(z - .885)); gold(t, t.soft(-.255 - z))


m.add(mc.paint('#ffffff').use('bone').surface('smooth').brush(mace).aim(h_, ay_, py_), 'hand.R')

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.65 + .28 * i, .5, .30 - .03 * i, 44, i).move(0, 0, .5), f'fx_wave{i}')
fxbone(m, 'fx_arc'); m.add(crescent(1.35, -66, 60, .30, ('#fff2c0', '#ffc34a', '#d2762a'), 40, .85).move(0, 0, .5), 'fx_arc')
fxbone(m, 'fx_ring'); m.add(sunring(1.10, .18).move(0, 0, .5), 'fx_ring'); m.add(sunring(.82, .06, al=.75).move(0, 0, .5), 'fx_ring')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(16, .48, .036, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- posture
Z = P['shoulder'][2] / U
m.soft.append(dict(bones=TB, w=.35, gain=.5, amp=3.0, phase=0, axis=(0, 0, 1), most=26))


def shield(p, at, yaw=0, lean=0, pole=(.9, .5, -.5)):
    """The grip of the shield at a point; its face looks to yaw (0 = forward), lean tilts its head back."""
    y, l = math.radians(yaw), math.radians(lean)
    up = A(0, 0, 1) * cos(l) + A(sin(y), cos(y), 0) * -sin(l) * -1
    m.hold(p, 1, A(*at) * U, up, (-cos(y), sin(y) * -1 if False else -sin(y), 0), pole)
    return p


def jaw(p, a):
    p['jawc'] = (a, 0, 0); return p


def ready(b=0.0):
    p = m.lean((.0, 0, -.22 + .014 * b), (4, 0, -12), (3 - b, 0, 2), (3 - 1.4 * b, 0, 4), (0, 0, 3), (-4 + b, 0, 5))
    m.feet(p, (.60, -.46, 0, 16, 0), (-.62, .32, 0, -38, 0))
    shield(p, (1.20, -1.15, Z - 1.62), 20, 4)
    m.hold(p, -1, A(-1.45, -.45, Z - 1.72 + .02 * b) * U, (-.18, -.62, .74), (.92, -.35, .1), (-.9, .6, -.4))
    return jaw(p, 3 * b)


READY = ready()
m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(1)}, loop=True, step=3)

ATT, HIT = 66, 31
LOAD = m.lean((-.05, .15, -.38), (0, 0, -34), (-2, 0, -6), (-6, 0, -10), (4, 0, 14), (4, 0, 24))
m.feet(LOAD, (.60, -.56, 0, 14, 0), (-.62, .42, 0, -44, 0)); shield(LOAD, (.90, -1.25, Z - 1.55), 0, 4); m.hold(LOAD, -1, A(-1.25, .65, Z + .85) * U, (-.15, .80, .55), (.92, .2, .1), (-.9, .3, .2)); jaw(LOAD, 6)
STEP = m.lean((.05, -1.05, -.20), (6, 0, 0), (0, 0, 2), (-6, 0, 4), (2, 0, 0), (2, 0, 2))
m.feet(STEP, (.62, -.70, 0, 18, 10), (-.50, -1.35, .34, -14, 10)); shield(STEP, (1.35, -1.75, Z - 1.55), 34, 4); m.hold(STEP, -1, A(-.70, -.95, Z + 1.35) * U, (-.05, .55, .83), (.92, .2, .1), (-.9, .2, .3)); jaw(STEP, 22)
SMASH = m.lean((.0, -2.05, -.78), (30, 0, 20), (12, 0, 6), (12, 0, 10), (-14, 0, -10), (-24, 0, -14))
m.feet(SMASH, (.66, -1.20, .06, 24, 30), (-.44, -2.95, 0, -8, 0)); shield(SMASH, (1.62, -3.05, Z - 1.75), 42, 0); m.hold(SMASH, -1, A(-.15, -4.05, Z - 2.75) * U, (.10, -.92, -.30), (.95, .1, .1), (-.9, .2, .3)); jaw(SMASH, 26)
HELD = m.lean((.0, -2.08, -.86), (32, 0, 22), (12, 0, 6), (12, 0, 11), (-14, 0, -10), (-24, 0, -15))
m.feet(HELD, (.66, -1.20, .06, 24, 30), (-.44, -2.95, 0, -8, 0)); shield(HELD, (1.62, -3.02, Z - 1.85), 42, 0); m.hold(HELD, -1, A(-.15, -4.02, Z - 2.88) * U, (.10, -.92, -.34), (.95, .1, .1), (-.9, .2, .3)); jaw(HELD, 14)
BACK = m.lean((.0, -.90, -.34), (8, 0, 0), (4, 0, 2), (4, 0, 2), (0, 0, 0), (-6, 0, 0))
m.feet(BACK, (.62, -.80, .12, 18, 10), (-.55, -.95, .10, -28, 8)); shield(BACK, (1.10, -1.85, Z - 1.60), 20, 4); m.hold(BACK, -1, A(-1.40, -1.35, Z - 1.60) * U, (-.18, -.62, .74), (.92, -.35, .1), (-.9, .6, -.4)); jaw(BACK, 4)
K = {}
HP = A(0, -4.95 * U, .04)
for i in range(3):
    show(K, f'fx_wave{i}', (HIT + 2 * i, .35, to(HP)), (HIT + 5 + 2 * i, 1.1, to(HP)), (HIT + 13 + 2 * i, (1.6, 1.6, .6), to(HP)), (HIT + 18 + 2 * i, (1.8, 1.8, .03), to(HP)))
AP = A(-.12, -3.3 * U, 1.15)
show(K, 'fx_arc', (HIT - 4, .6, to(AP), (0, 0, 90)), (HIT - 1, 1.0, to(AP), (30, 0, 90)), (HIT + 4, 1.06, to(AP), (48, 0, 90)), (HIT + 9, (1.1, 1.1, .05), to(AP), (52, 0, 90)))
for i in range(2):
    show(K, f'fx_grain{i}', (HIT, .4, to(HP + A(0, 0, .3))), (HIT + 7, 1.5, to(HP + A(0, 0, .75))), (HIT + 16, 1.9, to(HP + A(0, 0, .45))), (HIT + 21, .05, to(HP)))
m.play('attack', ATT, {12: LOAD, 15: LOAD, 23: STEP, HIT: SMASH, HIT + 8: HELD, 52: BACK}, K, step=1, hit=HIT)

DEF, GA, GB = 66, 13, 50
WALL = m.lean((.0, .10, -.72), (12, 0, -8), (6, 0, 0), (5, 0, 0), (-4, 0, 2), (-10, 0, 4))
m.feet(WALL, (.62, -.66, 0, 14, 0), (-.62, .62, 0, -38, 0)); shield(WALL, (.12, -1.62, Z - 2.18), 0, 6, (.9, .3, -.6)); m.hold(WALL, -1, A(-1.35, -.20, Z - 1.95) * U, (-.30, -.30, .85), (.92, -.35, .1), (-.9, .6, -.4)); jaw(WALL, 2)
TAKE = m.lean((.0, .28, -.84), (16, 0, -8), (8, 0, 0), (7, 0, 0), (-6, 0, 2), (-14, 0, 4))
m.feet(TAKE, (.62, -.66, 0, 14, 0), (-.62, .62, 0, -38, 0)); shield(TAKE, (.12, -1.48, Z - 2.18), 0, 10, (.9, .3, -.6)); m.hold(TAKE, -1, A(-1.35, -.10, Z - 2.05) * U, (-.30, -.30, .85), (.92, -.35, .1), (-.9, .6, -.4)); jaw(TAKE, 16)
K = {}
RP = A(0, -1.62 * U - .48, 1.18)
show(K, 'fx_ring', (GA - 1, .3, to(RP)), (GA + 5, 1.0, to(RP)), (28, 1.0, to(RP)), (31, 1.10, to(RP)), (GB - 2, 1.02, to(RP)), (GB + 6, 1.4, to(RP)), (GB + 7, .03, to(RP)))
show(K, 'fx_wave1', (GA - 2, .5, to((0, -.65, .02))), (GA + 4, 1.0, to((0, -.65, .02))), (GA + 12, (1.4, 1.4, .5), to((0, -.65, .02))), (GA + 16, (1.6, 1.6, .03), to((0, -.65, .02))))
m.play('defend', DEF, {GA: WALL, 28: WALL, 31: TAKE, 39: WALL, GB: WALL}, K, step=2, guard=(GA, GB))

SUM = 62
KN = m.lean((.0, .75, -1.40), (8, 0, 0), (6, 0, 0), (6, 0, 0), (0, 0, 0), (2, 0, 0))
m.feet(KN, (.56, -.70, 0, 12, 0), (-.50, 1.45, .14, -14, 56, (-.15, -1, -.4))); shield(KN, (.10, -1.55, Z - 2.62 + .35), 0, 8, (.9, .3, -.4)); m.hold(KN, -1, A(-1.20, -.55, Z - 2.75) * U, (-.10, -.95, -.10), (.95, -.1, .1), (-.9, .6, -.2)); jaw(KN, 0)
ROAR = m.lean((.0, .0, -.12), (-4, 0, -6), (-6, 0, 0), (-8, 0, 0), (-4, 0, 0), (-10, 0, 0))
m.feet(ROAR, (.60, -.46, 0, 16, 0), (-.62, .32, 0, -38, 0)); shield(ROAR, (1.45, -.95, Z - 1.35), 46, 0); m.hold(ROAR, -1, A(-1.75, -.45, Z - .05) * U, (-.35, -.25, .90), (.9, -.35, .1), (-.9, .5, -.2)); jaw(ROAR, 30)
K = {}
show(K, 'fx_wave0', (22, .6, to((0, 0, .02))), (28, 1.5, to((0, 0, .02))), (37, (2.1, 2.1, .5), to((0, 0, .02))), (41, (2.3, 2.3, .03), to((0, 0, .02))))
show(K, 'fx_wave2', (26, .6, to((0, 0, .02))), (33, 1.3, to((0, 0, .02))), (43, (1.8, 1.8, .5), to((0, 0, .02))), (47, (1.9, 1.9, .03), to((0, 0, .02))))
m.play('summon', SUM, {0: KN, 16: KN, 31: ROAR, 44: ROAR}, K, step=2)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=25, yaw=8, pitch=3, zoom=1.12), ao=0 if '--draft' in sys.argv else .5)

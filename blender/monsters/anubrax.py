"""Anubrax, the judge: a jackal god in a long mantle, who weighs a heart against a feather. Few large forms; all the inlay is painted."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Guardian('anubrax', 'Anubrax, Weigher of Hearts', H=3.05, heads=7.3, build='m', deck='Egypt', role='boss', attribute='DARK', type='Beast-Warrior', level=8, atk=2800, defense=2600,
             accent='#ffc63a', range='ranged',
             lore='Every king who raised a pyramid did so in the hope of being overlooked by him. He has never once touched the scales with his thumb, and he remembers each of those who suggested it.')
m.total = 44000
m.hands(left=24, right=150, spread=.5)
U, P, HC, K_ = m.U, m.P, m.HC, m.k


def night(t, v, hollow=.5):
    solid(t, [(0, '#04071c'), (.5, '#0b1540'), (.85, '#142a66'), (1, '#1f4090')], v, hollow, '#1a0a40')
    return t


m.body(night, under=(48, 92))


def cuirass(t):                                                            # rows of gold and lapis scales, and a winged sun on the breast
    k = np.clip((t.wz / m.H - .55) / .28, 0, 1)
    a = np.arctan2(t.wx, -(t.wy - P['chest'][1])); u = a * .20 * K_
    plumage(t, u, t.wz, .100 * K_, 1.3, rows=[GOLDS, BLUES, BLUES], shaft=False)
    t.shade(.35, t.hollow, '#1a0a40')
    for z in (.565, .592):
        ridge(t, t.wz - z * m.H, .030, .010)


m.corselet(cuirass)
m.collar(27)
m.linen(2.95, .46, 44, hem=LAP)
m.tabard(2.75, .74, 7, .46, sign=.135)
m.girdle()

# ---- the mantle: his whole back is one picture
MZ = m.M(A(0, 0, 1.33))[2]; ML = 4.55 * U


def mantle(t):
    d = MZ - t.wz                                                          # way down
    x = t.wx
    q = np.clip(d / ML, 0, 1)
    lapis(t, 1 - q * .9)
    out = t.soft(t.n[:, 1] * .1 + .012)                                     # the outer side
    w = (1.25 * .66 + .85 * q ** .8) * U
    # hem: feathers, then the three bands
    low = t.soft(q * ML - ML * .70)
    plumage(t, x / w * 1.35 * U, -d, .150 * K_, 1.5, low, rows=[BLUES, GREENS, BLUES, REDS])
    ridge(t, d - ML * .70, .034, .010)
    # a column of signs from the winged sun to the feathers, and two plain gold lines beside it
    col = t.soft(d - ML * .335) * t.soft(ML * .675 - d)
    column(t, x, -d, .235 * K_, col, '#ffe9b8', LAP0, 3, .200 * K_)
    for s_ in (1, -1):
        ridge(t, x - s_ * w * .55, .020, .007, t.soft(d - ML * .37) * t.soft(ML * .70 - d))
    # the winged sun
    c = ML * .225
    r = np.hypot(x, d - c)
    ax = np.abs(x)
    wx = ax / (1.05 * U)                                                     # 0 at the disc, 1 at the wing tip
    top = c - .16 * U * np.sin(np.clip(wx, 0, 1) * 2.2) - .05 * U
    ln = (.62 - .32 * wx) * U
    v = d - top
    on = t.soft(np.minimum(v, ln - v)) * t.soft((1 - wx) * .5)
    gold(t, t.soft(np.minimum(v + .015, ln + .015 - v)) * t.soft((1.02 - wx) * .5))
    dd, cc, _, _ = cells(ax, v, .098 * K_, 9)
    f = v / ln
    t1, t2 = np.abs(f - .33) * ln, np.abs(f - .62) * ln
    inlay(t, np.minimum(np.minimum(dd, np.minimum(v, ln - v)), np.minimum(t1, t2)), [REDS, GREENS, BLUES], on, .012, np.where(f < .33, .1, np.where(f < .62, .5, .9)))
    R = .27 * U
    s_ = t.soft(R - r)
    gold(t, s_); inlay(t, R * .84 - r, REDS, s_ * t.soft(R * .86 - r), .016); t.light(.35, smoothstep(r, R * .6, 0) * s_, '#ffd089')
    t.shade(.4, t.hollow, '#1a0a40')
    e = t.soft(q * ML - ML * .982); gold(t, e)
    inn = 1 - out
    t.paint(t.ramp(q, [(0, CARN0), (1, '#a83a1c')]), inn)


m.cape(('#ffffff', '#ffffff'), 4.55, 1.25, .85, 5, None, 133, '#ffffff', 4, off=.13)
m.parts[-1].surface('smooth').brush(mantle)
cp = m.parts[-1]                                                            # it falls clear of the kilt
cp.v[:, 1] += .30 * U * smoothstep((MZ - cp.v[:, 2]) / ML, .05, .6)

# ---- the jackal: long narrow muzzle, high ears, gold paint round the eye
q_ = lambda x, y, z: HC + A(x, y - .02, z + .05) * U
sk = [ball((.36 * U, .44 * U, .37 * U), 30, 20).move(*q_(0, -.08, .08)),
      tube([q_(0, -.20, .03), q_(0, -.52, -.05), q_(0, -.86, -.11), q_(0, -1.14, -.15)], [(.26 * U, .26 * U), (.165 * U, .175 * U), (.115 * U, .115 * U), (.085 * U, .075 * U)], 26, 6),
      tube([q_(0, -.22, -.14), q_(0, -.55, -.19), q_(0, -.98, -.235)], [(.21 * U, .12 * U), (.13 * U, .085 * U), (.07 * U, .05 * U)], 20, 6),
      tube([q_(0, .06, -.9), q_(0, .03, -.45), q_(0, -.03, 0)], [.33 * U, .32 * U, .33 * U], 24, 4)]
for s_ in (1, -1):
    sk.append(tube([q_(s_ * .27, -.16, .27), q_(s_ * .23, -.38, .20), q_(s_ * .12, -.58, .08)], [.05 * U, .075 * U, .03 * U], 12, 5))
    sk.append(ball((.13 * U, .20 * U, .15 * U), 14, 10).move(*q_(s_ * .22, -.22, -.12)))


def jackal(t):
    x, y, z = np.abs(t.wx) / U, (t.wy - HC[1]) / U + .02, (t.wz - HC[2]) / U - .05
    night(t, np.clip(.62 + z * .7 + .12 * t.n[:, 2], 0, 1))
    side = (0 * y, y, z)
    # gold: a line from the brow down the muzzle, the mouth, the eye
    b = t.soft((.028 - np.abs(x - .035 - .10 * smoothstep(y, -.9, -.35))) * U) * (t.n[:, 2] > .15) * t.soft((-.20 - y) * U) * t.soft((y + 1.02) * U)
    gold(t, b); t.raise_(.005, b)
    kohl(t, [(-.60, .05), (-.50, .115), (-.40, .135), (-.28, .10), (-.12, .02)], 'side', .045, side)
    kohl(t, [(-.60, .05), (-.48, .03), (-.38, .03), (-.28, .065), (-.12, .02)], 'side', .045, side)
    l = t.line([(-1.22, -.205), (-1.0, -.185), (-.75, -.165), (-.50, -.165), (-.36, -.12)], .030, 'side', side, soft=.008)
    gold(t, l); t.raise_(-.006, l)
    n = t.soft((-1.13 - y) * U); t.paint(KOHL, n)
    w = t.soft((-.50 - z) * U)
    t.shade(.4, t.hollow, '#1a0a40')


m.add(beast(sk, .034 * U, 6, 6500).brush(jackal), 'head')
m.add(ball((.075 * U, .065 * U, .055 * U), 16, 10).move(*q_(0, -1.215, -.115)).paint(KOHL).use('gem').surface('smooth'), 'head')
for s_ in (1, -1):
    almond(m, q_(s_ * .285, -.42, .075), (s_ * .85, -.52, .10), (0, .10, 1), 'head', .25 * U)
    e = petal(q_(s_ * .23, .05, .30), unit(A(s_ * .20, .06, 1)), unit(A(s_ * .32, -1, .05)), 1.02 * U, .46 * U, 6, bud(20, .75, .62, .40), .05 * U, .42, 22)

    def ear(t):
        k, u = t.z / (1.02 * U), np.abs(t.x) / (.23 * U)
        front = 1 - t.soft(t.y - .05)
        night(t, .45 + .5 * k)
        d = (np.interp(k, [0, .1, .4, .7, 1], [.30, .52, .62, .42, -.05]) - u) * .23 * U
        inlay(t, d, GREENS, front * t.soft(d + .012), .016)
        g = t.soft((k - .86) * U); gold(t, g)
        for q in (.20, .26):
            ridge(t, (k - q) * U, .024, .006, 1 - front)
    m.add(e.paint('#ffffff').use('bone').surface('smooth').brush(ear), 'head')


def cloth(t):                                                              # the royal striped cloth, a gold band on the brow
    nemes(t, t.wz + .06 * U * np.cos(t.a * 2), .100 * K_)
    lo_ = t.band(t.q, .19, .10, .01)
    gold(t, lo_); t.raise_(.008, lo_)
    g = t.soft(.030 * K_ - t.d); gold(t, g); t.raise_(.006, g)
    t.shade(.4, t.hollow, '#1a0a40')


m.wig(cloth, high=.98, wide=1.08, y=.16, lappet=1.72, side=1.18, back=1.40, outer=.98, chin=1.14, inner=.20)

# ---- the scales: a staff in his right hand, a beam that really tips, two bowls that hang true
g_, ax_, pn_ = m.grip[-1]
SL, SG = 2.72 * K_, 1.60 * K_                                              # length of the staff, where he holds it
m.bone('staff', g_, g_ + ax_ * .4, 'hand.R')


_t = math.radians(38)
_x = unit(np.cross(pn_, ax_))
AX = np.array([_x * cos(_t) - pn_ * sin(_t), pn_ * cos(_t) + _x * sin(_t), ax_])    # its own axes: x along the beam, y back, z up; turned, so that no bowl hangs before his face


def onstaff(g):
    g.v = g.v @ AX + g_
    return g


prof = [(0, -SG - .03), (.030, -SG - .02), (.045, -SG + .02), (.030, -SG + .08), (.024, -SG + .14), (.024, -.6), (.024, .2), (.024, SL - SG - .34), (.030, SL - SG - .30), (.075, SL - SG - .10), (.085, SL - SG - .06), (.040, SL - SG - .02), (0, SL - SG)]
st = lathe([(r * K_ * 1.15, z) for r, z in prof], 20, 4, 180)


def staff(t):
    z = t.z
    t.paint(t.ramp((z + SG) / SL, [(0, LAP0), (.6, LAP), (1, LAP2)]))
    top = t.soft(z - (SL - SG - .34)); bot = t.soft(-SG + .16 - z)
    gold(t, np.maximum(top, bot))
    for q in (-1.15, -.25, .30):
        bands(t, z, q * K_, 1, .034, .012)
    a = np.arctan2(t.x, -t.y)                                               # the head opens like a lotus
    d, c, _, _ = cells(a / (2 * np.pi) * 8 * .06, z, .06, 9)
    inlay(t, np.minimum(d, z - (SL - SG - .30)), [GREENS, BLUES], t.soft(z - (SL - SG - .30)) * t.soft(SL - SG - .05 - z), .012, (c % 2 + .5) / 2)


m.add(onstaff(st.paint('#ffffff').use('bone').surface('smooth').brush(staff)), 'staff')
BC, BL = A(0, 0, SL - SG + .05), .47 * K_                                  # middle of the beam, half its length
w_ = lambda p: np.asarray(p, float) @ AX + g_
m.bone('beam', w_(BC), w_(BC + A(0, 0, .3)), 'staff')
bm = tube([BC + A(x * BL, 0, .07 * math.cos(x * 4.2) * K_ - .04) for x in (-1, -.75, -.4, 0, .4, .75, 1)], [(.018 * K_, .018 * K_), (.020 * K_, .024 * K_), (.026 * K_, .032 * K_), (.040 * K_, .050 * K_), (.026 * K_, .032 * K_), (.020 * K_, .024 * K_), (.018 * K_, .018 * K_)], 14, 6, sharp=180)
m.add(onstaff(bm.use('metal').surface('smooth').brush(lambda t: (gold(t), [bands(t, t.z, BL * (1 + q * .55), 1, .022, .010) for q in (-1, 1)]))), 'beam')
R = .155 * K_
disc = lathe([(0, -.03), (R * .86, -.03), (R * .97, -.02), (R, 0), (R * .97, .02), (R * .86, .03), (0, .03)], 40, 1, 180).rot(90, 0, 0)
m.add(onstaff(disc.move(*(BC + A(0, 0, .06 * K_ + R))).use('bone').surface('smooth').brush(lambda t: sun(t, np.hypot(t.x, t.y), R))), 'beam')
PH = .50 * K_                                                              # how far the bowls hang
for s_, nm in ((1, 'panA'), (-1, 'panB')):
    e_ = BC + A(s_ * BL, 0, .07 * math.cos(4.2) * K_ - .04)
    top = w_(e_)
    m.bone(nm, top, top - A(0, 0, .3), 'beam')
    R = .175 * K_
    bowl = lathe([(0, -PH - .065 * K_), (R * .5, -PH - .055 * K_), (R * .86, -PH - .022 * K_), (R, -PH + .012 * K_), (R * .96, -PH + .018 * K_), (R * .80, -PH - .008 * K_), (R * .45, -PH - .034 * K_), (0, -PH - .042 * K_)], 36, 3, 180)

    def dish(t, R=R):
        gold(t)
        a = np.arctan2(t.x, t.y)
        inlay(t, np.minimum(cells(a / (2 * np.pi) * 20 * .06, 0 * a, .06, 9)[0], .030 * K_ - np.abs(np.hypot(t.x, t.y) - R * .78)), [BLUES, GREENS, REDS], t.soft(.03 * K_ - np.abs(np.hypot(t.x, t.y) - R * .78)) * (t.n[:, 2] < 0), .010,
              ((np.floor(a / (2 * np.pi) * 20) % 3) + .5) / 3)
    m.add(bowl.use('metal').surface('smooth').brush(dish).move(*top), nm)
    for i in range(3):
        a = 2 * pi * i / 3 + .5
        m.add(tube([top, top + A(R * .97 * math.cos(a), R * .97 * math.sin(a), -PH + .01)], [.009 * K_, .009 * K_], 6, 1, sharp=180).paint(GOLD1).use('metal').surface('smooth'), nm)
    b0 = top + A(0, 0, -PH - .03 * K_)
    if s_ > 0:                                                             # the heart, as they drew it: a small jar with two handles
        jar = lathe([(0, 0), (.045, .005), (.095, .07), (.105, .13), (.080, .19), (.045, .215), (.050, .245), (.060, .255), (.0, .26)], 28, 3, 180).scale(K_)
        for q in (1, -1):
            jar = jar + tube([(q * .085 * K_, 0, .175 * K_), (q * .135 * K_, 0, .165 * K_), (q * .100 * K_, 0, .110 * K_)], .016 * K_, 8, 4, sharp=180)

        def heart(t):
            t.paint(t.ramp(t.z / K_, [(0, CARN0), (.13, CARN), (.2, CARN2)]))
            g = t.soft(t.z - .205 * K_); gold(t, g); ridge(t, t.z - .165 * K_, .018)
        m.add(jar.use('bone').surface('smooth').brush(heart).move(*b0), nm)
    else:                                                                  # the feather of truth
        f = petal(np.zeros(3), A(.10, 0, 1), FRONT, .50 * K_, .17 * K_, 10, bud(18, .35, .30, .62), .020, .1, 14)

        def plume(t):
            k = t.z / (.5 * K_)
            t.paint(t.ramp(k, [(0, '#ffe9b8'), (.6, '#fffaf0'), (1, '#dff6ff')]))
            t.shade(.25, t.stripes(t.z - np.abs(t.x) * 1.3, .05, .3, soft=.006), '#7a86c0')
            s1 = t.soft(.010 - np.abs(t.x)); gold(t, s1); t.raise_(.005, s1)
            e = t.soft((k - .90) * .5); t.paint(TURQ, e)
        m.add(f.use('bone').surface('smooth').brush(plume).move(*b0), nm)

# ---------------------------------------------------------------- effects: sand that runs along the floor and rises round the rival, a great balance of sunlight
for i in range(4):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.62 + .10 * i, .5, .30 + .06 * i, 40, i).move(0, 0, .5), f'fx_wave{i}')
for i in range(3):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(1.05 - .12 * i, 1.35, 2.3 + .3 * i, .20, 44, phase=2.1 * i).move(0, 0, .5), f'fx_swirl{i}')
fxbone(m, 'fx_scale')                                                      # the balance, drawn in light
C0, C1 = '#fff2c0', '#f2ad3c'


def lightline(P_, r):
    g = cord(np.asarray(P_, float), np.tile(FRONT, (len(P_), 1)), r, .3, False, None, C0, 4, 'fx'); g.col[:, 3] = .92; g.sharp = 180
    return g.move(0, 0, .5)


for s_ in (1, -1):
    m.add(lightline([(s_ * 1.25 * x, 0, .10 * math.cos(x * 4)) for x in np.linspace(0, 1, 12)], .045), 'fx_scale')
    fxbone(m, f'fx_pan{"AB"[s_ < 0]}')
    n = f'fx_pan{"AB"[s_ < 0]}'
    m.add(lightline([(.52 * math.cos(a), 0, -.95 - .26 * math.sin(a)) for a in np.linspace(0, pi, 18)], .040), n)
    m.add(lightline([(.52 * x, 0, -.95) for x in np.linspace(-1, 1, 6)], .032), n)
    for q in (1, -1):
        m.add(lightline([(q * .52 * k, 0, -.95 * k) for k in np.linspace(0, 1, 5)], .020), n)
m.add(sunring(.34, .12).move(0, 0, .5 + .34), 'fx_scale')
fxbone(m, 'fx_ring'); m.add(sunring(1.15, .22).move(0, 0, .5), 'fx_ring'); m.add(sunring(.86, .07, al=.75).move(0, 0, .5), 'fx_ring'); m.add(sunring(.30, .10, al=.8).move(0, 0, .5), 'fx_ring')
for i in range(12):
    a = 2 * pi * i / 12
    m.add(lightline([((.36 + .46 * k) * math.cos(a), 0, (.36 + .46 * k) * math.sin(a)) for k in np.linspace(0, 1, 4)], .018), 'fx_ring')
for i in range(3):
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .55, .038, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- posture
Z = P['shoulder'][2] / U
PC = {}


def scale_live(tilt):
    """The beam tips by tilt(f) degrees; the bowls always hang straight down and swing a little after."""
    def run(a, f):
        W = a.d('staff').to_quaternion()
        ax = W @ Vector(tuple(AX[1]))
        a.turn('beam', Quaternion(ax, math.radians(tilt(f))) @ W)
        for n, s_ in (('panA', 1), ('panB', -1)):
            yaw = Euler((0, 0, 0)).to_quaternion()
            f2 = max(f - 3, 0)
            a.turn(n, Quaternion(Vector((0, 1, 0)), math.radians((tilt(f) - tilt(f2)) * .8)) @ yaw)
    return run


def curve(t):
    x = sorted(t)
    return lambda f: float(pchip(x, [t[k] for k in x], float(f)))


def ready(b=0.0):
    p = m.lean((.06, 0, -.07 + .012 * b), (1, 0, 10), (0 - b, 0, -2), (-2 - 1.2 * b, 0, -4), (0, 0, -2), (5 + b, 0, -4))
    m.feet(p, (.44, -.34, 0, 18, 0), (-.40, .14, 0, -28, 0))
    m.hold(p, -1, A(-2.12, -.62, SG / U + .03) * U, (0, 0, 1), (.10, 1, 0), (-.6, .7, -.8))
    m.place(p, 'arm.L', A(1.12, -1.10, Z - 1.35 + .03 * b) * U, (.9, .6, -.6), quat((-50, 25, 20)))
    return p


READY = ready()
m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(1)}, None, scale_live(lambda f: 5 * math.sin(2 * pi * f / 90)), loop=True, step=3)

ATT, HIT = 84, 46
RAISE = m.lean((.0, .10, -.05), (-4, 0, 4), (-4, 0, 0), (-6, 0, -4), (2, 0, 0), (4, 0, 0))
m.feet(RAISE, (.44, -.34, 0, 18, 0), (-.40, .22, 0, -28, 0))
m.hold(RAISE, -1, A(-1.75, -.95, Z + .55) * U, (0, -.05, 1), (.55, .85, 0), (-.9, .4, -.4)); m.place(RAISE, 'arm.L', A(1.10, -1.35, Z + .30) * U, (.9, .4, -.6), quat((-90, 10, 10)))
JUDGE = m.lean((.0, -.35, -.30), (8, 0, 14), (4, 0, 2), (4, 0, 4), (-2, 0, -4), (-6, 0, -8))
m.feet(JUDGE, (.48, -1.05, 0, 10, 0), (-.44, .32, 0, -34, 0))
m.hold(JUDGE, -1, A(-1.95, -1.15, SG / U + .03) * U, (0, 0, 1), (.55, .85, 0), (-.9, .4, -.4)); m.place(JUDGE, 'arm.L', A(.55, -2.35, Z - .55) * U, (.9, .2, -.6), quat((-78, 0, 6)))
PRESS = m.lean((.0, -.38, -.36), (10, 0, 14), (5, 0, 2), (5, 0, 4), (-3, 0, -4), (-8, 0, -8))
m.feet(PRESS, (.48, -1.05, 0, 10, 0), (-.44, .32, 0, -34, 0))
m.hold(PRESS, -1, A(-1.95, -1.15, SG / U + .03) * U, (0, 0, 1), (.55, .85, 0), (-.9, .4, -.4)); m.place(PRESS, 'arm.L', A(.60, -2.20, Z - 1.35) * U, (.9, .2, -.6), quat((-20, 0, 6)))
K = {}
T_ = A(0, -6.0, 0)
for i in range(4):
    f0 = 22 + 5 * i; y = -1.5 - 1.25 * i
    show(K, f'fx_wave{i}', (f0, (.4, .4, .2), to((0, y, .02))), (f0 + 4, 1.0, to((0, y - .4, .02))), (f0 + 9, (1.25, 1.25, .7), to((0, y - .7, .02))), (f0 + 14, (1.5, 1.5, .03), to((0, y - .8, .02))))
for i in range(3):
    f0 = 34 + 2 * i
    show(K, f'fx_swirl{i}', (f0, (1.2, 1.2, .1), to(T_), (0, 0, 0)), (f0 + 8, (1, 1, 1), to(T_), (0, 0, 70)), (HIT + 8, (1.02, 1.02, .85), to(T_), (0, 0, 130)), (HIT + 17, (1.4, 1.4, .05), to(T_), (0, 0, 190)))
ST = T_ + A(0, .7, 2.65)
show(K, 'fx_scale', (30, .3, to(ST)), (37, 1, to(ST)), (HIT - 2, 1, to(ST), (0, 0, 0)), (HIT, 1, to(ST), (0, 16, 0)), (HIT + 10, 1, to(ST), (0, 14, 0)), (HIT + 17, (1, 1, .05), to(ST), (0, 14, 0)))
for s_, n in ((1, 'fx_panA'), (-1, 'fx_panB')):
    e0 = ST + A(s_ * 1.25, 0, -.065); a_ = math.radians(16)
    e1 = ST + A(s_ * 1.25 * math.cos(a_), 0, -.065 - s_ * 1.25 * math.sin(a_))
    show(K, n, (32, .3, to(e0)), (38, 1, to(e0)), (HIT - 2, 1, to(e0)), (HIT, 1, to(e1)), (HIT + 10, 1, to(e1)), (HIT + 16, .05, to(e1)))
for i in range(3):
    o_ = T_ + A((i - 1) * .5, .5, 1.0 + .3 * i)
    show(K, f'fx_grain{i}', (HIT, .3, to(o_)), (HIT + 7, 1.2 + .2 * i, to(o_ + A(0, .1, .2))), (HIT + 16, 1.5, to(o_ + A(0, .1, -.4))), (HIT + 20, .05, to(o_ - A(0, 0, .7))))
m.play('attack', ATT, {14: RAISE, 22: RAISE, 34: JUDGE, HIT - 2: JUDGE, HIT + 1: PRESS, 62: PRESS}, K, scale_live(curve({0: 0, 14: -8, 30: 6, HIT - 3: -4, HIT + 1: 20, HIT + 6: 15, 62: 16, 76: -3, ATT: 0})), step=2, hit=HIT)

DEF, GA, GB = 66, 14, 48
WARD = m.lean((.0, .15, -.26), (4, 0, 0), (2, 0, 0), (2, 0, 0), (0, 0, 0), (-4, 0, 0))
m.feet(WARD, (.50, -.52, 0, 16, 0), (-.50, .40, 0, -28, 0))
m.hold(WARD, -1, A(-1.05, -1.85, SG / U + .03) * U, (0, 0, 1), (.8, .6, 0), (-.9, .2, -.5)); m.place(WARD, 'arm.L', A(.62, -1.95, Z - .75) * U, (.9, .3, -.5), quat((-85, 0, 0)))
HELD = m.lean((.0, .34, -.38), (7, 0, 0), (4, 0, 0), (4, 0, 0), (-1, 0, 0), (-7, 0, 0))
m.feet(HELD, (.50, -.52, 0, 16, 0), (-.50, .40, 0, -28, 0))
m.hold(HELD, -1, A(-1.05, -1.78, SG / U + .03) * U, (0, .06, 1), (.8, .6, 0), (-.9, .2, -.5)); m.place(HELD, 'arm.L', A(.62, -1.65, Z - .90) * U, (.9, .3, -.5), quat((-85, 0, 0)))
K = {}
RP = A(0, -2.35 * U - .25, 1.55)
show(K, 'fx_ring', (GA - 2, .15, to(RP), (0, 0, 0)), (GA + 6, 1.12, to(RP), (0, 25, 0)), (GB - 2, 1.12, to(RP), (0, 95, 0)), (GB + 7, 1.45, to(RP), (0, 110, 0)), (GB + 8, .02, to(RP)))
show(K, 'fx_wave0', (GA - 4, (.6, .6, .2), to((0, -.4, .02))), (GA + 2, (1.6, 1.6, 1.1), to((0, -.4, .02))), (GA + 9, (2.0, 2.0, .6), to((0, -.4, .02))), (GA + 14, (2.2, 2.2, .03), to((0, -.4, .02))))
m.play('defend', DEF, {GA: WARD, 28: WARD, 31: HELD, 39: WARD, GB: WARD}, K, scale_live(curve({0: 0, GA: 7, 28: 0, 31: -12, 38: 8, 46: -3, 56: 2, DEF: 0})), step=2, guard=(GA, GB))

SUM = 66
DOWN = m.lean((.0, .25, -1.55), (16, 0, 0), (12, 0, 0), (10, 0, 0), (12, 0, 0), (18, 0, 0))
m.feet(DOWN, (.46, -.70, 0, 12, 0), (-.42, 1.10, .14, -14, 56, (-.15, -1, -.4)))
m.hold(DOWN, -1, A(-1.55, -1.15, SG / U + .03) * U, (0, 0, 1), (.30, .95, 0), (-.9, .5, -.2)); m.place(DOWN, 'arm.L', A(.55, -.95, 2.55) * U, (.9, .3, -.2), quat((-10, 0, 0)))
TALL = m.lean((.0, .0, .02), (-3, 0, 4), (-3, 0, 0), (-5, 0, 0), (0, 0, 0), (6, 0, 0))
m.feet(TALL, (.44, -.34, 0, 18, 0), (-.40, .14, 0, -28, 0))
m.hold(TALL, -1, A(-2.12, -.62, SG / U + .03) * U, (0, 0, 1), (.10, 1, 0), (-.6, .7, -.8)); m.place(TALL, 'arm.L', A(1.70, -1.15, Z - .30) * U, (.8, .8, -.5), quat((-80, 30, 40)))
K = {}
for i in range(3):
    show(K, f'fx_swirl{i}', (2 + 3 * i, (1.0, 1.0, .1), to((0, .1, 0)), (0, 0, 0)), (14 + 3 * i, (1.05, 1.05, .8), to((0, .1, 0)), (0, 0, 90)), (30 + 2 * i, (1.25, 1.25, 1.05), to((0, .1, 0)), (0, 0, 190)), (42 + 2 * i, (1.9, 1.9, .05), to((0, .1, 0)), (0, 0, 250)))
show(K, 'fx_wave1', (28, (.8, .8, .2), to((0, 0, .02))), (34, (1.7, 1.7, 1.1), to((0, 0, .02))), (42, (2.3, 2.3, .6), to((0, 0, .02))), (48, (2.6, 2.6, .03), to((0, 0, .02))))
m.play('summon', SUM, {0: DOWN, 16: DOWN, 36: TALL, 48: TALL}, K, scale_live(curve({0: 18, 16: 18, 30: -14, 40: 10, 50: -6, 58: 3, SUM: 0})), step=2)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=16, yaw=-14, pitch=2, zoom=.98), ao=0 if '--draft' in sys.argv else .5)

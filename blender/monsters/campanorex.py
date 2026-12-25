"""Campanorex, the Tower That Took Wing: a tower clock as a dragon. A lit dial in the breast, a bell in the open throat, fans of toothed segments with the moon's phases for wings, clock hands for horns and blades."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('campanorex', 'Campanorex, the Tower That Took Wing', H=4.0, role='ace', attribute='FIRE', type='Machine Dragon', level=8, atk=3000, defense=2500, accent='#ffc45a', range='ranged',
          lore='The city built the tower higher every century so that everyone could see the hour. On the last night of the last one it looked down, struck thirteen, and left.')
BL = {'x': 0}
c.bone('hips', (0, .30, 1.25), (0, .15, 1.75), 'root')
c.bone('body', (0, .15, 1.75), (0, 0, 2.45), 'hips')

# ---------------------------------------------------------------- the tower: a square case of walnut
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
sq = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .42, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .42], 1)
PATH = [(0, .36, .92), (0, .34, 1.02), (0, .30, 1.24), (0, .19, 1.72), (0, .08, 2.25), (0, .04, 2.60)]
RAD = [(.02, .02), (.46, .40), (.70, .56), (.90, .64), (1.05, .70), (1.08, .72)]


def tower(t):
    walnut(t, 'z', figure=(np.where(np.abs(t.n[:, 0]) > np.abs(t.n[:, 1]), t.wy, t.wx), t.wz, 0, 1.2))
    side = smoothstep(np.abs(t.n[:, 0]), .75, .92)
    corner = smoothstep(np.minimum(np.abs(t.n[:, 0]), np.abs(t.n[:, 1])), .34, .46) * t.soft(t.wz - 1.35, .04)
    k = np.floor(t.wz / .20) % 2
    q = corner * np.where(k > 0, 1, .82) * t.soft(.085 - np.abs((t.wz / .20) % 1 - .5) * .20)      # corner stones of brass
    t.paint(t.ramp(t.wz, [(1.3, BRASS_LO), (2.4, BRASS)]), q).raise_(.012, q)
    for z in (1.42, 2.50):
        b = t.band(t.wz, z, .075)
        t.paint(BRASS, b).raise_(.012, b).light(.35, t.band(t.wz, z + .018, .022))
    d = rbox(t.wy - .06, t.wz - 1.98, .74, .66, .30)                        # a painted window on each flank: night, and the sign
    t.paint(t.ramp(t.wz, [(1.6, NIGHT_LO), (2.3, NIGHT_HI)]), t.soft(d) * side)
    t.paint(BRASS, t.soft(.022 - np.abs(d)) * side).raise_(.01, t.soft(.022 - np.abs(d)) * side)
    sign(t, (t.wy - .06), t.wz - 1.96, .50, BRASS_HI, side)


c.add(tube(PATH, RAD, res=8, section=sq, cap='flat').use('bone').surface('smooth').brush(tower), bones=['hips', 'body'], power=4)
DN = unit((0, -.93, .37))


def case(t):
    walnut(t, 'y')
    y = -t.y
    basket(t, np.arctan2(t.x, t.z) * .75, y + .30, .15, t.band(y, -.225, .15, .006), .18)
    for q in (-.13, -.32):
        t.paint(BRASS, t.band(y, q, .035)).raise_(.008, t.band(y, q, .035))


for q, n, r, d in ((A(0, -.95, 1.93), DN, .90, .70), (A(0, .96, 2.02), unit((0, .86, .51)), .74, .62)):
    c.add(board(disc([(0, -.05), (r, -.05), (r * 1.02, -.12), (r * .96, -d), (0, -d)], 48), q, n).use('bone').surface('smooth').brush(case), 'body')
c.dial('d', A(0, -.95, 1.93), DN, .82, lit=True, time=(10, 2), hands=(.52, .82), wide=1.3, rim=.14, deep=.07, beads=36, num=.17, cracks=False, thick=.035)
BN = unit((0, .86, .51))
c.dial('e', A(0, .96, 2.02), BN, .67, lit=True, time=(10, 2), hands=(.52, .82), wide=1.3, rim=.14, deep=.10, num=.17, thick=.035)

# ---------------------------------------------------------------- roof, belfry, bell
def slate(t):
    r = np.maximum(np.abs(t.wx), np.abs(t.wy))
    u = np.where(np.abs(t.n[:, 0]) > np.abs(t.n[:, 1]), t.wy, t.wx)
    h, rim, k = t.scales(u, t.wz * 1.5, .19, 1.0)
    night(t, False)
    on = smoothstep(t.n[:, 2], .1, .3)
    t.shade(.22, k * on).shade(.75, rim * on, '#1a0a40').light(.12, smoothstep(h, .6, .95) * on).raise_(.014, h * on)
    w = np.interp(t.wz, [2.55, 2.63, 2.70, 2.84, 3.0], [1.20, 1.25, 1.08, .66, .36]); d = w * .76                       # hips of the roof and its eaves in brass
    q = np.maximum(t.soft(.10 - np.hypot(np.abs(t.wx) - w * .93, np.abs(t.wy + .02) - d * .93)) * on, t.soft(2.655 - t.wz))
    t.paint(BRASS, q).raise_(.012, q)
    light(t, .9, band=0)


ROOF = [(0, .0, 2.55), (0, .0, 2.63), (0, -.01, 2.70), (0, -.03, 2.84), (0, -.07, 3.00)]
c.add(tube(ROOF, [(1.20, .90), (1.25, .94), (1.08, .80), (.66, .52), (.36, .36)], res=5, section=sq, cap='flat').use('bone').surface('smooth').brush(slate), 'body')
B0, B1 = A(0, -.08, 2.98), A(0, -.36, 3.50)
c.bone('neck1', B0, B1, 'body')
c.bone('head', B1, B1 + A(0, -.6, .1), 'neck1')
c.bone('jaw', (0, -.72, 3.52), (0, -1.45, 3.36), 'head')
c.bone('bell', B1 + A(0, .04, -.06), B1 + A(0, .04, -.45), 'neck1')
ax = unit(B1 - B0)
cage = [tube([B0 + A(x * .30, y * .28, .0), B0 * .5 + B1 * .5 + A(x * .37, y * .35, 0), B1 + A(x * .24, y * .22, 0)], .048, 12, 5) for x in (-1, 1) for y in (-1, 1)]
c.add(join(cage).use('metal').surface('smooth').brush(brass), 'neck1')
g = tube([B0 - ax * .05, B0 + ax * .02, B0 + ax * .07], [.37, .40, .34], section=sq, res=2, cap='flat')
c.add(g.use('metal').surface('smooth').brush(copper), 'neck1')


def bell(t):
    copper(t)
    for q, w in ((.10, .045), (.30, .03)):
        t.paint(BRASS_HI, t.band(t.z, q, w)).raise_(.008, t.band(t.z, q, w))


g = fresh(lathe([(0, .02), (.20, .02), (.255, .0), (.27, .03), (.235, .10), (.195, .20), (.175, .31), (.13, .37), (.04, .40), (0, .41)], 32, 2))
c.add(g.move(*(B1 + A(0, .04, -.50))).use('metal').surface('smooth').brush(bell), 'bell')
c.add(ball(.065, 14, 8).move(*(B1 + A(0, .04, -.53))).use('metal').surface('smooth').brush(steel), 'bell')

# ---------------------------------------------------------------- head
def hide(t):
    night(t)
    u, v = np.arctan2(t.wx, t.wz - 3.45) * .33, t.wy
    r, rim, k = t.scales(u, v, .13, 1.1)
    on = smoothstep(-t.wy, 1.15, .75) * smoothstep(t.wz, 3.44, 3.54)
    t.shade(.8, rim * on, '#1a0a40').light(.22, k * on).light(.12, smoothstep(r, .6, .95) * on).raise_(.012, r * on)
    b = t.soft(.030 - np.abs(t.wz - 3.505 + (t.wy + 1.) * .13))
    t.paint(BRASS, b).raise_(.010, b)
    m = t.soft(.045 - np.hypot(t.wx * 1. - np.sign(t.wx) * .075, (t.wy + 1.63) * .7))
    t.paint('#140a2a', m)


hd = tube([(0, -.16, 3.52), (0, -.42, 3.63), (0, -.76, 3.71), (0, -1.12, 3.64), (0, -1.48, 3.53), (0, -1.70, 3.47)], [(.22, .16), (.30, .24), (.32, .23), (.225, .155), (.175, .115), (.11, .06)], 28, 6)
c.add(hd.use('bone').surface('smooth').brush(hide), 'head')


def chin(t):
    walnut(t, 'y')
    t.paint(BRASS, t.soft(t.n[:, 2] - .55, .1)).paint('#7a1f2e', t.soft(t.n[:, 2] - .7, .05) * t.soft(.13 - np.abs(t.wx)))


jw = tube([(0, -.52, 3.42), (0, -.90, 3.44), (0, -1.28, 3.39), (0, -1.56, 3.35)], [(.20, .10), (.215, .09), (.15, .065), (.07, .035)], 22, 6)
c.add(jw.use('bone').surface('smooth').brush(chin), 'jaw')


def fangs(pts, n, down, big):
    P = spline(pts, 10)
    out = []
    for i in range(n):
        p = P[int((i + .5) / n * (len(P) - 1))]
        l = big * (1.5 if i in (n // 2 - 2, n // 2 + 1) else .85)
        out.append(tube([p, p + A(0, -.01, -down * l * .5), p + A(0, .02, -down * l)], [.034, .024, .002], 8, 2))
    return join(out).use('bone').surface('smooth').brush(lambda t: t.paint(ENAMEL))


c.add(fangs([(.235, -.95, 3.585), (.185, -1.28, 3.515), (.12, -1.60, 3.445), (0, -1.70, 3.43), (-.12, -1.60, 3.445), (-.185, -1.28, 3.515), (-.235, -.95, 3.585)], 12, 1, .13), 'head')
c.add(fangs([(.17, -1.0, 3.46), (.125, -1.32, 3.42), (.05, -1.54, 3.375), (-.05, -1.54, 3.375), (-.125, -1.32, 3.42), (-.17, -1.0, 3.46)], 8, -1, .11), 'jaw')
c.eye((.262, -.935, 3.770), (.80, -.50, .33), .085, pupil=.3)
brow = tube([(.10, -1.16, 3.80), (.24, -1.00, 3.875), (.335, -.78, 3.90), (.36, -.56, 3.93)], [(.03, .03), (.055, .045), (.055, .045), (.01, .01)], 12, 5)
c.add(brow.use('metal').surface('smooth').brush(brass), 'head', mirror=True)
for l, kind, p, d, w, f in ((1.20, 'blade', (.20, -.52, 3.82), (.34, .72, .60), 1.0, (.55, -.5, .67)),):
    f = A(*f); d = unit(d); f = unit(f - d * (f @ d))
    c.add(board(hand(l, kind, .06, w, eye=False), p, f, d), 'head', mirror=True)

# ---------------------------------------------------------------- wings: fans of four enamel blades, each with its toothed rim, its hand and its moon
WN = unit((-.50, -.15, .85))
E1 = unit(A(.85, 0, .50))
HUB = A(1.10, .16, 2.68)
WR, NT = 1.95, 30
STEP = 360 / NT * 2
c.bone('wing.L', HUB, HUB + E1 * .5, 'body')
A_MID = math.radians(28 - 2 * STEP)                                       # one great moon rises over the four blades of a fan
for i in range(4):
    a1 = 28 - i * STEP
    a0 = a1 - STEP
    am = math.radians((a0 + a1) / 2)
    bn = f'blade{i + 1}.L'
    off = WN * (-.045 * i)
    fr = frame(WN, E1)
    d = fr[0] * math.sin(am) + fr[2] * math.cos(am)
    c.bone(bn, HUB + off, HUB + off + d * .5, 'wing.L')
    c.axes[bn] = -WN
    r0, r1, m = .52, WR - .13, 9
    q0, q1 = math.radians(a0 - 3.0), math.radians(a1)
    o = [(r1 * math.sin(q), r1 * math.cos(q)) for q in np.linspace(q0, q1, m)] + [(r0 * math.sin(q), r0 * math.cos(q)) for q in np.linspace(q1, q0, 5)]

    def pane(t, am=am, i=i, q0=q0, q1=q1):
        x, z = t.x, t.z
        r, q = np.hypot(x, z), np.arctan2(x, z)
        t.paint(t.ramp(r, [(.5, NIGHT_LO), (1.1, NIGHT), (1.75, NIGHT_HI)]))
        t.shade(.5, t.soft(.09 - (q - q0) * r, .05), '#2a1060')
        u, v = r * np.sin(q - A_MID), r * np.cos(q - A_MID)
        moon(t, u, v - 1.20, .40, .74)
        for du, dv, ds in ((-.62, 1.42, .11), (.66, 1.36, .13), (-.52, .92, .08), (.46, .80, .07), (.02, .70, .06)):
            star(t, u - du, v - dv, ds)
        t.shade(.7, t.soft(.012 - (q1 - q) * r), '#120a3a')
        t.paint(BRASS, t.soft(.034 - (r - r0))).raise_(.008, t.soft(.034 - (r - r0)))
        light(t, .85, band=0)
    c.add(board(extrude(o, .032, .008).use('bone').surface('smooth').brush(pane), HUB + off, WN, E1), bn, mirror=True)
    g = sector(WR, NT, 0, 2 * STEP / 2 - .1, .10, 1.7).rot(y=a0 + STEP / NT * 0 + 360 / NT / 2)
    c.add(board(g, HUB + off, WN, E1), bn, mirror=True)
    if i == 0:                                                            # only the leading edge is a clock hand, and it ends at the rim
        c.add(board(hand(WR + .06, 'minute', .06, 1.1, eye=False).rot(y=a1), HUB + off + WN * .055, WN, E1), bn, mirror=True)
for q, s in ((1, 'l'), (-1, 'r')):
    m = A(q, 1, 1)
    c.gear(s + '1', (HUB + WN * .10) * m, WN * m, .44, 14, parent='wing.' + s.upper(), up=(0, -1, .4), thick=.13, spokes=7, inlay=STEEL)

# ---------------------------------------------------------------- arms with blades, legs, tail, key
def limb(z0, z1):
    def fn(t):
        walnut(t, 'z', lit=False)
        k = smoothstep(t.z, z0, z0 + .03)
        t.paint(t.ramp(t.n[:, 2], [(-1, BRASS_LO), (.2, BRASS), (1, BRASS_HI)]), k)
        t.paint(COPPER, t.band(t.z, z0, .07)).raise_(.012, t.band(t.z, z0, .07))
        light(t, .68)
    return fn


S, E, W_ = A(.95, -.34, 2.28), A(1.42, -.46, 1.84), A(1.30, -1.06, 1.76)
c.bone('arm1.L', S, E, 'body'); c.bone('arm2.L', E, W_, 'arm1.L'); c.bone('hand.L', W_, W_ + A(0, -.3, 0), 'arm2.L')
c.add(tube([S, (S + E) / 2 + A(.03, 0, .04), E, (E + W_) / 2, W_], [.27, .25, .165, .175, .125], 20, 6).use('bone').surface('smooth').brush(limb(.62, 0)), bones=['arm1.L', 'arm2.L'], power=6, mirror=True)
c.add(ball(.165, 18, 10).move(*W_).use('metal').surface('smooth').brush(copper), 'hand.L', mirror=True)
d = unit((-.12, -.92, -.10)); f = unit(A(.35, 0, .94) - d * (A(.35, 0, .94) @ d))
c.add(board(hand(1.25, 'blade', .075, .95, eye=False), W_, f, d), 'hand.L', mirror=True)

c.leg('leg', (.66, .34, 1.32), (1.02, -.10, .94), (.98, .34, .40), [.42, .42, .26, .19, .16], parent='hips', paint=limb(.80, 0), sides=20, toe=(0, -.3, -.1), power=6)
ank = A(.98, .34, .40)
toes = [tube([ank, ank + A(.06 * s, -.16, -.20), ank + A(.17 * s, -.42, -.27), ank + A(.23 * s, -.62, -.30), ank + A(.27 * s, -.80, -.385)], [.16, .15, .12, .09, .008], 12, 4) for s in (-1.1, 0, 1.1)]
toes.append(tube([ank + A(0, 0, -.05), ank + A(0, .18, -.26), ank + A(0, .36, -.385)], [.10, .075, .008], 10, 4))


def claw(t):
    brass(t)
    t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_LO), (0, STEEL), (1, STEEL_HI)]), t.soft(np.hypot(t.wx - np.sign(t.wx) * .98, t.wy - .34) - (.60 - .33 * (t.wy > .34))))


c.add(join(toes).use('metal').surface('smooth').brush(claw), 'leg3.L', mirror=True)
TAIL = [(0, .56, 1.20), (.06, 1.0, .98), (.24, 1.42, .74), (.56, 1.76, .56), (.98, 1.92, .52), (1.40, 1.84, .62)]
tl = c.chain('tail', TAIL, 'hips')


def tailp(t):
    walnut(t, 'z')
    v = (t.z / .30) % 1
    b = t.soft(.045 - np.abs(v - .5) * .30)
    t.paint(BRASS, b).raise_(.012, b).light(.3, t.soft(.014 - np.abs(v - .45) * .30))
    t.shade(.5, t.soft(.02 - np.abs(np.abs(v - .5) * .30 - .055)), '#5a1f24')


c.add(tube([(0, .34, 1.26)] + TAIL, [.46, .39, .32, .255, .20, .155, .115], 20, 7).use('bone').surface('smooth').brush(tailp), bones=tl, power=5)
d = unit((.90, -.30, .32)); f = unit(A(-.2, .1, 1) - d * (A(-.2, .1, 1) @ d))
c.add(board(hand(1.0, 'hour', .075, 1.25, eye=False), A(1.44, 1.83, .63), f, d), tl[-1])
c.key('key', (.42, .80, 1.42), (.35, 1, .10), .58, parent='hips', long=1.4)

# ---------------------------------------------------------------- light
for i in range(3):
    c.fx_ring(f'fx_toll{i}', (0, 0, 0), (0, -1, 0), .62, .13, marks=12 if i == 1 else 0)
c.fx_ring('fx_hit', (0, -6.2, 1.5), (0, -1, 0), 1.25, .2)
c.fx_sparks('fx_spark', (0, -6.2, 1.5), 1.6, 10, .15)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 2.2, .22, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -2.2, 1.7), (0, -1, 0), 1.7, .2)
c.ready()

# ================================================================ movement
def wings(flap=0, fold=0., lead=0, sweep=0):
    """flap: degrees up; fold 0..1: the fan closes on its last blade; lead: turns the fan in its own plane; sweep: brings it to the front."""
    out = both('wing', 0, -flap, -sweep)
    for i in range(4):
        out.update(both(f'blade{i + 1}', *about(-WN, lead - fold * STEP * (3 - i) * .93)))
    return out


def pose(x=0, y=0, z=0, ry=0, rz=0, hz=0, chest=0, neck=0, head=0, turn=0, jaw=0, **w):
    return {'hips': dict(loc=(0, y, z), rot=(x, ry, rz)), 'body': (chest, 0, 0), 'neck1': (neck, 0, turn * .5), 'head': (head, 0, turn * .5), 'jaw': (jaw, 0, 0), **wings(**w)}


arms = lambda x=0, y=0, z=0, e=0: {**both('arm1', x, y, z), **both('arm2', e, 0, 0)}
HM = ['d_m', 'e_m']
hubs = lambda k, e=3: merge(c.train(['l1'], k, e), c.train(['r1'], {f: -v for f, v in k.items()}, e))
swing = lambda L, n, a: {f: {'bell': (a * math.sin(2 * math.pi * n * f / L), 0, 0)} for f in range(0, L + 1, max(2, L // (n * 8)))}
wag = lambda *r: {f: {b: (x, 0, z * (.6 + .15 * i)) for i, b in enumerate(tl)} for f, x, z in r}

c.play('idle', 120, *[c.ticks(b, 120, 6, 60, back=5) for b in HM], hubs({0: 0, 120: 6}, 5), swing(120, 2, 9), wag((0, 0, 0), (34, 1, 5), (88, -1, -5), (120, 0, 0)),
       {0: pose(), 32: pose(z=-.035, chest=1.5, neck=2, turn=9, flap=5, lead=2), 62: pose(z=0, chest=-1, neck=-2, turn=2, flap=-1), 92: pose(z=-.035, chest=1.5, neck=1, turn=-9, flap=5, lead=2), 120: pose()},
       {0: arms(), 60: arms(4, 3, 0, -4), 120: arms()}, loop=True)

H, L = 46, 90
K = {}
for i in range(3):                                                        # three strokes of the bell run out as rings, the last one full of marks
    f0 = 31 + 3 * i
    S0, S1 = A(0, -2.1, 3.0), A(0, -6.2, 1.5)
    n = 13 - i
    k = {}
    for j in range(5):
        u = j / 4
        k[f0 + round(n * u)] = {f'fx_toll{i}': dict(loc=tuple(S0 + (S1 - S0) * u), scale=.45 + 1.05 * u)}
    k[f0 - 1] = {f'fx_toll{i}': dict(loc=tuple(S0), scale=HIDDEN)}
    k[f0 + n + 3] = {f'fx_toll{i}': dict(loc=tuple(S1 + A(0, -.3, 0)), scale=HIDDEN)}
    K = merge(K, k)
c.play('attack', L, *[c.run(b, {0: 0, 8: -30, 32: 1080, 60: 1080, L: 1080}, 2) for b in HM], hubs({0: 0, 24: -4, 34: 8, 60: 14, L: 14}, 2), K,
       {0: {'bell': (0, 0, 0)}, 14: {'bell': (26, 0, 0)}, 24: {'bell': (-30, 0, 0)}, 32: {'bell': (38, 0, 0)}, 39: {'bell': (-36, 0, 0)}, 46: {'bell': (30, 0, 0)}, 55: {'bell': (-22, 0, 0)}, 66: {'bell': (14, 0, 0)}, 78: {'bell': (-7, 0, 0)}, L: {'bell': (0, 0, 0)}},
       {0: pose(), 14: pose(x=-5, y=.14, z=-.12, chest=-6, neck=-12, head=4, flap=12, lead=6), 26: pose(x=-8, y=.22, z=-.16, chest=-9, neck=-20, head=0, jaw=6, flap=20, lead=10, sweep=-8), 32: pose(x=5, y=-.30, z=-.10, chest=7, neck=12, head=6, jaw=36, flap=-16, lead=-6, sweep=10),
        H + 2: pose(x=6, y=-.36, z=-.12, chest=7, neck=10, head=4, jaw=34, flap=-12, lead=-5, sweep=10), 62: pose(x=1, y=-.10, z=-.05, chest=0, neck=0, jaw=4, flap=4), L: pose()},
       {0: arms(), 26: arms(-14, -16, 10, -20), 32: arms(18, 10, -14, 14), 50: arms(16, 8, -12, 12), L: arms()}, wag((0, 0, 0), (26, -5, 10), (36, 5, -10), (62, 0, 5), (L, 0, 0)),
       c.show('fx_hit', (H - 1, .3), (H + 7, 1.25), (H + 14, 1.5), (H + 19, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.2), (H + 16, .5)), hit=H)

c.play('defend', 70, *[c.run(b, {0: 0, 12: -45, 50: -45, 70: 0}) for b in HM], hubs({0: 0, 14: 3, 50: 3, 70: 0}, 4), {0: {'bell': (0, 0, 0)}, 14: {'bell': (10, 0, 0)}, 26: {'bell': (0, 0, 0)}, 70: {'bell': (0, 0, 0)}},
       {0: pose(), 13: pose(x=8, y=.10, z=-.30, chest=8, neck=14, head=10, flap=2, lead=-6, sweep=66), 18: pose(x=7, y=.10, z=-.27, chest=7, neck=12, head=8, flap=0, lead=-5, sweep=62), 50: pose(x=7, y=.10, z=-.28, chest=7, neck=12, head=8, flap=0, lead=-5, sweep=62), 60: pose(z=.02, chest=-2, flap=8), 70: pose()},
       {0: arms(), 14: arms(-20, 8, -30, -26), 50: arms(-20, 8, -30, -26), 70: arms()}, wag((0, 0, 0), (16, 2, 14), (50, 2, 14), (70, 0, 0)),
       c.show('fx_wall', (12, .2), (18, 1.1), (21, 1.), (50, 1.), (56, .1)), guard=(16, 50))

L = 100
low = dict(x=6, y=.05, z=-.42, chest=8, neck=22, head=20, flap=-34, fold=1., sweep=-28)
c.play('summon', L, c.run('key', {0: 0, 6: 0, 15: 180, 18: 180, 27: 360, 30: 360, 39: 540, L: 540}), *[c.run(b, {0: -330, 38: -330, 56: 0, L: 0}, 2) for b in HM], hubs({0: -14, 30: -14, 66: 0, L: 0}, 3),
       {0: {'bell': (0, 0, 0)}, 52: {'bell': (0, 0, 0)}, 58: {'bell': (34, 0, 0)}, 66: {'bell': (-32, 0, 0)}, 74: {'bell': (24, 0, 0)}, 83: {'bell': (-12, 0, 0)}, L: {'bell': (0, 0, 0)}},
       {0: pose(**low), 6: pose(**low), 15: pose(**{**low, 'z': -.39}), 18: pose(**low), 27: pose(**{**low, 'z': -.38}), 30: pose(**low), 39: pose(**{**low, 'z': -.36}), 44: pose(**{**low, 'z': -.44}), 57: pose(x=-5, y=.05, z=.04, chest=-7, neck=-16, head=-14, jaw=34, flap=22, fold=0, lead=8), 72: pose(x=-4, y=.05, z=.0, chest=-6, neck=-14, head=-12, jaw=30, flap=14, fold=0, lead=5), 86: pose(z=-.05, chest=1, jaw=2, flap=-2), L: pose()},
       {0: arms(-18, 26, -10, -30), 44: arms(-18, 26, -10, -30), 57: arms(8, -18, 14, 6), 74: arms(6, -14, 12, 4), L: arms()}, wag((0, 0, 14), (44, 0, 14), (58, -4, -6), (76, 2, 4), (L, 0, 0)),
       c.show('fx_floor', (56, .3), (70, 1.3), (80, 1.6), (86, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=64, yaw=34, pitch=8, zoom=1.2))

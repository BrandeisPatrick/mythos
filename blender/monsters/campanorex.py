"""Campanorex, the Tower That Took Wing: a tower clock as a dragon. A lit dial in the breast, a bell in the open throat, fans of toothed segments with the moon's phases for wings, clock hands for horns and blades."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('campanorex', 'Campanorex, the Tower That Took Wing', H=4.6, role='ace', attribute='FIRE', type='Machine Dragon', level=8, atk=3000, defense=2500, accent='#ffc45a', range='ranged',
          lore='The city built the tower higher every century so that everyone could see the hour. On the last night of the last one it looked down, struck thirteen, and left.')
c.bone('hips', (0, .36, 1.60), (0, .22, 2.10), 'root')
c.bone('body', (0, .22, 2.10), (0, -.04, 2.85), 'hips')

# ---------------------------------------------------------------- the tower: a square case, broad above, narrow at the waist
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
sq = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .42, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .42], 1)
PATH = [(0, .48, 1.28), (0, .46, 1.36), (0, .40, 1.58), (0, .30, 1.86), (0, .12, 2.26), (0, -.02, 2.66), (0, -.04, 2.96)]
RAD = [(.02, .02), (.26, .25), (.40, .36), (.44, .38), (.76, .54), (1.06, .66), (1.10, .66)]


def tower(t):
    walnut(t, 'z', figure=(np.where(np.abs(t.n[:, 0]) > np.abs(t.n[:, 1]), t.wy, t.wx), t.wz, 0, 1.5))
    side = smoothstep(np.abs(t.n[:, 0]), .75, .92)
    corner = smoothstep(np.minimum(np.abs(t.n[:, 0]), np.abs(t.n[:, 1])), .34, .46) * t.soft(t.wz - 1.95, .04)
    k = np.floor(t.wz / .22) % 2
    q = corner * np.where(k > 0, 1, .82) * t.soft(.093 - np.abs((t.wz / .22) % 1 - .5) * .22)      # corner stones of brass
    t.paint(t.ramp(t.wz, [(1.9, BRASS_LO), (2.8, BRASS)]), q).raise_(.012, q)
    v = (t.wz - 1.36) / .145                                               # belly plates in one row, like the steps of a stair
    f = smoothstep(-t.n[:, 1], .55, .8) * t.soft(1.98 - t.wz) * t.soft(t.wz - 1.36) * t.soft(.40 - np.abs(t.wx))
    t.paint(t.ramp(v % 1, [(0, BRASS_LO), (.3, BRASS), (1, BRASS_HI)]), f).raise_(.02, f * (v % 1)).shade(.7, f * t.soft((.12 - v % 1) * .145), '#4a1426')
    b = t.band(t.wz, 2.84, .08)
    t.paint(BRASS, b).raise_(.012, b).light(.35, t.band(t.wz, 2.858, .022))
    d = rbox(t.wy + .02, t.wz - 2.42, .70, .62, .30)                        # a painted window on each flank: night, and the sign
    t.paint(t.ramp(t.wz, [(2.1, NIGHT_LO), (2.7, NIGHT_HI)]), t.soft(d) * side)
    t.paint(BRASS, t.soft(.022 - np.abs(d)) * side).raise_(.01, t.soft(.022 - np.abs(d)) * side)
    sign(t, (t.wy + .02), t.wz - 2.41, .44, BRASS_HI, side)


c.add(tube(PATH, RAD, res=8, section=sq, cap='flat').use('bone').surface('smooth').brush(tower), bones=['hips', 'body'], power=4)
DN = unit((0, -.94, .34))


def case(t):
    walnut(t, 'y')
    y = -t.y
    for q in (-.13, -.30):
        t.paint(BRASS, t.band(y, q, .035)).raise_(.008, t.band(y, q, .035))


for q, n, r, d in ((A(0, -.80, 2.49), DN, .67, .50), (A(0, .70, 2.56), unit((0, .82, .57)), .58, .52)):
    c.add(board(disc([(0, -.05), (r, -.05), (r * 1.02, -.12), (r * .96, -d), (0, -d)], 48), q, n).use('bone').surface('smooth').brush(case), 'body')
c.dial('d', A(0, -.80, 2.49), DN, .61, lit=True, time=(10, 2), hands=(.52, .82), wide=1.5, rim=.14, deep=.07, beads=36, num=.17, cracks=False, thick=.035)
c.dial('e', A(0, .70, 2.56), unit((0, .82, .57)), .52, lit=True, time=(10, 2), hands=(.52, .82), wide=1.5, rim=.14, deep=.10, num=.17, cracks=False, thick=.035)

# ---------------------------------------------------------------- roof with two spires for shoulders, belfry, bell
def slate(t):
    u = np.where(np.abs(t.n[:, 0]) > np.abs(t.n[:, 1]), t.wy, t.wx)
    h, rim, k = t.scales(u, t.wz * 1.5, .19, 1.0)
    night(t, False)
    on = smoothstep(t.n[:, 2], .1, .3)
    t.shade(.22, k * on).shade(.75, rim * on, '#1a0a40').light(.12, smoothstep(h, .6, .95) * on).raise_(.014, h * on)
    w = np.interp(t.wz, [2.91, 2.99, 3.06, 3.20, 3.36], [1.20, 1.25, 1.08, .66, .36]); d = w * .76
    q = np.maximum(t.soft(.10 - np.hypot(np.abs(t.wx) - w * .93, np.abs(t.wy + .02) - d * .93)) * on, t.soft(3.015 - t.wz))
    t.paint(BRASS, q).raise_(.012, q)
    light(t, .9, band=0)


ROOF = [(0, -.02, 2.91), (0, -.02, 2.99), (0, -.03, 3.06), (0, -.05, 3.20), (0, -.10, 3.36)]
c.add(tube(ROOF, [(1.20, .90), (1.25, .94), (1.08, .80), (.66, .52), (.36, .36)], res=5, section=sq, cap='flat').use('bone').surface('smooth').brush(slate), 'body')


def spire(t):
    h, rim, k = t.scales(t.around(), -t.z, .13, 1.1)
    night(t, False)
    on = t.soft(t.z - .10) * t.soft(.86 - t.z)
    t.shade(.7, rim * on, '#1a0a40').light(.12, k * on).raise_(.012, h * on)
    for z, w in ((.05, .09), (.90, .05)):
        t.paint(BRASS, t.band(t.z, z, w)).raise_(.010, t.band(t.z, z, w))
    t.paint(BRASS_HI, t.soft(t.z - .92))
    light(t, .9, band=0)


g = fresh(lathe([(0, -.05), (.235, -.05), (.255, .0), (.215, .10), (.13, .42), (.065, .78), (.055, .90), (.03, 1.0), (0, 1.25)], 18, 3, 60))
c.add(g.aim((1.02, -.10, 3.00), unit((.46, .42, .80))).use('bone').surface('smooth').brush(spire), 'body', mirror=True)
B0, B1 = A(0, -.10, 3.34), A(0, -.36, 3.92)
c.bone('neck1', B0, B1, 'body')
H0 = A(0, -1.10, 4.66)
c.bone('neck2', B1, H0 + A(0, .22, -.05), 'neck1')
c.bone('head', H0 + A(0, .22, -.05), H0 + A(0, -.6, -.1), 'neck2')
c.bone('jaw', H0 + A(0, .04, -.14), H0 + A(0, -.7, -.28), 'head')
c.bone('bell', B1 + A(0, .06, -.06), B1 + A(0, .06, -.45), 'neck1')
ax = unit(B1 - B0)
cage = [tube([B0 + A(x * .31, y * .29, .0), B0 * .5 + B1 * .5 + A(x * .40, y * .37, 0), B1 + A(x * .24, y * .22, 0)], .050, 12, 5) for x in (-1, 1) for y in (-1, 1)]
c.add(join(cage).use('metal').surface('smooth').brush(brass), 'neck1')
g = tube([B0 - ax * .05, B0 + ax * .02, B0 + ax * .07], [.38, .41, .35], section=sq, res=2, cap='flat')
c.add(g.use('metal').surface('smooth').brush(copper), 'neck1')


def bell(t):
    copper(t)
    for q, w in ((.10, .045), (.30, .03)):
        t.paint(BRASS_HI, t.band(t.z, q, w)).raise_(.008, t.band(t.z, q, w))


g = fresh(lathe([(0, .02), (.20, .02), (.265, .0), (.28, .03), (.245, .10), (.20, .20), (.18, .31), (.13, .37), (.04, .40), (0, .41)], 32, 2))
c.add(g.move(*(B1 + A(0, .06, -.50))).use('metal').surface('smooth').brush(bell), 'bell')
c.add(ball(.075, 14, 8).move(*(B1 + A(0, .06, -.53))).use('metal').surface('smooth').brush(steel), 'bell')

# ---------------------------------------------------------------- neck and head: a wedge with horns
def scaled(t):
    night(t)
    r, rim, k = t.scales(t.around(), -t.z, .15, 1.1)
    f = smoothstep(-t.n[:, 1] * .8 - t.n[:, 2] * .5, .45, .62)              # the throat in plates of brass
    t.shade(.8, rim * (1 - f), '#1a0a40').light(.16, k * (1 - f)).raise_(.012, r * (1 - f))
    v = (t.z / .115) % 1
    t.paint(t.ramp(v, [(0, BRASS_LO), (.35, BRASS), (1, BRASS_HI)]), f).raise_(.015, v * f)


NK = [B1 - ax * .10, B1 + ax * .06, B1 + A(0, -.10, .34), H0 + A(0, .36, -.06), H0 + A(0, .10, -.02)]
c.add(tube(NK, [.24, .30, .245, .225, .24], 24, 6).use('bone').surface('smooth').brush(scaled), bones=['neck1', 'neck2', 'head'], power=6)
for l, q, d in ((.74, B1 + A(0, .06, .28), (0, .90, .42)), (.72, H0 + A(0, .30, .14), (0, .84, .54))):       # a crest of three blades down the nape
    d = unit(d)
    c.add(board(hand(l, 'blade', .05, 1.1, eye=False), q - d * .06, (1, 0, 0), d), 'neck2')


def hide(t):
    night(t)
    x, y, z = t.wx, t.wy - H0[1], t.wz - H0[2]
    r, rim, k = t.scales(np.arctan2(x, z + .28) * .36, t.wy, .14, 1.1)
    on = smoothstep(y, -.42, -.18) * smoothstep(z, -.05, .04)
    t.shade(.8, rim * on, '#1a0a40').light(.14, k * on).raise_(.012, r * on)
    mid = -.10 + y * .16
    b = t.soft(.026 - np.abs(z - mid + .045))                              # the trim along the jaw
    t.paint(BRASS, b).raise_(.010, b)
    t.paint('#1c0a1e', t.soft(mid - .07 - z))                             # the roof of the mouth is dark
    m = t.soft(.030 - np.hypot((np.abs(x) - .065) * 1.1, (y + .98) * .5))
    t.paint('#0c0620', m).raise_(-.012, m)
    q = np.abs(x) - (.040 + .05 * smoothstep(y, -.9, -.2))
    t.paint(BRASS, t.soft(.012 - np.abs(q)) * smoothstep(z, -.05, .02) * smoothstep(-y, .05, .15))


hd = tube([H0 + A(0, .24, -.06), H0 + A(0, .02, .0), H0 + A(0, -.34, -.03), H0 + A(0, -.72, -.10), H0 + A(0, -1.02, -.16), H0 + A(0, -1.12, -.19)], [(.24, .21), (.32, .235), (.25, .175), (.185, .125), (.12, .085), (.05, .04)], 30, 6)
c.add(hd.use('bone').surface('smooth').brush(hide), 'head')


def chin(t):
    walnut(t, 'y')
    t.paint('#1c0a1e', t.soft(t.n[:, 2] - .45, .06))
    b = t.band(t.n[:, 2], .30, .22)
    t.paint(BRASS, b * .9)


jw = tube([H0 + A(0, .04, -.19), H0 + A(0, -.34, -.235), H0 + A(0, -.72, -.265), H0 + A(0, -.98, -.285)], [(.235, .10), (.205, .085), (.15, .065), (.06, .03)], 24, 6)
c.add(jw.use('bone').surface('smooth').brush(chin), 'jaw')
UP_ = [H0 + A(.225, -.36, -.145), H0 + A(.185, -.64, -.185), H0 + A(.135, -.90, -.22), H0 + A(.055, -1.06, -.24)]
c.fangs(UP_, [.08, .11, .15, .11, .20, .12], 'head', mirror=True)
c.fangs([H0 + A(.165, -.46, -.20), H0 + A(.13, -.72, -.215), H0 + A(.06, -.92, -.235)], [.07, .10, .15], 'jaw', down=-1., mirror=True)
c.eye(H0 + A(.232, -.27, .045), (.80, -.46, .38), .058, slant=17)
bw = tube([H0 + A(.085, -.66, .055), H0 + A(.20, -.42, .125), H0 + A(.30, -.16, .155), H0 + A(.36, .16, .20), H0 + A(.40, .44, .30)], [(.030, .030), (.062, .040), (.070, .044), (.050, .036), (.004, .004)], 12, 6)
c.add(bw.use('metal').surface('smooth').brush(brass), 'head', mirror=True)
c.gem(H0 + A(0, -.30, .165), (0, -.45, .89), .20, 'head', up=(0, -1, 0))
c.add(horn([H0 + A(.17, .02, .13), H0 + A(.27, .26, .30), H0 + A(.40, .62, .48), H0 + A(.50, 1.02, .78), H0 + A(.50, 1.34, 1.24)], .125), 'head', mirror=True)
c.add(horn([H0 + A(.26, -.02, -.06), H0 + A(.42, .22, -.10), H0 + A(.58, .50, -.06), H0 + A(.66, .82, .10)], .085, rings=(.12,)), 'head', mirror=True)

# ---------------------------------------------------------------- wings: fans of four enamel blades, each with its toothed rim and its hand; one great moon over all four
WN = unit((-.55, -.17, .82))
E1 = unit(A(.82, 0, .55))
HUB = A(1.02, .30, 3.04)
STEP = 25.
A0 = 34
c.bone('wing.L', HUB, HUB + E1 * .5, 'body')
A_MID = math.radians(A0 - 2 * STEP)
RR = [2.95, 2.80, 2.45, 2.0]
for i in range(4):
    a1 = A0 - i * STEP
    a0 = a1 - STEP
    am = math.radians((a0 + a1) / 2)
    bn = f'blade{i + 1}.L'
    off = WN * (-.05 * i)
    fr = frame(WN, E1)
    d = fr[0] * math.sin(am) + fr[2] * math.cos(am)
    c.bone(bn, HUB + off, HUB + off + d * .5, 'wing.L')
    c.axes[bn] = -WN
    WR = RR[i] * .84
    r0, r1, m = .52, WR - .13, 9
    q0, q1 = math.radians(a0 - 3.0), math.radians(a1)
    o = [(r1 * math.sin(q), r1 * math.cos(q)) for q in np.linspace(q0, q1, m)] + [(r0 * math.sin(q), r0 * math.cos(q)) for q in np.linspace(q1, q0, 5)]

    def pane(t, i=i, q0=q0, q1=q1, r1=r1):
        x, z = t.x, t.z
        r, q = np.hypot(x, z), np.arctan2(x, z)
        t.paint(t.ramp(r, [(.5, NIGHT_LO), (1.3, NIGHT), (2.3, NIGHT_HI)]))
        t.shade(.55, t.soft(.12 - (q - q0) * r, .06), '#2a1060')
        u, v = r * np.sin(q - A_MID), r * np.cos(q - A_MID)
        moon(t, u, v - 1.42, .46, .74)
        for du, dv, ds in ((-.80, 1.62, .13), (.80, 1.92, .16), (-.55, 1.02, .09), (.62, 1.20, .10), (.05, .80, .08), (.15, 2.10, .10)):
            star(t, u - du, v - dv, ds)
        t.shade(.75, t.soft(.014 - (q1 - q) * r), '#120a3a')
        t.paint(BRASS, t.soft(.036 - (r - r0))).raise_(.008, t.soft(.036 - (r - r0)))
        light(t, .85, band=0)
    c.add(board(extrude(o, .034, .008).use('bone').surface('smooth').brush(pane), HUB + off, WN, E1), bn, mirror=True)
    NT = 43                                                               # three teeth to a blade, without a gap from one to the next
    g = sector(WR, NT, 0, 2 * 360 / NT + .1, .11, 1.9).rot(y=(a0 + a1) / 2 - 360 / NT)
    c.add(board(g, HUB + off, WN, E1), bn, mirror=True)
    if i == 0:                                                            # the leading edge is a clock hand, the others are ribs that end in a claw
        c.add(board(hand(RR[i] + .1, 'minute', .07, 1.2, eye=False).rot(y=a1), HUB + off + WN * .055, WN, E1), bn, mirror=True)
    else:
        rib = tube([(0, 0, .3), (0, 0, RR[i] * .5), (0, 0, RR[i] * .86), (.03, 0, RR[i] * 1.03)], [(.030, .026), (.040, .032), (.052, .036), (.003, .003)], 10, 4)
        c.add(board(rib.rot(y=a1 - .6), HUB + off + WN * .035, WN, E1).use('metal').surface('smooth').brush(steel), bn, mirror=True)
for q, s in ((1, 'l'), (-1, 'r')):
    m = A(q, 1, 1)
    c.gear(s + '1', (HUB + WN * .12) * m, WN * m, .48, 14, parent='wing.' + s.upper(), up=(0, -1, .4), thick=.15, spokes=7, inlay=STEEL)

# ---------------------------------------------------------------- arms with claws and blades, legs, tail, key
def limb(z0, z1):
    def fn(t):
        walnut(t, 'z', lit=False)
        k = smoothstep(t.z, z0, z0 + .03)
        t.paint(t.ramp(t.n[:, 2], [(-1, BRASS_LO), (.2, BRASS), (1, BRASS_HI)]), k)
        t.paint(COPPER, t.band(t.z, z0, .07)).raise_(.012, t.band(t.z, z0, .07))
        light(t, .68)
    return fn


def talon(t):
    brass(t)
    t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_LO), (0, STEEL), (1, STEEL_HI)]), t.soft(t.z - .19))


S, E, W_ = A(.98, -.30, 2.62), A(1.58, -.34, 2.12), A(1.52, -.98, 1.98)
c.bone('arm1.L', S, E, 'body'); c.bone('arm2.L', E, W_, 'arm1.L'); c.bone('hand.L', W_, W_ + A(0, -.3, 0), 'arm2.L')
c.add(tube([S, (S + E) / 2 + A(.03, 0, .04), E, (E + W_) / 2, W_], [.27, .25, .16, .185, .12], 20, 6).use('bone').surface('smooth').brush(limb(.72, 0)), bones=['arm1.L', 'arm2.L'], power=6, mirror=True)
cl = [tube([W_ + A(.02 * k, .02, 0), W_ + A(.09 * k, -.17, .05 - .02 * abs(k)), W_ + A(.15 * k, -.36, -.02), W_ + A(.17 * k, -.52, -.20)], [.10, .078, .056, .004], 12, 4) for k in (-1, 0, 1)]
cl.append(tube([W_ + A(-.03, .0, -.04), W_ + A(-.17, -.10, -.12), W_ + A(-.19, -.24, -.24), W_ + A(-.13, -.33, -.36)], [.09, .07, .05, .004], 12, 4))
c.add(join(cl).use('metal').surface('smooth').brush(talon), 'hand.L', mirror=True)
d = unit((.40, .80, .46)); f = unit(A(1, -.3, 0) - d * (A(1, -.3, 0) @ d))
c.add(board(hand(1.05, 'blade', .07, 1.0, eye=False), E * .55 + W_ * .45 + A(.12, .02, .04), f, d), 'arm2.L', mirror=True)
c.armour(A(1.28, -.42, 2.66), unit((.72, -.42, .55)), .66, .74, 'arm1.L', up=(-.4, 0, 1), bulge=.24)

HIP = 1.62
c.leg('leg', (.58, .38, HIP), (1.02, -.10, 1.16), (.98, .36, .50), [.42, .41, .23, .175, .15], parent='hips', paint=limb(.86, 0), sides=20, toe=(0, -.3, -.1), power=6)
ank = A(.98, .36, .50)
toes = [tube([ank, ank + A(.06 * s, -.16, -.22), ank + A(.18 * s, -.46, -.31), ank + A(.26 * s, -.70, -.35), ank + A(.30 * s, -.94, -.445)], [.16, .15, .125, .095, .006], 12, 4) for s in (-1.1, 0, 1.1)]
toes.append(tube([ank + A(0, 0, -.05), ank + A(0, .20, -.30), ank + A(0, .44, -.445)], [.12, .09, .006], 10, 4))


def claw(t):
    brass(t)
    t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_LO), (0, STEEL), (1, STEEL_HI)]), t.soft(np.hypot(t.wx - np.sign(t.wx) * .98, t.wy - .36) - (.66 - .36 * (t.wy > .36))))


c.add(join(toes).use('metal').surface('smooth').brush(claw), 'leg3.L', mirror=True)
c.armour((1.06, .02, 1.52), unit((.80, -.52, .30)), .62, .80, 'leg1.L', up=(-.25, 0, 1), bulge=.22, lozenge=False)
TAIL = [(0, .80, 1.46), (.08, 1.26, 1.22), (.34, 1.70, .92), (.80, 2.02, .70), (1.34, 2.10, .66), (1.86, 1.92, .82)]
tl = c.chain('tail', TAIL, 'hips')


def tailp(t):
    walnut(t, 'z')
    v = (t.z / .34) % 1
    b = t.soft(.045 - np.abs(v - .5) * .34)
    t.paint(BRASS, b).raise_(.012, b).light(.3, t.soft(.014 - np.abs(v - .45) * .34))
    t.shade(.5, t.soft(.02 - np.abs(np.abs(v - .5) * .34 - .055)), '#5a1f24')


c.add(tube([(0, .42, 1.62)] + TAIL, [.36, .31, .255, .20, .155, .115, .08], 20, 7).use('bone').surface('smooth').brush(tailp), bones=tl, power=5)
d = unit((.90, -.36, .40)); f = unit(A(-.2, .1, 1) - d * (A(-.2, .1, 1) @ d))
c.add(board(hand(1.35, 'blade', .08, 1.0, eye=False), A(1.86, 1.92, .82), f, d), tl[-1])
c.key('key', (.0, .70, 1.72), (0, 1, .10), .52, parent='hips', long=1.2)
c.base = {'hips': (5, 0, 9), 'body': (2, 0, 6), 'neck1': (0, 0, -5), 'neck2': (-4, 0, -6), 'head': (6, 0, -8), 'arm1.L': (-16, 8, -10), 'arm2.L': (-10, 0, 0), 'arm1.R': (14, 0, -6)}
c.feet = {'leg.L': (.04, -.34, 0), 'leg.R': (-.06, .26, 0)}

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
    return {'hips': dict(loc=(0, y, z), rot=(x, ry, rz)), 'body': (chest, 0, 0), 'neck1': (neck * .45, 0, turn * .3), 'neck2': (neck * .55, 0, turn * .3), 'head': (head, 0, turn * .4), 'jaw': (jaw, 0, 0), **wings(**w)}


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
    S0, S1 = A(0, -2.7, 3.5), A(0, -6.2, 1.5)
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
    c.finish(card=dict(clip='attack', frame=30, yaw=30, pitch=12, zoom=1.12))

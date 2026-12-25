"""Chronomarch, the Engine That Thinks: an astronomical clock as a great ape. He walks on his knuckles and carries the sky's dial on his back; a toothed wheel is the crest of his skull, spring barrels are his forearms, clock hands his blades."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('chronomarch', 'Chronomarch, the Engine That Thinks', H=3.3, role='fusion', attribute='LIGHT', type='Machine', level=7, atk=3000, defense=2600, accent='#ffd766', range='melee', reach=4.1,
          lore='The dancer knew the hour of every war, and the engine had arrived at all of them too late. Now there is one march, and it begins when he has finished counting.')
c.bone('hips', (0, .80, 1.15), (0, .25, 1.70), 'root')
c.bone('chest', (0, .25, 1.70), (0, -.55, 2.20), 'hips')

# ---------------------------------------------------------------- the case
PTS = [(0, 1.12, 1.22), (0, .98, 1.26), (0, .60, 1.46), (0, .15, 1.76), (0, -.32, 2.02), (0, -.66, 2.18), (0, -.86, 2.26)]
RAD = [(.20, .14), (.42, .34), (.60, .50), (.80, .60), (.92, .62), (.74, .50), (.34, .28)]


def case(t):
    walnut(t, 'z', figure=(t.wx, t.wy, 0, .4))
    v, u = t.z, t.around()
    for q, w in ((.42, .07), (1.62, .08)):
        b = t.band(v, q, w)
        t.paint(BRASS, b).raise_(.014, b).light(.35, t.band(v, q - .012, .02))
    k = t.band(v, .62, .26, .008) * 1.
    basket(t, u, v - .49, .26, k, .10)


c.add(tube(PTS, RAD, 40, 7).use('bone').surface('smooth').brush(case), bones=['hips', 'chest'], power=3)

# ---------------------------------------------------------------- the sky's dial on his back
DN = unit((0, .47, .88))
DC = A(0, .22, 2.47)
UP = A(0, -1, .5)
R = 1.02


def drumcase(t):
    walnut(t, 'y')
    y = -t.y
    t.paint(BRASS, t.band(y, -.12, .06)).raise_(.012, t.band(y, -.12, .06))


c.add(board(disc([(0, -.03), (R * 1.04, -.03), (R * 1.05, -.10), (R * .96, -.42), (R * .7, -.62), (0, -.62)], 60), DC, DN, UP).use('bone').surface('smooth').brush(drumcase), 'chest')
outer = enamel(R, num=.125, place=.80, crest=False, centre=False, cracks=True)


def sky(t):
    outer(t)
    x, z = t.x, t.z
    r, a = np.hypot(x, z), np.arctan2(x, z)
    k = t.soft(.68 * R - r)
    day = smoothstep(z + .30 * R * np.cos(x / R * 1.6) - .02, -.05, .05)       # above: the day, below the horizon: night
    t.paint(t.ramp(z / R, [(-.7, NIGHT_LO), (-.1, NIGHT)]), k)
    t.paint(t.ramp(z / R, [(-.3, '#f3c27a'), (.05, '#bcd6f2'), (.65, '#5f93da')]), k * day)
    t.paint(BRASS, t.soft(.013 - np.abs(z + .30 * R * np.cos(x / R * 1.6) - .02)) * k)
    rs = np.random.RandomState(7)
    for i in range(9):
        p = (rs.uniform(-.48, .48) * R, rs.uniform(-.60, -.40) * R)
        if math.hypot(*p) < .62 * R:
            star(t, x - p[0], z - p[1], (.05, .08, .06)[i % 3], 0, '#ffe2a0', k * (1 - day))
    for q in (.40,):
        t.paint(BRASS_HI, t.band(r, q * R, .012) * k * .8)
    t.paint(BRASS, t.band(r, .68 * R, .045)).raise_(.010, t.band(r, .68 * R, .045))


c.dial('d', DC, DN, R, 'chest', up=UP, painter=sky, rim=.11, deep=.055, beads=44, hands=(.56, .80), wide=1.15, time=(10, 2), thick=.05, seg=72)
c.bone('ecl', DC + DN * .045, DC + DN * .2, 'chest')                      # the ring of the zodiac runs off its middle
c.axes['ecl'] = -DN


def ecl(t):
    brass(t)
    a = np.arctan2(t.x, t.z - .20)
    k = (a / (np.pi / 6)) % 1
    t.paint(NIGHT, t.band(np.hypot(t.x, t.z - .20), .40, .055) * t.soft((.5 - np.abs(k - .5) - .10) * .2)).raise_(-.005, t.band(np.hypot(t.x, t.z - .20), .40, .055))


c.add(board(fresh(hoop([(.345, .0), (.355, .025), (.445, .025), (.455, 0), (.445, -.01), (.355, -.01)], 48).move(0, 0, .20)), DC + DN * .045, DN, UP).use('metal').surface('smooth').brush(ecl), 'ecl')
sun = disc([(0, .035), (.07, .03), (.105, .0), (.07, -.02), (0, -.02)], 24, 2)
fr = frame(DN, UP); q = math.radians(300)
c.add(board(sun, DC + DN * .125 + (fr[0] * math.sin(q) + fr[2] * math.cos(q)) * .47, DN, UP).use('metal').surface('smooth').brush(lambda t: brass(t, lit=False).paint('#ffd66a')), 'd_h')

# ---------------------------------------------------------------- shoulders: the great wheels, each driving a small one
for q, s in ((1, 'l'), (-1, 'r')):
    n = unit((q * .80, -.12, .58))
    c.gear(s + '1', A(q * 1.05, -.34, 2.30), n, .46, 14, 'chest', up=(0, -1, .2), thick=.15, spokes=7, inlay=STEEL)
    c.mesh(s + '2', s + '1', -28 if q > 0 else 28, 8, spokes=4, thick=.13, metal=copper, inlay=ENAMEL)

# ---------------------------------------------------------------- the lamp in the breast, an escape wheel turning before it
LN = unit((0, -.985, .17))
LC = A(0, -1.02, 1.80)
c.add(board(disc([(0, -.03), (.40, -.03), (.41, -.08), (.38, -.55), (0, -.55)], 40), LC, LN).use('bone').surface('smooth').brush(lambda t: walnut(t, 'y')), 'chest')


def lamp(t):
    r = np.hypot(t.x, t.z)
    t.paint(t.ramp(r / .36, [(0, '#fff0b8'), (.45, '#ffc65a'), (1, '#e8781e')]))


c.add(board(disc([(0, .0), (.36, .0), (.36, -.03), (0, -.03)], 36), LC, LN).use('glow:#ffb040').surface('smooth').brush(lamp), 'chest')
c.add(board(hoop([(.345, -.02), (.35, .07), (.38, .10), (.43, .09), (.45, .03), (.45, -.10), (.345, -.10)], 44), LC, LN).use('metal').surface('smooth').brush(bezel_paint(.36, copper, 24)), 'chest')
c.gear('esc', LC + LN * .055, LN, .275, 12, 'chest', thick=.05, spokes=4, metal=steel, inlay=BRASS)

# ---------------------------------------------------------------- head
c.bone('neck', (0, -.72, 2.26), (0, -1.08, 2.42), 'chest')
c.bone('head', (0, -1.08, 2.42), (0, -1.6, 2.36), 'neck')
c.bone('jaw', (0, -1.18, 2.24), (0, -1.62, 2.14), 'head')
c.add(tube([(0, -.60, 2.20), (0, -.86, 2.34), (0, -1.10, 2.42)], [(.42, .36), (.32, .30), (.26, .26)], 24, 5).use('bone').surface('smooth').brush(lambda t: walnut(t, 'z')), bones=['chest', 'neck', 'head'], power=4)
H0 = A(0, -1.24, 2.50)


def skull(t):
    night(t)
    x, z = t.wx, t.wz - H0[2]
    b = t.band(t.wy - H0[1], .10, .05)                                     # one band over the helm, the hinge of the visor
    t.paint(BRASS, b).raise_(.010, b)


c.add(tube([H0 + A(0, .26, -.02), H0 + A(0, .06, .06), H0 + A(0, -.14, .03), H0 + A(0, -.23, -.05)], [(.27, .26), (.315, .32), (.27, .30), (.17, .24)], 30, 6).use('bone').surface('smooth').brush(skull), 'head')
VN = unit((0, -.97, .10))
VO = np.array([(-.25, .20), (-.10, .23), (0, .30), (.10, .23), (.25, .20), (.315, .03), (.25, -.17), (.12, -.30), (0, -.46), (-.12, -.30), (-.25, -.17), (-.315, .03)])


def visor(t):
    brass(t)
    x, z = t.x, t.z
    d = way(x, z, np.vstack([VO, VO[:1]]))
    t.paint('#120820', t.soft(.050 - np.abs(z - .055 - np.abs(x) * .32)) * t.soft(.235 - np.abs(x)) * t.soft(np.abs(x) - .030)).raise_(-.02, t.soft(.05 - np.abs(z - .055 - np.abs(x) * .32)) * t.soft(.235 - np.abs(x)) * t.soft(np.abs(x) - .030))      # the slot
    for q in (.055, .115, .175):                                          # the grille of the jaw
        k = t.soft(.013 - np.abs(np.abs(x) - q)) * t.soft(-.075 - z + 0 * x) * t.soft(z + .34 - q * .9)
        t.paint('#1c0c26', k).raise_(-.014, k)
    t.paint(COPPER, t.soft(.030 - d)).raise_(.010, t.soft(.030 - d))
    t.light(.35, t.soft(.012 - np.abs(x)) * t.soft(.0 + z + .44))


ring_ = np.vstack([VO, VO[:1]])
g = fresh(plate(np.concatenate([np.linspace(p, q, 4)[:-1] for p, q in zip(ring_[:-1], ring_[1:])]), .07, .22, 6, 1))
c.add(board(g, H0 + A(0, -.275, -.02), VN).use('metal').surface('smooth').brush(visor), 'head')
c.eye(H0 + A(.122, -.440, .072), (.34, -.92, .06), .052, slant=17)
c.add(horn([H0 + A(.24, .02, .14), H0 + A(.46, .08, .22), H0 + A(.70, .22, .42), H0 + A(.80, .44, .78), H0 + A(.74, .70, 1.16)], .125), 'head', mirror=True)       # two horns, bent like a bow
c.add(horn([H0 + A(.28, -.08, -.10), H0 + A(.42, .10, -.14), H0 + A(.52, .34, -.10), H0 + A(.58, .58, .04)], .075, rings=(.14,)), 'head', mirror=True)
c.gear('crest', H0 + A(0, .06, .20), (1, 0, 0), .34, 14, 'head', up=(0, -.3, 1), thick=.10, spokes=7, inlay=STEEL)
c.gem(H0 + A(0, -.335, .275), (0, -.80, .60), .17, 'head', up=(0, 0, 1))

# ---------------------------------------------------------------- arms: spring barrels, knuckles, blades
def upper(t):
    walnut(t, 'z', figure=(t.around(), t.z, 0, .5), lit=False)
    o = smoothstep(np.abs(t.n[:, 0]) * np.where(t.n[:, 0] * t.wx > 0, 1, 0), .45, .65)            # the sign on the outer side, on a roundel of night
    x, z = (t.wy + .33) , t.wz - 1.70
    r = np.hypot(x, z)
    t.paint(NIGHT, t.soft(.19 - r) * o).paint(BRASS, t.band(r, .20, .032) * o).raise_(.010, t.band(r, .20, .032) * o)
    sign(t, x, z + .02, .25, BRASS_HI, o)
    b = t.band(t.wz, 1.37, .07)
    t.paint(BRASS, b).raise_(.012, b)
    light(t, .72)


SH, EL, WR = A(.98, -.42, 2.12), A(1.42, -.30, 1.36), A(1.36, -.86, .62)
c.leg('arm', SH, EL, WR, [(.34, .34), (.33, .33), .24, .20, .17], 'chest', paint=upper, sides=22, toe=(0, -.1, -.3), power=6)


def barrel(t):
    night(t)
    y = t.z
    basket(t, t.around(), y + .12, .12, t.band(y, .0, .36, .006), .17)
    for q in (-.225, .225):
        b = t.band(y, q, .075)
        t.paint(BRASS, b).raise_(.012, b).light(.35, t.band(y, q + .012, .018))


ax = unit(WR - EL)
g = fresh(lathe([(0, -.29), (.20, -.29), (.255, -.26), (.30, -.18), (.315, 0), (.30, .18), (.255, .26), (.20, .29), (0, .29)], 34, 2, 60))
c.add(g.aim(EL * .42 + WR * .58, -ax, (1, 0, 0)).use('bone').surface('smooth').brush(barrel), 'arm2.L', mirror=True)
d = unit(A(.16, .62, .77)); f = unit(A(1, 0, 0) - d * d[0])
c.add(board(hand(1.65, 'blade', .08, 1.0, eye=False), EL * .55 + WR * .45 + A(.30, .02, 0), f, d), 'arm2.L', mirror=True)


def fist(t):
    copper(t)
    k = np.minimum(np.minimum(np.abs(t.x - .0), np.abs(t.x - .13)), np.abs(t.x + .13))
    q = t.soft(.014 - k, .005) * smoothstep(-t.y, .02, .10)
    t.shade(.8, q, '#4a1426').raise_(-.014, q)
    b = t.band(t.z, .235, .06)
    t.paint(BRASS, b).raise_(.010, b)


g = fresh(tube([(0, .04, .27), (0, .01, .16), (0, -.03, -.02), (0, -.04, -.10), (0, -.03, -.16)], [(.17, .17), (.235, .21), (.30, .25), (.285, .23), (.22, .16)], 26, 5))
c.add(g.move(1.36, -.90, .27).use('metal').surface('smooth').brush(fist), 'arm3.L', mirror=True)

kn = [tube([A(1.36 + x, -1.06, .30), A(1.36 + x * 1.1, -1.22, .27), A(1.36 + x * 1.2, -1.36, .20)], [.075, .055, .003], 10, 3) for x in (-.17, 0, .17)]
c.add(join(kn).use('metal').surface('smooth').brush(steel), 'arm3.L', mirror=True)
c.armour((1.35, -.40, 1.98), unit((.86, -.28, .42)), .80, .98, 'arm1.L', up=(-.35, 0, 1), bulge=.26)

# ---------------------------------------------------------------- legs, key
def shank(t):
    walnut(t, 'z', lit=False)
    b = t.band(t.wz, .34, .07)
    t.paint(BRASS, b).raise_(.012, b)
    light(t, .68)


c.leg('leg', (.40, .80, 1.12), (.74, .40, .76), (.70, .84, .28), [(.34, .36), (.32, .33), .22, .17, .15], 'hips', paint=shank, sides=20, power=6)
g = fresh(tube([(0, .12, .17), (0, .0, .16), (0, -.20, .125), (0, -.40, .09)], [(.15, .16), (.185, .16), (.215, .125), (.16, .07)], 24, 5))


def foot(t):
    brass(t)
    k = np.minimum(np.abs(t.x - .075), np.abs(t.x + .075))
    q = t.soft(.013 - k, .005) * smoothstep(-t.y, .20, .26) * smoothstep(t.n[:, 2], -.3, .1)
    t.shade(.8, q, '#4a1a2c').raise_(-.012, q)


c.add(g.move(.70, .86, 0).use('metal').surface('smooth').brush(foot), 'leg3.L', mirror=True)
c.armour((.86, .44, 1.06), unit((.80, -.50, .32)), .68, .76, 'leg1.L', up=(-.2, 0, 1), bulge=.22, lozenge=False)
c.armour((.70, .58, .52), unit((.18, -.97, .16)), .36, .52, 'leg2.L', up=(0, .2, 1), bulge=.20, teeth=False, lozenge=False)
c.armour((0, .10, 1.28), unit((0, -.90, -.38)), .74, .70, 'hips', bulge=.12, mirror=False)
c.key('key', (0, 1.08, 1.30), (0, .95, .30), .74, 'hips', long=.9)

c.fx_ring('fx_ring', (0, 0, .05), (0, 0, 1), 2.1, .2, up=(0, -1, 0))
c.fx_ring('fx_slam', (0, -3.5, .06), (0, 0, 1), 1.5, .2, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -2.0, 1.7), (0, -1, 0), 1.65, .2)
c.fx_sparks('fx_spark', (0, -3.6, .9), 1.4, 11, .16)
c.base = {'hips': dict(rot=(0, 0, 7), loc=(0, .02, .04)), 'chest': (0, 0, 6), 'neck': (0, 0, -5), 'head': (4, 0, -12)}
c.feet = {'arm.L': (.06, -.34, 0), 'arm.R': (.04, .22, 0), 'leg.L': (.02, .16, 0), 'leg.R': (-.04, -.14, 0)}
c.ready()

# ================================================================ movement
GL, GR, REST = ['l1', 'l2'], ['r1', 'r2'], ['esc']
T = int(np.lcm.reduce([c.loop_teeth(GL), c.wheels['crest']['sym'], c.wheels['esc']['sym']]))
wheels = lambda k, e=3: merge(c.train(GL, k, e), c.train(GR, {f: -v for f, v in k.items()}, e), c.train(['crest', 'esc'], k, e))
b = lambda y=0, z=0, x=0, rz=0, ch=0, chz=0, ry=0: {'hips': dict(loc=(0, y, z), rot=(x, ry, rz)), 'chest': (ch, 0, chz)}
hd = lambda x=0, z=0, y=0, j=0: {'neck': (x * .4, 0, z * .5), 'head': (x * .6, y, z * .5), 'jaw': (j, 0, 0)}
c.play('idle', 120, c.ticks('d_m', 120, 6, 60, back=4), c.run('ecl', {0: 0, 120: 360}, 5), c.train(GL, {0: 0, 120: T}, 5), c.train(GR, {0: 0, 120: -T}, 5), c.train(['crest'], {0: 0, 120: T}, 5), c.ticks('esc', 120, 12, 30, back=4),
       {0: {**b(), **hd()}, 28: hd(3, 14), 34: b(0, -.03, 0, 0, 1.5, 0, 1), 56: hd(2, 14), 62: b(), 78: hd(0, -14), 92: b(0, -.03, 0, 0, 1.5, 0, -1), 106: hd(3, -14), 120: {**b(), **hd()}}, loop=True)

H, L = 46, 94
def arm(s, *r):
    return {f: (x * s, y, z) for f, x, y, z in r}
sm = lambda s, d: {**arm(s, (0, 0, 0, 0), (8, 0, 0, 0), (18, .15, -.10, 1.05), (29, -.50, .85, 3.35), (36, -.58, -.55, 3.45), (41, -.62, -2.0, 2.0), (H, -.62, -2.60, .02), (62, -.62, -2.60, .02), (72, -.3, -1.2, .45), (80, 0, 0, 0), (L, 0, 0, 0))}
lg = lambda d, y: {0: (0, 0, 0), 28 + d: (0, 0, 0), 35 + d: (0, y * .55, .30), 42 + d: (0, y, 0), 62 + d: (0, y, 0), 69 + d: (0, y * .5, .22), 76 + d: (0, 0, 0), L: (0, 0, 0)}
c.play('attack', L, c.run('d_m', {0: 0, 12: -40, 44: 1440, 62: 1440, L: 1440}, 2), c.run('d_h', {0: 0, 44: 120, 62: 120, L: 0}), c.run('ecl', {0: 0, 44: 540, 62: 720, L: 720}, 3), wheels({0: 0, 16: -2, 44: 22, 62: 28, L: 28}, 2),
       {0: {**b(), **hd()}, 10: {**b(.04, -.10, 3), **hd(6)}, 29: {**b(.10, .22, -34, 0, -16), **hd(12, 0, 0, 24)}, 36: {**b(-.55, .30, -26, 0, -10), **hd(16, 0, 0, 34)}, H: {**b(-1.75, -.12, 14, 0, 12), **hd(-14, 0, 0, 20)}, 52: {**b(-1.72, -.16, 14, 0, 12), **hd(-10, 0, 0, 6)}, 62: b(-1.66, -.10, 11, 0, 9), 72: {**b(-.8, .02, -3), **hd(2)}, 82: b(0, -.06, 1), L: {**b(), **hd()}},
       c.show('fx_slam', (H, .25), (H + 8, 1.05), (H + 15, 1.35), (H + 20, .02)), c.show('fx_spark', (H, .3), (H + 7, 1.1), (H + 14, .5)),
       ik={'arm.L': sm(1, 0), 'arm.R': sm(-1, 0), 'leg.L': lg(2, -1.7), 'leg.R': lg(0, -1.5)}, hit=H)

gd = lambda s, f: {**arm(s, (0, 0, 0, 0), (13, -.82, -.55 - f, 1.12 + f), (17, -.78, -.52 - f, 1.08 + f), (50, -.78, -.52 - f, 1.08 + f), (62, 0, 0, 0), (70, 0, 0, 0))}
c.play('defend', 70, c.run('d_m', {0: 0, 12: -45, 50: -45, 70: 0}), wheels({0: 0, 14: 2, 50: 2, 70: 0}, 4),
       {0: {**b(), **hd()}, 13: {**b(.16, -.20, -6, 0, -4), **hd(12)}, 18: {**b(.14, -.17, -5, 0, -4), **hd(10)}, 50: {**b(.14, -.17, -5, 0, -4), **hd(10)}, 61: {**b(0, .02, 1), **hd(-3)}, 70: {**b(), **hd()}},
       c.show('fx_wall', (12, .2), (17, 1.08), (20, 1.), (50, 1.), (56, .1)), ik={'arm.L': gd(1, .0), 'arm.R': gd(-1, .16)}, guard=(16, 50))

# wound up he rises and beats his breast: tick, tock, tick, tock
L = 104
beat = lambda s, o: {**arm(s, (0, .05, .25, 0), (42, .05, .25, 0), (52, -.10, -.25, 1.80), *[(56 + o + 10 * i + j, *p) for i in range(2) for j, p in ((0, (-.84, .16, 2.40)), (5, (-.25, -.50, 2.05)))], (80, -.30, -.4, 1.5), (92, 0, 0, 0), (L, 0, 0, 0))}
c.play('summon', L, c.run('key', {0: 0, 6: 0, 15: 180, 18: 180, 27: 360, 30: 360, 39: 540, L: 540}), c.run('d_m', {0: -330, 40: -330, 55: 0, L: 0}, 2), c.run('ecl', {0: -360, 38: -360, 80: 0, L: 0}, 3), wheels({0: -20, 30: -20, 70: 0, L: 0}, 3),
       {0: {**b(.10, -.44, 8, 0, 14), **hd(34)}, 6: b(.10, -.44, 8, 0, 14), 15: b(.10, -.41, 8, 0, 14, 0, 2), 18: b(.10, -.44, 8, 0, 14), 27: b(.10, -.40, 8, 0, 14, 0, -2), 30: b(.10, -.44, 8, 0, 14), 39: {**b(.10, -.39, 8, 0, 14, 0, 2), **hd(34)}, 44: {**b(.10, -.45, 9, 0, 15), **hd(36)}, 55: {**b(.12, .18, -30, 0, -14), **hd(10, 0, 0, 34)}, 61: b(.12, .16, -29, 0, -14, 6), 66: b(.12, .18, -30, 0, -14, -6), 71: b(.12, .16, -29, 0, -14, 6), 78: {**b(.10, .15, -26, 0, -12), **hd(8, 0, 0, 28)}, 92: {**b(0, -.08, 3), **hd(2)}, L: {**b(), **hd()}},
       c.show('fx_ring', (55, .4), (68, 1.3), (78, 1.6), (84, .02)), ik={'arm.L': beat(1, 0), 'arm.R': beat(-1, 5)})

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=58, yaw=28, pitch=20, zoom=1.15))

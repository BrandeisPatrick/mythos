"""Pendulux, Keeper of the Hour: a longcase clock as a guardian. The hood is the head, the eyes look out of the moon's arch, the pendulum swings in the chest, the two weights on their chains are the fists."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('pendulux', 'Pendulux, Keeper of the Hour', H=2.0, role='small', attribute='LIGHT', type='Machine', level=3, atk=900, defense=2100, accent='#ffcf70', range='melee', reach=3.2,
          lore='He was built to mark the last hour of a kingdom, and he judged that it had not come. The kingdom is gone, and he is still holding the hour back.')
c.bone('body', (0, 0, .42), (0, 0, 1.1), 'root')
c.bone('head', (0, .02, 1.20), (0, .02, 1.7), 'body')

# ---------------------------------------------------------------- the case: foot, trunk, hood
SOFT = .52                                                                  # how round the case is: .2 a box, 1 an oval
a = np.linspace(0, 2 * np.pi, 56, endpoint=False)
sq = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** SOFT, np.sign(np.sin(a)) *  np.abs(np.sin(a)) ** SOFT], 1)
CASE = [((.30, .22), .29), ((.38, .285), .31), ((.415, .310), .38), ((.435, .325), .48), ((.425, .318), .60), ((.38, .285), .69), ((.325, .245), .77), ((.305, .230), .86), ((.302, .226), .96), ((.310, .232), 1.08), ((.35, .265), 1.18), ((.385, .29), 1.24), ((.37, .28), 1.27)]      # one swelling form without steps


def case(t):
    front = np.abs(t.n[:, 1]) > np.abs(t.n[:, 0])
    walnut(t, 'z', figure=(np.where(front, t.wx, t.wy), t.wz, 0, .36))
    for z, w in ((.65, .045), (1.225, .045), (.345, .03)):
        b = t.band(t.wz, z, w)
        t.paint(BRASS, b).raise_(.006, b).light(.3, t.band(t.wz, z + .008, .012))
    s = smoothstep(np.abs(t.n[:, 1]), .8, .95)
    u, w = np.where(front, t.wx, t.wy), np.where(front, .52, .34)
    d = rbox(u, t.wz - .485, w, .20, .04)                                  # the panel of the foot with the sign on it
    k = smoothstep(np.maximum(np.abs(t.n[:, 1]), np.abs(t.n[:, 0])), .55, .75)
    t.shade(.6, t.soft(.010 - np.abs(d)) * k, '#5a1f24').raise_(-.008, t.soft(d) * k).light(.10, t.soft(d) * k)
    sign(t, u, t.wz - .475, .22, BRASS, k)
    d = rbox(t.wx, t.wz - .96, .38, .33, .10)                              # the door of the trunk: behind it, night
    f = smoothstep(-t.n[:, 1], .8, .95)
    t.paint(t.ramp(t.wz, [(.78, '#0f1640'), (1.12, NIGHT)]), t.soft(d) * f).raise_(-.02, t.soft(d) * f)


c.add(tube([(0, 0, z) for _, z in CASE], [r for r, _ in CASE], res=3, section=sq, cap='flat', sharp=60).use('bone').surface('smooth').brush(case), 'body')
fr = np.array([(x, z) for x, z in [(-.20, -.18), (.20, -.18), (.20, .10), (.13, .18), (0, .205), (-.13, .18), (-.20, .10)]])
o = spline(np.vstack([fr, fr[:1]]), 5)[:-1]
g = []
n_ = len(o)
v = np.vstack([np.stack([o[:, 0] * k, np.full(n_, y), o[:, 1] * k], 1) for k, y in ((.86, .02), (.86, -.02), (.90, -.035), (1.0, -.03), (1.04, -.01), (1.04, .02))])
f = [(i * n_ + j, i * n_ + (j + 1) % n_, ((i + 1) % 6) * n_ + (j + 1) % n_, ((i + 1) % 6) * n_ + j) for i in range(6) for j in range(n_)]
door = Geo(v, f, sharp=50)
c.add(door.move(0, -.235, .955).use('metal').surface('smooth').brush(brass), 'body')
c.bone('pend', (0, -.245, 1.12), (0, -.245, .8), 'body')
g = tube([(0, -.245, 1.12), (0, -.245, .86)], .013, 8, 1) + disc([(0, .035), (.045, .032), (.092, .012), (.092, -.006), (0, -.006)], 30).move(0, -.248, .84)
def bob(t):
    brass(t)
    r = np.hypot(t.wx, t.wz - .84)
    guilloche(t, t.wx, t.wz - .84, t.soft(.075 - r) * (t.wz < .94), 12, .25, .08, 1.5, .003)
c.add(fresh(g).use('metal').surface('smooth').brush(bob), 'pend')

# the hood: a square box, a round drum that looks up, the arch with the eyes
HN = unit((0, -.945, .325))
HC = A(0, -.365, 1.525)


def hood(t):
    walnut(t, 'z', figure=(np.where(np.abs(t.n[:, 1]) > np.abs(t.n[:, 0]), t.wx, t.wy), t.wz, 0, 1.2))
    s = smoothstep(np.abs(t.n[:, 0]), .8, .95)
    d = rbox(t.wy - .04, t.wz - 1.49, .30, .30, .13)
    t.paint(NIGHT, t.soft(d) * s).paint(BRASS, t.soft(.014 - np.abs(d)) * s).raise_(.006, t.soft(.014 - np.abs(d)) * s)
    star(t, t.wy - .04, t.wz - 1.49, .11, 0, '#ffe2a0', s)
    b = t.band(t.wz, 1.725, .040)
    t.paint(BRASS, b).raise_(.007, b)
    top = smoothstep(t.n[:, 2], .75, .92) * t.soft(t.wz - 1.70)            # the roof is a piece of the night
    e = rbox(t.wx, t.wy - .05, .84, .66, .07)
    t.paint(t.ramp(t.wy, [(-.3, NIGHT_HI), (.4, NIGHT)]), top).paint(BRASS, top * t.soft(.040 - e)).raise_(.006, top * t.soft(.040 - e))
    for x, y, q in ((-.28, -.10, .07), (.27, .04, .09), (.20, .27, .06), (-.31, .28, .06), (.05, -.08, .05)):
        star(t, t.wx - x, t.wy - y, q, 0, '#ffe2a0', top)


HOOD = [((.33, .25), 1.24), ((.375, .285), 1.29), ((.39, .295), 1.40), ((.39, .295), 1.56), ((.395, .305), 1.66), ((.41, .32), 1.71), ((.40, .31), 1.765), ((.33, .26), 1.80), ((.16, .12), 1.815)]
c.add(tube([(0, .05, z) for _, z in HOOD], [r for r, _ in HOOD], res=3, section=sq, cap='flat', sharp=60).use('bone').surface('smooth').brush(hood), 'head')
c.add(board(disc([(0, -.02), (.315, -.02), (.32, -.06), (.31, -.36), (0, -.36)], 44), HC, HN).use('bone').surface('smooth').brush(lambda t: walnut(t, 'y')), 'head')
c.dial('d', HC, HN, .285, 'head', time=(10, 2), num=.185, wide=1.45, beads=26, rim=.15)
ar = [(-.23, 0), (.23, 0)] + [(.23 * math.cos(q), .02 + .21 * math.sin(q)) for q in np.linspace(.05, math.pi - .05, 13)]


def arch_(t):
    night(t)
    x, z = t.x, t.z
    e = .23 - np.hypot(x, (z - .02) * 1.08)
    t.paint(BRASS, t.soft(.030 - np.minimum(e, z + .01)) ).raise_(.008, t.soft(.030 - e))
    star(t, x, z - .155, .05, 0)


HU = unit(A(0, 0, 1) - HN * HN[2])
AC = HC + HU * .295 - HN * .035
c.add(board(fresh(extrude(ar, .16, .012)), AC - HN * .06, HN).use('bone').surface('smooth').brush(arch_), 'head')
for q in (1,):
    c.eye(AC + A(.098, 0, 0) + HU * .085 + HN * .045, HN, .058, 'head', pupil=.35)
br = tube([AC + A(.020, 0, 0) + HU * .108 + HN * .08, AC + A(.10, 0, 0) + HU * .160 + HN * .075, AC + A(.185, 0, 0) + HU * .175 + HN * .04], [(.016, .02), (.022, .026), (.008, .010)], 10, 5)
c.add(br.use('metal').surface('smooth').brush(steel), 'head', mirror=True)
sw = [(.38, -.10, 1.75), (.35, -.12, 1.86), (.26, -.13, 1.99), (.15, -.14, 2.08), (.085, -.145, 2.05), (.10, -.145, 1.99), (.14, -.145, 2.01)]
c.add(tube(sw, [.055, .055, .048, .042, .036, .030, .034], 14, 6).use('bone').surface('smooth').brush(lambda t: walnut(t, 'z').paint(BRASS, t.soft(t.z - t.z.max() + .06))), 'head', mirror=True)
c.add(hand(.27, 'hour', .04, 1.5).move(0, -.14, 2.02), 'head')

# ---------------------------------------------------------------- shoulders: two round bosses, and the weights on their chains
for q, s in ((1, 'l'), (-1, 'r')):
    n = unit((q * .70, -.10, .70))
    at = A(q * .37, .02, 1.255)                                            # a plain round boss of brass in place of the great wheel; it still turns with the works
    c.bone(s, at, at + n * .15, 'body'); c.axes[s] = -n; c.wheels[s] = dict(at=at, n=n, R=.215, N=12, up=A(0, -1, 0), phase=0., sym=3, dir=1, parent='body')
    c.add(board(disc([(0, .105), (.05, .100), (.10, .078), (.135, .040), (.150, .0), (.150, -.05)], 32, 1, 180), at, n, up=(0, -1, 0)).use('metal').surface('smooth').brush(brass), s)
c.bone('arm.L', (.36, .02, 1.22), (.70, .02, 1.30), 'body')
c.bone('fore.L', (.72, .0, 1.24), (.72, .0, .95), 'arm.L')
c.bone('fist.L', (.72, .0, .95), (.72, .0, .6), 'fore.L')
c.add(tube([(.32, .02, 1.16), (.50, .02, 1.14), (.66, .01, 1.20), (.725, 0, 1.26), (.76, -.0, 1.22)], [.065, .058, .050, .046, .03], 14, 6).use('metal').surface('smooth').brush(copper), 'arm.L', mirror=True)


def chain(t):
    brass(t)
    k = (t.wz / .062) % 1
    t.shade(.65, t.soft((.10 - np.abs(k - .5)) * .062), '#5a1f24').raise_(-.006, t.soft((.10 - np.abs(k - .5)) * .062))


c.add(tube([(.72, 0, 1.25), (.72, 0, 1.08), (.72, 0, .86)], [(.022, .034)] * 3, 10, 4).use('metal').surface('smooth').brush(chain), bones=['fore.L', 'fist.L'], power=5, mirror=True)


def weight(t):
    brass(t)
    y = t.z
    t.paint(COPPER, t.band(y, .085, .060)).raise_(.006, t.band(y, .085, .060))      # one plain copper belt


g = fresh(lathe(spline([(0, -.115), (.06, -.108), (.12, -.070), (.158, .0), (.168, .085), (.150, .165), (.10, .225), (.048, .258), (.035, .30), (0, .31)], 3), 30, 1, 180))
c.add(g.move(.72, 0, .60).use('metal').surface('smooth').brush(weight), 'fist.L', mirror=True)

# ---------------------------------------------------------------- behind: the works, open, and the key
c.gear('w1', (-.13, .165, 1.835), (0, .22, .97), .175, 12, 'head', up=(0, -1, 0), thick=.055, spokes=4, inlay=STEEL)
c.mesh('w2', 'w1', -100, 8, spokes=4, thick=.055, metal=copper, inlay=ENAMEL)
c.key('key', (0, .22, .98), (0, 1, .1), .36)

# ---------------------------------------------------------------- legs: turned feet that learned to walk
def shank(t):
    walnut(t, 'z', lit=False)
    b = t.band(t.wz, .165, .035)
    t.paint(BRASS, b).raise_(.006, b)
    light(t, .72)


c.leg('leg', (.22, .0, .40), (.29, -.05, .27), (.29, .01, .13), [.12, .115, .085, .07, .065], paint=shank)
foot = tube([(.29, .06, .10), (.29, -.02, .085), (.295, -.14, .065), (.30, -.24, .045)], [(.085, .075), (.105, .083), (.115, .064), (.085, .04)], 18, 5)
c.add(foot.use('metal').surface('smooth').brush(brass), 'leg3.L', mirror=True)

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), .85, .10, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -.95, 1.05), (0, -1, 0), .95, .12)
c.fx_ring('fx_hit', (0, -2.9, .9), (0, -1, 0), .55, .10)
c.fx_sparks('fx_spark', (0, -2.9, .9), .75, 8, .08)
c.ready()

# ================================================================ movement
wheels = lambda k, e=3: merge(c.train(['l'], k, e), c.train(['r'], {f: -v for f, v in k.items()}, e), c.train(['w1', 'w2'], k, e))
T = c.loop_teeth(['l', 'w1', 'w2'])
pend = lambda L, n, a: {f: {'pend': (0, a * math.sin(2 * math.pi * n * f / L), 0)} for f in range(0, L + 1, max(2, L // (n * 8)))}
b = lambda y=0, z=0, x=0, ry=0, rz=0, h=0, hy=0, hz=0: {'body': dict(loc=(0, y, z), rot=(x, ry, rz)), 'head': (h, hy, hz)}
hang = lambda s, x=0, y=0, dx=0, drop=0, big=None: {f'fore.{s}': dict(rot=(x, y, 0), loc=(0, 0, 0)), f'fist.{s}': dict(rot=(dx, 0, 0), loc=(0, 0, -drop), **({'scale': big} if big else {}))}
both_ = lambda x=0, y=0, dx=0, drop=0: {**hang('L', x, y, dx, drop), **hang('R', x, -y, dx, drop)}

c.play('idle', 120, c.ticks('d_m', 120, 6, 60), wheels({0: 0, 120: T}, 5), pend(120, 3, 9),
       {0: b(), 30: b(0, -.012, 0, 1.5, 0, 0, 1, 10), 60: b(), 90: b(0, -.012, 0, -1.5, 0, 0, -1, -10), 120: b()}, {0: both_(), 20: both_(3, 2, 2), 60: both_(-3, -1, -2, .03), 95: both_(3, 1, 2), 120: both_()}, loop=True)

H, L = 40, 78
st = lambda s, d: {0: (0, 0, 0), 24 + s: (0, 0, 0), 30 + s: (0, -.5 * d, .34), 35 + s: (0, -d, 0), 54 + s: (0, -d, 0), 61 + s: (0, -.5 * d, .12), 67 + s: (0, 0, 0), L: (0, 0, 0)}
# one weight swings back, over the head and down before him; the other is his counterweight
c.play('attack', L, c.run('d_m', {0: 0, 10: 60, 36: 1440, 56: 1440, L: 1440}, 2), c.run('d_h', {0: 0, 36: 120, 56: 120, L: 0}), wheels({0: 0, 14: -2, 38: 16, 60: 18, L: 18}, 2), pend(L, 3, 16),
       {0: b(), 14: b(.08, -.05, -5, 0, -24, 0, 0, 16), 26: b(.16, -.14, -14, 0, -46, 0, 0, 26), 34: b(-.55, .30, 2, 0, 4, 0, 0, -6), H: b(-1.08, -.12, 24, 0, 30, 8, 0, -18), H + 5: b(-1.22, -.18, 32, 0, 56, 4, 0, -30), H + 11: b(-1.06, -.10, 12, 0, 46, 2, 0, -24), H + 18: b(-.80, -.04, 3, 0, 18, 0, 0, -8), 64: b(-.35, .0, 0, 0, 3), 71: b(0, -.02), L: b()},
       {0: {**hang('R', big=1), 'arm.R': (0, 0, 0), 'arm.L': (0, 0, 0)}, 14: {**hang('R', 40, 0, 18), 'arm.R': (30, 0, 0)}, 22: {**hang('R', 95, 0, 25, .05), 'arm.R': (55, 0, 0)}, 28: {**hang('R', 165, 0, 20, .15, 1.15), 'arm.R': (40, 0, 0)}, 34: {**hang('R', 230, 0, 10, .35, 1.45), 'arm.R': (0, 0, 0)}, H: {**hang('R', 285, 0, -4, .75, 1.6), 'arm.R': (-25, 0, 10)},
        H + 2: {**hang('R', 306, 0, 8, .66), 'arm.R': (-24, 0, 10)}, H + 4: {**hang('R', 327, 0, 14, .40, 1.45), 'arm.R': (-18, 0, 9)}, H + 6: {**hang('R', 349, 0, 16, .14), 'arm.R': (-10, 0, 7)}, H + 9: {**hang('R', 385, 0, 14, .03, 1.0), 'arm.R': (6, 0, 3)}, H + 13: {**hang('R', 408, 0, 4), 'arm.R': (16, 0, 0)},   # through him and past his own hip
        H + 19: {**hang('R', 378, 0, -8), 'arm.R': (5, 0, 0)}, H + 25: {**hang('R', 348, 0, -4), 'arm.R': (-2, 0, 0)}, H + 31: {**hang('R', 365), 'arm.R': (0, 0, 0)}, L: {**hang('R', 360), 'arm.R': (0, 0, 0)}},
       {0: hang('L'), 24: hang('L', -28, -10, -8), H: hang('L', 34, -14, 12), H + 7: hang('L', -30, -12, -10), H + 15: hang('L', 16, -4, 6), H + 24: hang('L', -8), L: hang('L')},
       c.show('fx_hit', (H - 1, .3), (H + 6, 1.2), (H + 12, 1.5), (H + 16, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.2), (H + 13, .5)), ik={'leg.L': st(2, 1.15), 'leg.R': st(0, .85)}, hit=H)

c.play('defend', 64, c.run('d_m', {0: 0, 12: -60, 46: -60, 64: 0}), wheels({0: 0, 12: 2, 46: 2, 64: 0}, 4), {0: {'pend': (0, 0, 0)}, 64: {'pend': (0, 0, 0)}},
       {0: b(), 11: b(.05, -.13, 7, h=6), 15: b(.04, -.11, 5, h=4), 46: b(.04, -.11, 5, h=4), 55: b(0, .01, -2), 64: b()},
       {0: {**both_(), **both('arm', 0, 0, 0)}, 12: {**both_(-46, 28, -8, -.05), **both('arm', 0, 0, -52)}, 46: {**both_(-46, 28, -8, -.05), **both('arm', 0, 0, -52)}, 58: {**both_(8), **both('arm', 0, 0, 0)}, 64: {**both_(), **both('arm', 0, 0, 0)}},
       c.show('fx_wall', (9, .2), (14, 1.1), (17, 1.), (45, 1.), (51, .1)), guard=(14, 45))

c.play('summon', 82, c.run('key', {0: 0, 6: 0, 14: 180, 17: 180, 25: 360, 28: 360, 36: 540, 82: 540}), c.run('d_m', {0: -330, 36: -330, 52: 0, 82: 0}, 2), wheels({0: -14, 28: -14, 60: 0, 82: 0}, 3),
       {0: {'pend': (0, 0, 0)}, 40: {'pend': (0, 0, 0)}, 47: {'pend': (0, 13, 0)}, 57: {'pend': (0, -13, 0)}, 67: {'pend': (0, 10, 0)}, 76: {'pend': (0, -5, 0)}, 82: {'pend': (0, 0, 0)}},
       {0: b(0, -.20), 6: b(0, -.20), 14: b(0, -.19, 0, 3), 17: b(0, -.20), 25: b(0, -.19, 0, -3), 28: b(0, -.20), 36: b(0, -.18, 0, 3), 42: b(0, -.21), 51: b(0, .05, -5, h=-6), 62: b(0, .03, -3, h=-5), 82: b()},
       {0: both_(0, 0, 0, -.16), 40: both_(0, 0, 0, -.16), 52: {**both_(0, -44, 0, .05), **both('arm', 0, -18, 0)}, 62: {**both_(0, -30, 0, .03), **both('arm', 0, -14, 0)}, 73: {**both_(0, 8), **both('arm', 0, 0, 0)}, 82: {**both_(), **both('arm', 0, 0, 0)}},
       c.show('fx_ring', (51, .4), (62, 1.6), (70, 2.0), (75, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=57, yaw=30, pitch=8, zoom=1.1))

"""Hangarde, Carrier of the Dawn Yard: a long flat deck over a full belly, a tower at its side, and two little fighters that take off, strike and come home."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

m = Ship('hangarde', 'Hangarde, Carrier of the Dawn Yard', centre=(0, .1, 1.15), level=6, atk=2200, defense=2300,
         lore='Two small lights leave it in the evening and two come back in the morning. The deck crew counts to two all night long.')

h = hull([(-1.60, .34, 1.12, .13, .30), (-1.0, .60, 1.16, .16, .42), (0, .74, 1.21, .16, .46), (1.0, .72, 1.27, .16, .40), (1.62, .52, 1.34, .14, .26)], nose=.17, tail=.08, n=5.5, m=1.5, lip=.07, N=60, K=36, B=14)


def deck(t):
    x, y, see = flat(t, 'top')
    on = see * (t.x > .06)
    r = rbox(x + .23, y + .02, .50, 2.10, .10)                            # the runway, a little to the left of the middle
    t.paint(t.ramp(t.wy, [(-1.2, '#d6d3dc'), (1.2, '#c3bfd0')]), t.soft(r) * on * .75)
    t.paint(BLUE, t.soft(.016 - np.abs(r - .0)) * on)
    t.paint(ORANGE, t.soft(.018 - np.abs(x + .23)) * t.soft(np.abs((y / .24) % 1 - .5) * .24 - .05) * t.soft(r - .08) * t.soft(y + .56) * t.soft(.66 - y) * on)
    for q in (-.27, .27):                                                 # lights along it
        d = np.hypot(x + .23 - q * .74, ((y / .21) % 1 - .5) * .21)
        t.paint('#ffd890', t.soft(.013 - d) * t.soft(r - .02) * on)
    for q in range(4):                                                    # arrows at the bow end
        d = np.abs(y - .74 - q * .075 + np.abs(x + .23) * .8)
        t.paint(ORANGE, t.soft(.016 - d) * t.soft(.15 - np.abs(x + .23)) * on)
    for q in (.42, -.16):                                                 # the two pads
        d = np.hypot(x - .21, y - q)
        t.paint(ORANGE, t.soft(.018 - np.abs(d - .205)) * on).paint(PEARL_HI, t.soft(.195 - d) * on * .6)
        t.paint(BLUE, t.soft(.010 - np.abs(d - .165)) * on)
    number(t, x + .23, y + .80, .30, '05', BLUE, on=on)
    for q in (-.9, -.45, 0, .45, .9):
        seam(t, t.band(y, q, .012) * on * t.soft(-r), .4)
    b = (t.x < 0) * t.soft(-t.x - .02)
    for q in (-.55, .15, .85):                                            # the hangar doors in the flank
        d = rbox(t.y - q, t.x + .20, .42, .17, .04)
        t.paint(t.ramp(t.x, [(-.3, '#ffc870'), (-.1, '#ffe6b4')]), t.soft(d) * b)
        seam(t, t.soft(.009 - np.abs(d)) * b, .6)
        t.paint(BLUE_LO, t.soft(d) * t.soft(.010 - np.abs((((t.y - q) / .105) % 1) - .5) * .105) * b)


m.put(h, art=livery(belt=.06, extra=deck, coatfn=lambda t: np.maximum(t.soft(t.y - 1.30), t.soft(.02 - np.abs(t.y - 1.20)))))
m.eye((0, -1.42, 1.08), .285, pitch=20, lid=22, low=25, mood=11, hood=.62)

# the tower on the right side
T = -.57
t1 = hull([(-.42, .10, 1.38, .13, .12), (-.05, .175, 1.40, .17, .12), (.45, .18, 1.44, .17, .12), (.86, .11, 1.50, .12, .1)], nose=.25, tail=.15, n=2.4, m=1.6, N=28, K=18, B=6, lip=.035)
t2 = hull([(-.10, .07, 1.64, .10, .10), (.15, .12, 1.66, .13, .10), (.42, .115, 1.69, .12, .10), (.64, .06, 1.73, .07, .08)], nose=.3, tail=.18, n=2.2, m=1.7, N=24, K=16, B=6, lip=.03)
m.put(t1.move(T), art=livery(win=(-.30, .74, .085, .030, .062), belt=.036, coatfn=lambda t: t.soft(t.y - .62 + t.x * .8)))
m.put(t2.move(T), art=livery(win=(-.02, .56, .066, .026, .056), belt=.03, coatfn=lambda t: t.soft(t.x - .115)))
m.bone('mast', (T, .30, 1.76), (T, .36, 2.1), 'ship')
m.put(wing([(T, .28, 1.74), (T, .36, 1.98), (T, .50, 2.22)], [(.09, .09), (.05, .06), (.03, .03)], [.05, .04, .03], up=(1, 0, 0), tip=.06, N=18, K=9), 'mast', art=bladework(.5, tipcoat=.35))
m.put(wing([(T - .20, .40, 2.03), (T, .38, 2.05), (T + .20, .40, 2.03)], [(.03, .03), (.05, .05), (.03, .03)], [.03, .035, .03], tip=0, N=16, K=8), 'mast', art=pearl)


def shield_of(t):
    pearl(t)
    x, y, see = flat(t, 'top')
    sign(t, x - .33, y + .98, .32, on=see)


# the sign lies on the deck behind the tower, the place where every ship carries it: on its back
base = lathe([(.215, -.03), (.215, .012), (.20, .024), (0, .026)], 40, 2, 60).use('bone').surface('smooth').paint(PEARL).move(-.33, .98, 1.425)
m.put(base, art=shield_of)

for x, z, r in ((.40, 1.30, .185), (-.40, 1.30, .185)):
    m.engine((x, 1.66, z), r, .52, seg=26)
m.engine((0, 1.70, 1.24), .20, .52, seg=26)

# two fighters: the yard's hull in the smallest size, swept wings, one engine
F = {'fa': (-.21, -.42, 1.50), 'fb': (-.21, .16, 1.51)}


def fighter(n, p):
    p = A(*p)
    m.bone(n, p, p + A(0, -.2, 0), 'ship')
    b = hull([(-.24, .055, 0, .045, .045), (-.08, .078, .004, .062, .05), (.10, .07, .012, .055, .045), (.20, .05, .02, .04, .035)], nose=.4, tail=.12, n=2.1, m=1.8, N=20, K=14, B=6, lip=.018)

    def paint_(t):
        up = (t.x > 0) * 1.
        pearl(t)
        t.paint(BLUE, 1 - up)
        t.paint(ORANGE, t.band(t.x, .010, .022) * up)
        coat(t, t.soft(t.y - .09 + t.x) * up)
        q = np.hypot(t.y + .165, t.z * .8)                                # its eye, looking up and forward
        t.paint(BLUE_LO, t.soft(.062 - q) * up).paint('#ffb450', t.soft(.013 - np.abs(q - .034)) * up).paint('#ffe2a0', t.soft(.011 - q) * up)
    m.put(b.move(*p), n, art=paint_)
    w = wing([(.05, .02, .008), (.16, .07, .0), (.27, .17, .03)], [(.09, .10), (.065, .07), (.03, .035)], [.030, .022, .014], tip=.2, N=16, K=8).move(*p)
    for g in (w, w.copy().warp(lambda v: (v - p) * [-1, 1, 1] + p)):
        if g is not w:
            g.f = [q[::-1] for q in g.f]
        m.put(g, n, art=lambda t: (pearl(t), coat(t, t.soft(t.x - .17)), coat(t, t.soft(.010 - np.abs(t.x - .135)))))
    m.engine(p + A(0, .20, .022), .048, .15, bone=n, plume=.9, seg=14)


for n, p in F.items():
    fighter(n, p)
    q = A(*p)
    m.beam('b' + n, q + A(0, -.30, 0), q + A(0, -2.6, -.10), .055, parent=n)
m.halo('hit', (0, -6.6, 1.45), .75, c='#ffcf90', disc=.35)
m.halo('hit2', (0, -6.5, 1.45), 1.1, c='#ffb060', w=.05, a=.6)
m.halo('pad', (-.21, .16, 1.42), .24, d=(0, 0, 1), parent='ship', w=.12)
m.halo('pad2', (-.21, -.42, 1.42), .24, d=(0, 0, 1), parent='ship', w=.12)
m.bubble((1.28, 2.15, 1.12), (0, .05, 1.35))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(116, 2.6, .05, {29: {'fa': dict(loc=(0, 0, .05)), 'fb': dict(loc=(0, 0, 0)), 'mast': (0, 0, 40)}, 58: {'fa': dict(loc=(0, 0, .0)), 'fb': dict(loc=(0, 0, .05)), 'mast': (0, 0, 0)}, 87: {'fa': dict(loc=(0, 0, .04)), 'mast': (0, 0, -40)}})
Q = lambda x, y, z, rx, ry, rz: dict(loc=(x, y, z), rot=(rx, ry, rz))
m.fly('attack', 96, {
    10: {'ship': dict(rot=(-5, 9, -9), loc=(.05, .22, .08)), 'fa': Q(0, .05, .12, -6, 0, 0), 'fb': Q(0, .02, .02, 0, 0, 0)},
    18: {'ship': dict(rot=(2, 0, 0), loc=(0, .02, .02)), 'fa': Q(.12, -1.2, .30, -8, 0, 0), 'fb': Q(0, .05, .14, -6, 0, 0)},
    27: {'ship': dict(rot=(0, 0, 0), loc=(0, .04, .02)), 'fa': Q(.80, -2.9, .25, 4, 24, -14), 'fb': Q(-.05, -1.7, .38, -6, -10, 0)},
    34: {'fa': Q(.62, -3.4, .10, 4, 0, -10), 'fb': Q(-.30, -3.2, .30, 6, -20, 12)},
    41: {'fa': Q(.70, -3.7, .20, -8, -20, -6), 'fb': Q(-.20, -3.9, .10, 4, 0, 8)},
    50: {'fa': Q(1.5, -3.6, .85, -10, -50, 110), 'fb': Q(-.55, -4.3, .35, -10, 25, -10)},
    59: {'fa': Q(1.9, -1.9, 1.05, 0, -20, 175), 'fb': Q(-1.5, -3.9, .95, -8, 50, -115)},
    70: {'ship': dict(rot=(1, -2, 0), loc=(0, .02, 0)), 'fa': Q(1.0, 1.4, .85, 4, -30, 265), 'fb': Q(-1.6, -1.2, 1.15, 0, 20, -185)},
    81: {'fa': Q(.05, .55, .35, 4, 0, 355), 'fb': Q(-.6, 1.5, .75, 4, 30, -300)},
    90: {'fa': Q(0, 0, .05, 0, 0, 360), 'fb': Q(0, .12, .20, 2, 0, -358)},
    96: {'fa': Q(0, 0, 0, 0, 0, 360), 'fb': Q(0, 0, 0, 0, 0, -360)},
}, jet={10: .7, 18: 1.4, 34: 1., 60: .8}, lid={10: 14, 24: 10, 36: -5, 60: 0}, look={10: (0, 8), 27: (4, 0), 50: (6, 10), 70: (4, -12), 88: (0, 0)},
    fxk={'pad2': {2: 0, 10: 1.1, 20: 0}, 'pad': {10: 0, 18: 1.1, 28: 0}, 'bfa': {30: 0, 34: (1, 1, 1), 39: (.8, 1, .8), 44: (.02, 1, .02), 45: 0}, 'bfb': {37: 0, 41: (1, 1, 1), 46: (.8, 1, .8), 51: (.02, 1, .02), 52: 0},
         'hit': {32: 0, 37: .8, 44: 1.1, 54: 0}, 'hit2': {40: 0, 48: 1.05, 58: 0}}, hit=35)
m.guard(62, extra={'mid': {'mast': (12, 0, 0)}, 'full': {'mast': (12, 0, 0)}})
m.arrive(64)

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='attack', frame=13, yaw=36, pitch=24, zoom=1.14, shift=(-.04, -.04)))

"""Dawnkeel, Flagship of the Dawn Yard: the sign of the yard built as a ship. A long keel with a ram, three decks of lit windows, and behind them an arch like
the rising sun whose five rays are its engines. In the attack the five fires hand their light forward to the ram: one calm lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

m = Ship('dawnkeel', 'Dawnkeel, Flagship of the Dawn Yard', centre=(0, .1, 1.45), level=8, atk=3000, defense=2700,
         lore='The yard laid one keel for every morning, and this was the last. Where it hangs above the horizon the night shift goes home, and nobody asks who won.')

h = hull([(-2.05, .26, 1.18, .20, .28), (-1.4, .43, 1.18, .33, .40), (-.4, .58, 1.27, .38, .45), (.75, .56, 1.45, .36, .40), (1.75, .34, 1.74, .25, .25)], nose=.16, tail=.07, n=2.4, m=1.7, N=78, K=36, lip=.07)
FR = (-1.22, -.86, -.42, .02, .46, .90, 1.30)


def deck(t):
    on = (t.x > 0) * 1.
    for q in (-1.06, -.64, .24):
        hatch(t, t.y - q, t.x - .37, .20, .15, on)
    hatch(t, t.y + .20, t.x - .42, .26, .20, on, colour=ORANGE)
    for q in (.62, .76):
        vents(t, t.y - q, t.x - .36, .14, 3, .038, on)
    x, y, see = flat(t, 'top')
    d = way(t.y, t.x, [(-1.55, .13), (.4, .13)])
    windows(t, t.y, t.x - .235, .028, .062, seed=9, on=on * t.soft(t.y + .84) * t.soft(.88 - t.y))


m.put(h, art=livery(win=(-1.30, 1.25, .160, .040, .084), frames=FR, rails=(.29, .52), belt=.065, extra=deck, coatfn=chevron(1.52, 1.5, (.11, .19), .04)))
m.eye((0, -1.74, 1.27), .37, pitch=24, lid=21, low=24, mood=15, hood=.95)

# the ram
ram = tube([(0, -1.30, .93), (0, -1.95, .84), (0, -2.45, .92), (0, -2.86, 1.08)], [(.17, .17), (.145, .15), (.085, .10), (.022, .026)], 28, 9).use('bone').surface('smooth').paint(PEARL)


def ramart(t):
    pearl(t, .2)
    coat(t, t.soft(t.z - 1.20))
    coat(t, t.band(t.z, 1.10, .05))
    for q in (.42, .74, 1.0):
        seam(t, t.band(t.z, q, .013))
    windows(t, t.z, t.x - np.sign(t.x) * .145 + 9 * (np.abs(t.y) > .06), .022, .06, on=t.soft(t.z - .45) * t.soft(.95 - t.z))


m.put(ram, art=ramart)

# two upper decks
c1 = hull([(-.42, .24, 1.70, .20, .20), (.15, .37, 1.76, .27, .26), (.85, .37, 1.88, .27, .26), (1.52, .22, 2.05, .19, .20)], nose=.26, tail=.12, n=2.3, m=1.7, N=46, K=26, B=12, lip=.05)
c2 = hull([(.16, .15, 2.10, .15, .16), (.55, .235, 2.15, .20, .18), (1.02, .23, 2.24, .19, .18), (1.42, .14, 2.35, .13, .14)], nose=.28, tail=.14, n=2.2, m=1.7, N=36, K=22, B=10, lip=.04)
m.put(c1, art=livery(win=(-.22, 1.34, .110, .036, .072), frames=(-.02, .42, .84), rails=(.25,), belt=.045, mark=(-.08, .36), coatfn=chevron(1.44, 1.5, (.08,), .035)))
m.put(c2, art=livery(win=(.28, 1.30, .085, .032, .064), frames=(.50, .86), belt=.04, num=('08', 0, .64, .17), coatfn=chevron(1.28, 1.5, ())))

# the arch: half a sun
R, C, TL = (1.48, 1.34), (0, 1.12, 1.62), -16
SG = [(-14, .23), (38, .18), (90, .21), (142, .18), (194, .23)]
arch = hoop(R, [.34, .50, .60, .66, .60, .50, .34], .15, C, tilt=TL, seg=84, K=14, a0=-22, a1=202, tip=.05)
RM = sum(R) / 2


def archart(t):
    pearl(t, .1)
    a = np.degrees(t.x / RM)
    out = t.z > 0
    lo = -np.interp(np.abs(a), (0, 37, 75, 112), (.33, .30, .25, .17))
    e = t.y - lo                                                          # from the front edge
    coat(t, t.soft(.105 - e))
    t.light(.4, t.band(e, .07, .03, .012))
    seam(t, t.band(e, .105, .013))
    windows(t, t.x, e - .165, .030, .068, seed=4, on=t.soft((96 - np.abs(a)) / 60))
    for q, r in SG:
        q = q - 90
        coat(t, t.soft(.15 - np.abs(t.x - np.radians(q) * RM) + .20 * (t.y + .02)) * t.soft(e - .21))
    for q in (-90, -64, -39, -13, 13, 39, 64, 90):
        seam(t, t.band(t.x, np.radians(q) * RM, .013) * t.soft(e - .11))
        hatch(t, t.x - np.radians(q + 6.5) * RM, t.y - .10, .13, .11, on=out * 1.)
    seam(t, t.band(e, .215, .011))


m.put(arch, art=archart)
from math import cos, sin, radians
for q, r in SG:
    p = A(R[0] * cos(radians(q)), 0, R[1] * sin(radians(q)))
    k = radians(TL)
    p = A(p[0], p[1] * cos(k) - p[2] * sin(k), p[1] * sin(k) + p[2] * cos(k)) + A(*C)
    m.engine(p + A(0, .20, 0), r, r * 3.4, d=(0, cos(radians(-10)), .12))
m.engine((0, 1.78, 1.76), .21, .5, plume=.8)

# the arms that carry the arch
arm = wing([(.36, .70, 1.46), (.80, .86, 1.38), (1.42, 1.16, 1.26)], [(.50, .42), (.30, .28), (.20, .20)], [.20, .14, .11], tip=0, N=26, K=16)


def armart(t):
    pearl(t)
    seam(t, t.band(t.x, .32, .013)); seam(t, t.band(t.x, .72, .013)); seam(t, t.band(t.y, .10, .013))
    coat(t, t.soft(.045 - np.abs(t.x + t.y * .5 - .55))); coat(t, t.soft(.018 - np.abs(t.x + t.y * .5 - .64)))
    hatch(t, t.x - .20, t.y + .08, .13, .13, on=(t.z > 0) * 1.)


m.put(arm, mirror=True, art=armart)
py = wing([(0, 1.12, 2.40), (0, 1.32, 2.62), (0, 1.48, 2.90)], [(.22, .22), (.15, .16), (.17, .17)], [.12, .09, .10], up=(1, 0, 0), tip=0, N=16, K=12)
m.put(py, art=bladework(.5, tipcoat=0, seams=(.2,)))

# effects
TIP = (0, -2.88, 1.09)
m.beam('lance', TIP, (0, -7.0, 1.55), .24)
m.halo('g0', (0, -2.98, 1.10), .34, w=.12, disc=.25)
m.halo('g1', (0, -3.25, 1.13), .62, w=.07, a=.7)
m.halo('hit', (0, -6.9, 1.55), 1.0, c='#ffcf90', disc=.35)
m.halo('hit2', (0, -6.8, 1.55), 1.5, c='#ffb060', w=.05, a=.6)
m.halo('sun', (0, .95, 1.66), 1.02, d=(0, -1, .28), parent='ship', c='#ffc878', w=.05, a=.75, disc=.10)
m.bubble((2.1, 3.0, 1.85), (0, -.1, 1.72))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(130, 2.6, .05)
m.fly('attack', 86, {
    16: {'ship': dict(rot=(-9, 14, -20), loc=(.14, .45, .16))},
    30: {'ship': dict(rot=(2, -6, 5), loc=(0, .24, .10))},
    38: {'ship': dict(rot=(4, 0, 0), loc=(0, .10, .05))},
    44: {'ship': dict(rot=(2, 0, 0), loc=(0, .26, .06))},
    60: {'ship': dict(rot=(1, 2, 0), loc=(0, .22, .04))},
    74: {'ship': dict(rot=(0, 0, 0), loc=(0, .06, 0))},
}, jet={16: .5, 28: 1.7, 40: .7, 46: 1.5, 62: 1.}, lid={16: 14, 32: 12, 43: -6, 62: -2, 74: 0}, look={16: (0, 12), 32: (0, 0)},
    fxk={'sun': {14: 0, 28: 1, 34: 1.04, 42: 0}, 'g0': {28: 0, 40: 1.15, 58: .9, 66: 0}, 'g1': {32: 0, 44: 1.1, 56: .8, 64: 0},
         'lance': {37: 0, 43: (.75, 1, .75), 50: (1, 1, 1), 57: (.9, 1, .9), 65: (.02, 1, .02), 66: 0}, 'hit': {41: 0, 48: 1, 58: 1.1, 68: 0}, 'hit2': {44: 0, 54: 1, 66: 1.15, 73: 0}}, hit=43)
m.guard(66)
m.arrive(66, far=(0, 8.5, 4.2))

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='idle', frame=0, yaw=36, pitch=16, zoom=1.32))

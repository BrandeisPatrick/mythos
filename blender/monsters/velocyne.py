"""Velocyne, Interceptor of the Dawn Yard: a needle with two sickle wings that reach forward past its nose, two engines close together at the back. In the attack
the sickles close like tongs and throw two short crescents of light."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

m = Ship('velocyne', 'Velocyne, Interceptor of the Dawn Yard', centre=(0, .15, 1.08), level=4, atk=1800, defense=1100, attribute='WIND',
         lore='The yard was asked for something fast and drew the wings the wrong way round on purpose. It arrives before the order to send it.')

h = hull([(-.82, .17, 1.02, .14, .15), (-.4, .235, 1.04, .19, .19), (.15, .25, 1.09, .19, .17), (.72, .19, 1.17, .14, .12)], nose=.2, tail=.08, n=2.2, m=1.7, N=52, K=26, B=14, lip=.045)


def deck(t):
    vents(t, t.y - .36, t.x - .20, .09, 4, .036, on=(t.x > 0) * 1.)


m.put(h, art=livery(win=(-.34, .42, .105, .030, .064), frames=(-.26, .02, .28, .50), rails=(.19,), belt=.042, mark=(-.03, .24), extra=deck, coatfn=chevron(.62, 1.5, (.07,), .035)))
m.eye((0, -.70, 1.07), .215, pitch=22, lid=20, low=24, mood=17, hood=.50)

# the sickles: root at the stern, tip far in front
m.bone('wing.L', (.18, .36, 1.10), (.75, .30, 1.12), 'ship')
m.mirror_bones()
w = wing([(.14, .34, 1.10), (.50, .30, 1.13), (.84, -.10, 1.13), (.93, -.72, 1.06), (.74, -1.24, .98)], [(.24, .28), (.23, .23), (.175, .165), (.11, .10), (.035, .03)], [.11, .09, .075, .055, .03],
         tip=.06, N=52, K=16, curl=True)


def sickle(t):
    pearl(t)
    lo = np.interp(t.x, (0, .36, .85, 1.5, 2.1), (.24, .24, .30, .20, .05))
    x, y, see = flat(t, 'top')
    ax = np.abs(t.wx)
    coat(t, t.soft(-.42 - t.wy))                                          # the tip
    coat(t, t.soft(.020 - np.abs(t.wy + .33)))
    d = way(ax, t.wy, [(.30, .10), (.52, .06), (.69, -.16), (.735, -.42)])
    seam(t, t.soft(.006 - np.abs(d)) * t.soft(t.wy + .30), .5)
    d = way(ax, t.wy, [(.30, .38), (.62, .36), (.93, .10), (1.05, -.30)])
    seam(t, t.soft(.006 - np.abs(d)) * t.soft(t.wy + .30), .5)
    for q in (.52,):
        seam(t, t.band(ax, q, .012) * t.soft(t.wy - .02))
    number(t, x - .68 * np.sign(x), y + .13, .155, '02', BLUE, on=see * t.soft(.21 - np.abs(np.abs(x) - .68)))
    hatch(t, ax - .42 + .0, t.wy - .28, .11, .09, on=(t.z > 0) * 1.)


m.put(w, 'wing.L', mirror=True, art=sickle)
m.engine((.135, .68, 1.17), .125, .46, mirror=True)
fin = wing([(0, .40, 1.24), (0, .56, 1.42), (0, .82, 1.60)], [(.20, .16), (.13, .11), (.05, .05)], [.06, .05, .03], up=(1, 0, 0), tip=.2, N=22, K=10)
m.put(fin, art=bladework(.6, tipcoat=.42, seams=(.13,)))

for i, q in enumerate((.74, -.74)):
    m.beam(f'beam{i}', (q, -1.30, .98), (q * .25, -6.2, 1.4), .085, parent='wing.L' if q > 0 else 'wing.R')
    m.halo(f'ring{i}', (q, -1.38, .98), .17, parent='wing.L' if q > 0 else 'wing.R', w=.14)
m.halo('hit', (0, -6.2, 1.4), .6, c='#ffcf90', disc=.35)
m.bubble((1.28, 1.35, .82), (0, -.10, 1.12))

m.stance({'ship': dict(rot=(-4, 0, 0))})
flap = lambda a, z=0: both('wing', 0, a, z, )
m.idle(84, 7, .05, {21: flap(-3), 42: flap(3), 63: flap(-2)})
m.fly('attack', 62, {
    10: {'ship': dict(rot=(-8, 48, -30), loc=(.34, .40, .22)), **flap(-10, 8)},
    20: {'ship': dict(rot=(8, -30, 12), loc=(-.14, -.05, .06)), **flap(6, -2)},
    26: {'ship': dict(rot=(4, 0, 0), loc=(0, -.25, .02)), **flap(2, -7)},
    30: {'ship': dict(rot=(-2, 0, 0), loc=(0, -.05, .04)), **flap(-6, -4)},
    38: {'ship': dict(rot=(0, 0, 0), loc=(0, -.10, .02)), **flap(0, -5)},
    48: {'ship': dict(rot=(-2, 5, 0), loc=(0, .06, .02)), **flap(-3, 0)},
}, jet={10: .6, 20: 1.9, 28: 1.6, 44: .9}, lid={10: 12, 24: 8, 30: -6, 48: 0}, look={10: (0, 16), 20: (0, 0)},
    fxk={**{f'ring{i}': {18: 0, 27: 1.2, 36: 0} for i in (0, 1)}, **{f'beam{i}': {24: 0, 29: (.8, 1, .8), 34: (1, 1, 1), 42: (.02, 1, .02), 43: 0} for i in (0, 1)}, 'hit': {27: 0, 33: 1, 40: 1.2, 48: 0}}, hit=29)
m.guard(54, extra={'mid': flap(0, -9), 'full': flap(4, -11)})
m.arrive(50, extra={0: flap(-14, 16), 26: flap(-12, 10), 36: flap(5, -2)})

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='attack', frame=7, yaw=34, pitch=24, zoom=1.16, shift=(-.035, -.085)))

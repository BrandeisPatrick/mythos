"""Vigilette, Scout of the Dawn Yard: an egg of a hull that is nearly all eye, hung in one ring of a wing, with a feeler of a mast. The smallest of the fleet."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

m = Ship('vigilette', 'Vigilette, Scout of the Dawn Yard', centre=(0, .1, 1.02), level=3, atk=1300, defense=1500, attribute='WIND',
         lore='It flies ahead of the fleet and has never been hit, because it has never blinked at the wrong moment. The admirals see what it saw, one hour late.')

h = hull([(-.42, .30, 1.0, .27, .26), (-.1, .36, 1.0, .33, .29), (.25, .32, 1.03, .30, .24), (.62, .20, 1.08, .20, .16)], nose=.35, tail=.1, n=2.1, m=1.9, N=44)


def deck(t):
    vents(t, t.y - .20, t.x - .285, .085, 4, .034, on=(t.x > 0) * 1.)


m.put(h, art=livery(win=(-.16, .46, .125, .034, .070), frames=(.10, .30, .44), rails=(.21, .36), mark=(.24, .25), extra=deck,
                    coatfn=lambda t: t.soft(t.y - .44)))
m.eye((0, -.25, 1.06), .30, pitch=20, lid=27, low=30, mood=10)
m.engine((0, .66, 1.09), .17, .46)

# the ring of a wing, two short arms, the mast
R = .66


def band_(t):
    pearl(t, .1)
    a = t.x / R
    top = t.soft((.62 - np.abs(a)) * R)
    coat(t, top)
    x, y, see = flat(t, 'top')
    number(t, x, y + .29, .16, '01', PEARL_HI, on=see * (t.z > 0))
    for q in (.24, .30):
        t.paint(PEARL_HI, t.band(np.abs(t.x), q, .028) * (t.z > 0))
    for q in (-2.35, -1.57, -.78, .78, 1.57, 2.35):
        seam(t, t.band(t.x, q * R, .010))
    for q in (-2.0, 2.0):
        hatch(t, t.x - q * R, t.y, .20, .13, on=(t.z > 0) * 1.)
    windows(t, t.x, t.y + .085, .024, .06, on=(t.z < 0) * t.soft(1.5 - np.abs(a)))
    t.light(.5, t.band(t.y, -.125, .02, .01))


m.put(hoop(R, .30, .085, (0, .20, 1.04), tilt=-8), art=band_)
arm = wing([(.26, .20, 1.05), (.45, .20, 1.045), (.66, .20, 1.04)], [(.10, .12), (.075, .09), (.09, .10)], [.09, .07, .08], tip=0, N=10, K=12)
m.put(arm, mirror=True, art=bladework(.4, tipcoat=0))
m.bone('mast', (0, .34, 1.32), (0, .5, 1.75), 'ship')
mast = wing([(0, .36, 1.28), (0, .47, 1.60), (0, .66, 2.02)], [(.13, .13), (.07, .08), (.035, .04)], [.07, .05, .04], up=(1, 0, 0), tip=.05, N=24, K=10)
m.put(mast, 'mast', art=bladework(.8, stripes=((.42, .10),), tipcoat=0))
m.add(ball(.052, 18, 12).move(0, .66, 2.04).use(GLOW).paint('#ffc060'), 'mast')

m.beam('beam', (0, -.52, 1.16), (0, -6.2, 1.45), .13)
m.halo('ring', (0, -.75, 1.17), .34, w=.12)
m.halo('hit', (0, -6.2, 1.45), .55, c='#ffcf90', disc=.35)
m.bubble((.98, 1.15, .98), (0, .12, 1.05))

m.stance({'ship': dict(rot=(-4, 0, 0))})
m.idle(90, 6, .06, {22: {'mast': (6, 0, 0)}, 45: {'mast': (-4, 0, 3)}, 68: {'mast': (5, 0, 0)}})
m.fly('attack', 66, {
    12: {'ship': dict(rot=(-14, 26, -22), loc=(.16, .32, .16)), 'mast': (-12, 0, 0)},
    22: {'ship': dict(rot=(5, -14, 8), loc=(0, .05, .06)), 'mast': (14, 0, 0)},
    27: {'ship': dict(rot=(4, 0, 0), loc=(0, .02, .02)), 'mast': (-4, 0, 0)},
    31: {'ship': dict(rot=(-3, 0, 0), loc=(0, .20, .04)), 'mast': (-14, 0, 0)},
    46: {'ship': dict(rot=(-2, 3, 0), loc=(0, .14, .03)), 'mast': (4, 0, 0)},
}, jet={12: .5, 22: 1.6, 31: 1.3, 46: .9}, lid={12: 30, 22: 26, 27: -10, 44: -4, 56: 0}, look={12: (0, 14), 22: (0, 0)},
    fxk={'ring': {14: 0, 24: 1.1, 30: .7, 40: 0}, 'beam': {26: 0, 31: (.8, 1, .8), 37: (1, 1, 1), 42: (.6, 1, .6), 47: (.02, 1, .02), 48: 0}, 'hit': {29: 0, 34: 1, 42: 1.25, 49: 0}}, hit=31)
m.guard(56)
m.arrive(56, extra={0: {'mast': (30, 0, 0)}, 30: {'mast': (-18, 0, 0)}, 42: {'mast': (8, 0, 0)}})

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='attack', frame=8, yaw=34, pitch=16, zoom=1.4))

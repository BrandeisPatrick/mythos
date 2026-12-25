"""Corvantis, Corvette of the Dawn Yard: a long dagger of a hull under one high sail of a fin, its two engines carried out on swept arms, a twin gun on the foredeck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

lines(1.25)
m = Ship('corvantis', 'Corvantis, Corvette of the Dawn Yard', centre=(0, .1, 1.30), level=6, atk=2400, defense=1900,
         lore='A corvette has no room for fear, so the yard left it out of the drawings. The convoy sleeps on the nights when the tall white fin is behind it.')

h = hull([(-1.55, .20, 1.16, .16, .20), (-1.05, .30, 1.19, .24, .27), (-.3, .37, 1.26, .30, .32), (.6, .34, 1.37, .27, .28), (1.22, .22, 1.50, .19, .19)], nose=.16, tail=.06, n=2.3, m=1.7, N=64)


def deck(t):
    on = (t.x > 0) * 1.
    for q in (.50, .62):
        vents(t, t.y - q - .06, t.x - .30, .12, 3, .04, on)


m.put(h, art=livery(win=(-.92, .72, .135, .036, .078), frames=(-.34, .30), spine=(-1.0, .74, .15, .17), mark=(.13, .33), extra=deck,
                    coatfn=chevron(1.06, 1.5, (.10,))))
m.eye((0, -1.28, 1.24), .27, pitch=24, lid=13, low=19, mood=15, stern=True, hood=.62)

# the sail
SL = np.radians(27)                                                    # two sails in a V, so that their numbers can be read from the table
lean = lambda y, h: (.13 + h * np.sin(SL), y, 1.52 + h * np.cos(SL))
fin = wing([lean(.42, 0), lean(.56, .42), lean(.88, .82), lean(1.38, 1.12)], [(.44, .50), (.34, .34), (.24, .24), (.12, .09)], [.12, .10, .075, .045], up=(1, 0, 0), tip=.12, N=30, K=12)


def sail(t):
    pearl(t, .25)
    coat(t, t.soft(t.x - .88 + t.y * .5))
    coat(t, t.soft(.030 - np.abs(t.x - .77 + t.y * .5)))
    for q in (.22, .30):
        seam(t, t.band(t.x + t.y * .5, q, .011))
    seam(t, t.band(t.y, .20 - t.x * .08, .011) * t.soft(.3 - t.x))
    number(t, np.where(t.wx > 0, 1, -1) * np.where(t.n[:, 0] * t.wx > 0, 1, -1) * (t.wy - .66), t.x - .47, .25, '06', BLUE)
    windows(t, t.y, t.x - .14, .028, .066, on=t.soft(.15 - np.abs(t.y)))


m.put(fin, mirror=True, art=sail)

# arms and engines
arm = wing([(.20, .20, 1.33), (.55, .28, 1.36), (.98, .66, 1.19)], [(.34, .30), (.21, .22), (.15, .17)], [.15, .10, .08], tip=0, N=26, K=16)


def armart(t):
    pearl(t)
    coat(t, t.soft(.05 - np.abs(t.x + t.y * .4 - .46)))
    seam(t, t.band(t.x, .30, .011)); seam(t, t.band(t.y, .08, .011) * t.soft(.62 - t.x))
    hatch(t, t.x - .22, t.y + .06, .10, .10, on=(t.z > 0) * 1.)
    t.light(.4, t.band(t.y, t.y.min() + .06, .03, .015))


m.put(arm, mirror=True, art=armart)
m.engine((1.02, .70, 1.18), .20, .80, mirror=True, nose=True)
m.engine((0, 1.24, 1.51), .165, .36, plume=.8)
keel = wing([(0, .30, 1.02), (0, .46, .74), (0, .72, .52)], [(.30, .24), (.18, .17), (.09, .12)], [.09, .07, .05], up=(1, 0, 0), tip=.2, N=22, K=12)
m.put(keel, art=bladework(.6, tipcoat=.36))

# the twin gun
MUZ = m.turret('gun', (0, -.46, 1.545), 1.22)

for i, p in enumerate(MUZ):
    q = p[0]
    m.beam(f'beam{i}', p, (q * .5, -6.6, 1.55), .10, parent='gun')
    m.halo(f'ring{i}', p - A(0, .08, 0), .20, parent='gun', w=.14)
m.halo('hit', (0, -6.6, 1.55), .75, c='#ffcf90', disc=.35)
m.halo('hit2', (0, -6.5, 1.55), 1.1, c='#ffb060', w=.05, a=.6)
m.bubble((1.42, 1.85, 1.18), (0, .05, 1.42))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(110, 4, .05, {27: {'gun': (0, 0, 14)}, 55: {'gun': (0, 0, 14)}, 82: {'gun': (0, 0, -10)}})
m.fly('attack', 74, {
    13: {'ship': dict(rot=(-7, 52, -36), loc=(.30, .42, .14)), 'gun': (0, 0, 20)},
    24: {'ship': dict(rot=(4, -24, 8), loc=(-.04, .05, .05)), 'gun': (0, 0, -4)},
    29: {'ship': dict(rot=(3, 0, 0), loc=(0, 0, .02)), 'gun': (0, 0, 0)},
    33: {'ship': dict(rot=(0, 0, 0), loc=(0, .15, .03)), 'gun': dict(loc=(0, .10, 0))},
    40: {'ship': dict(rot=(1, 0, 0), loc=(0, .08, .02)), 'gun': dict(loc=(0, .03, 0))},
    43: {'ship': dict(rot=(-1, 0, 0), loc=(0, .20, .04)), 'gun': dict(loc=(0, .10, 0))},
    56: {'ship': dict(rot=(-1, 3, 0), loc=(0, .10, .02)), 'gun': dict(loc=(0, .01, 0))},
}, jet={13: .5, 24: 1.6, 33: 1.4, 52: .9}, lid={13: 18, 26: 12, 33: -4, 56: 0}, look={13: (0, 18), 24: (0, 0)},
    fxk={'ring0': {26: 0, 33: 1.2, 40: 0}, 'ring1': {36: 0, 43: 1.2, 50: 0},
         'beam0': {28: 0, 33: (.9, 1, .9), 38: (.8, 1, .8), 44: (.02, 1, .02), 45: 0}, 'beam1': {38: 0, 43: (.9, 1, .9), 48: (.8, 1, .8), 54: (.02, 1, .02), 55: 0},
         'hit': {31: 0, 36: .8, 42: .8, 47: 1.15, 56: 0}, 'hit2': {40: 0, 48: 1.1, 58: 0}}, hit=34)
m.guard(60, extra={'full': {'gun': (0, 0, 0)}})
m.arrive(62)

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='attack', frame=10, yaw=38, pitch=18, zoom=1.14, shift=(-.055, .01)))

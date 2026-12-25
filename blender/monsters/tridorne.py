"""Tridorne, Battle Cruiser of the Dawn Yard: a fork of three hulls. The middle one looks, the two long outer ones are guns from end to end; what they send
meets in front of the middle prong and goes on as one lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

lines(1.6)
m = Ship('tridorne', 'Tridorne, Battle Cruiser of the Dawn Yard', centre=(0, .2, 1.45), level=7, atk=2800, defense=2400, attribute='THUNDER',
         lore='The yard was asked for three warships and had steel for one. It built the one, and told it about the other two.')

h = hull([(-1.45, .34, 1.28, .26, .32), (-.8, .50, 1.33, .36, .42), (.1, .60, 1.44, .40, .44), (.95, .54, 1.56, .34, .36), (1.55, .36, 1.68, .24, .24)], nose=.2, tail=.08, n=2.3, m=1.7, N=52, K=28, lip=.065)


def deck(t):
    on = (t.x > 0) * 1.
    vents(t, t.y - .50, t.x - .42, .14, 5, .042, on)


m.put(h, art=livery(win=(-.72, 1.18, .165, .040, .084), frames=(-.60, .30), belt=.062, spine=(-1.0, 1.1, .20, .26), mark=(-.12, .46), extra=deck, coatfn=chevron(1.50, 1.4, (.12, .21), .04)))
m.helm((0, -1.22, 1.40), .78, .47, .43, slope=30, line=2, droop=.22, hood=.95,
       horns=[([(.42, -.12, .48), (.86, .45, .98), (1.16, 1.25, 1.42), (1.22, 2.25, 1.80)], .185, .075), ([(.62, -.05, -.02), (1.18, .42, .10), (1.62, .98, .30), (1.86, 1.62, .62)], .15, .065)],
       crest=([(0, -.18, .92), (0, .45, 1.32), (0, 1.15, 1.62)], .15, .07))

# the outer prongs
X = 1.12
pr = hull([(-2.45, .10, 1.10, .09, .10), (-1.7, .20, 1.12, .17, .19), (-.4, .29, 1.18, .24, .26), (.7, .30, 1.30, .25, .25), (1.45, .22, 1.44, .18, .18)], nose=.12, tail=.07, n=2.3, m=1.65, N=54, K=20, B=10, lip=.05)


def prong(t):
    on = (t.x > 0) * 1.
    x, y, see = flat(t, 'top')
    roof(t, t.soft(np.minimum(np.minimum(.17 - t.z, t.y + .40), .98 - t.y)) * on)
    number(t, x - np.sign(x) * X, y + .16, .27, '07', PEARL_HI, on=see)
    # the rail of the gun, sunk in the spine, with lamps in it
    r = t.soft(.045 - np.abs(np.abs(t.wx) - X)) * on * t.soft(-.42 - t.y) * t.soft(t.y + 1.88)
    t.paint(t.ramp(t.y, [(-2.1, '#6a4a9c'), (-1.8, '#d8783a'), (-1.5, '#e6c078'), (-1.0, '#8a90a6'), (-.5, '#5a6078')]), r).raise_(-.010, r)
    t.paint('#ffd890', r * t.soft(.018 - np.abs((t.y / .16) % 1 - .5) * .16))
    seam(t, (t.soft(.055 - np.abs(np.abs(t.wx) - X)) * on * t.soft(-.41 - t.y) * t.soft(t.y + 1.89) - r).clip(0, 1), .5)
    d = -1.92 - t.y - t.x * .9                                            # the bow in orange, an arrow that points back
    coat(t, np.maximum(t.soft(d), t.soft(.024 - np.abs(d + .10))) * on * (1 - r))


for q in (X, -X):
    g = pr.copy().move(q)
    m.put(g, art=livery(win=(-1.35, 1.10, .125, .034, .074), frames=(-.30,), belt=.05, coatfn=chevron(1.34, 1.4, (.10,), .036), extra=prong))

# three heads: a helm on every prong, like a pack on one leash
for q, n in ((X, 'a'), (-X, 'b')):
    m.helm((q, -2.10, 1.16), .62, .235, .225, slope=30, line=2, droop=.26, hood=.50, name=n,
           horns=[([(.40, -.10, .50), (.90, .42, 1.02), (1.25, 1.05, 1.50), (1.35, 1.85, 1.95)], .110, .05)])

# the yoke that joins them
yk = wing([(.36, .42, 1.46), (.72, .48, 1.42), (1.12, .60, 1.30)], [(.55, .50), (.42, .42), (.46, .46)], [.26, .19, .20], tip=0, N=24, K=18)


def yoke(t):
    pearl(t)
    ax = np.abs(t.wx)
    coat(t, t.soft(.06 - np.abs(ax + (t.wy - .5) * .3 - .74)))
    coat(t, t.soft(.020 - np.abs(ax + (t.wy - .5) * .3 - .62)))
    seam(t, t.band(t.wy, .30, .013)); seam(t, t.band(t.wy, .66, .013))
    windows(t, t.wx, t.wy - .12, .026, .062, on=(t.z > 0) * 1.)


m.put(yk, mirror=True, art=yoke)
m.engine((X, 1.52, 1.45), .25, .74, mirror=True)
m.engine((0, 1.70, 1.70), .27, .70)
m.engine((.60, .98, 1.46), .17, .56, mirror=True, nose=True)

# two raked blades
bl = wing([(1.20, .86, 1.44), (1.40, 1.12, 1.98), (1.56, 1.58, 2.52), (1.62, 2.24, 2.90)], [(.50, .50), (.36, .36), (.23, .23), (.07, .06)], [.14, .11, .08, .04], up=(1, 0, 0), tip=.10, N=30, K=11)


def blade(t):
    pearl(t, .2)
    coat(t, t.soft(t.x - 1.02 + t.y * .5)); coat(t, t.soft(.026 - np.abs(t.x - .90 + t.y * .5)))
    seam(t, t.band(t.x + t.y * .5, .22, .013)); seam(t, t.band(t.x + t.y * .5, .42, .013))
    windows(t, t.y, t.x - .32, .024, .060, on=t.soft(.12 - np.abs(t.y)))


m.put(bl, mirror=True, art=blade)
GUN = m.turret('gun', (0, .62, 1.90), 1.35)

# effects
P = (0, -3.05, 1.40)
for i, q in enumerate((X, -X)):
    m.beam(f'feed{i}', (q, -2.50, 1.10), P, .10)
    m.halo(f'ring{i}', (q, -2.62, 1.11), .24, w=.14)
m.bone('fx_seed', P, A(*P) + A(0, -.3, 0), 'root')
for r, c, a in ((.34, '#ff8a2c', .28), (.24, '#ffb050', .6), (.14, '#fff0c8', .98)):
    m.add(ball(r, 22, 14).move(*P).use('fx').paint(c, alpha=a), 'fx_seed')
m.beam('lance', P, (0, -7.0, 1.55), .22)
m.halo('hit', (0, -6.9, 1.55), 1.0, c='#ffcf90', disc=.35)
m.halo('hit2', (0, -6.8, 1.55), 1.45, c='#ffb060', w=.05, a=.6)
m.bubble((2.1, 2.85, 1.65), (0, -.20, 1.65))

m.stance({'ship': dict(rot=(-2, 0, 0))})
m.idle(124, 3, .05, {31: {'gun': (0, 0, 24)}, 62: {'gun': (0, 0, 10)}, 93: {'gun': (0, 0, -26)}})
m.fly('attack', 84, {
    15: {'ship': dict(rot=(-9, 42, -28), loc=(.20, .46, .20)), 'gun': (0, 0, 24)},
    27: {'ship': dict(rot=(4, -18, 6), loc=(0, .12, .08)), 'gun': (0, 0, 0)},
    35: {'ship': dict(rot=(4, 0, 0), loc=(0, .02, .04)), 'gun': (0, 0, 0)},
    42: {'ship': dict(rot=(-1, 0, 0), loc=(0, .24, .06)), 'gun': (0, 0, 0)},
    58: {'ship': dict(rot=(0, 2, 0), loc=(0, .20, .04)), 'gun': (0, 0, 0)},
}, jet={15: .5, 27: 1.6, 36: .8, 43: 1.5, 60: .9}, lid={15: 10, 30: 14, 41: -8, 60: 0}, look={15: (0, 14), 28: (0, 0)},
    fxk={**{f'ring{i}': {20: 0, 30: 1.2, 48: 1, 58: 0} for i in (0, 1)}, **{f'feed{i}': {26: 0, 32: (.8, 1, .8), 46: (1, 1, 1), 56: (.02, 1, .02), 57: 0} for i in (0, 1)},
         'seed': {29: 0, 38: 1., 42: 1.25, 54: .9, 62: 0}, 'lance': {36: 0, 41: (.8, 1, .8), 48: (1, 1, 1), 54: (.9, 1, .9), 61: (.02, 1, .02), 62: 0},
         'hit': {39: 0, 46: 1, 56: 1.1, 66: 0}, 'hit2': {42: 0, 52: 1, 63: 1.15, 70: 0}}, hit=41)
m.guard(64, extra={'mid': {'gun': (0, 0, 0)}})
m.arrive(66)

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='attack', frame=15, yaw=2, pitch=9, zoom=1.30, fov=42, shift=(-.07, .03)))

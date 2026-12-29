"""Ripe Tomato: one great tomato, cut into thick slices that still stand together."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('tomato', 'Ripe Tomato', [cap_(False), (slice_(), dict(at=(.05, -.13), tilt=(4, 0))), (slice_(name='tomato', seed=1), dict(at=(-.05, -.30), tilt=(8, 2), up=.03)), (cap_(True), dict(at=(.0, .18), tilt=(-15, 0), up=.05))], role='small', attribute='WATER', type='Food', level=2, atk=1300, defense=1000, accent='#ff5a3a', range='melee', reach=3.0,
          lore='It took the whole of August to get this red, and one good knife to show it.')
W = 2 * math.pi / 96
m.act('idle', 96, lambda f: (0, 0, 0, .9 * math.sin(W * f), 1.3 * math.sin(W * f + 1.3), 1.5 * math.sin(W * f)), press=lambda f: 20 + 26 * math.sin(W * f), cycles=4, loop=True, step=4)
m.act('summon', 64, drop={0: (3.1, 1), 1: (3.4, 8), 2: (3.6, 14), 3: (3.8, 21)})
D = 2.2
m.bone('fx_splash', (0, -D - .9, .05), (0, -D - .9, .4), 'root')
sp = []
for i in range(9):
    a = 2 * math.pi * i / 9 + .2; c = np.array((math.cos(a), math.sin(a), 0)); h = (1.0, .6, .8)[i % 3]; b = np.array((0, -D - .9, .05)); sp.append(tube([b + c * .15, b + c * .55 + (0, 0, h * .45), b + c * .95 + (0, 0, h * .9), b + c * 1.25 + (0, 0, h * .95)], [.13, .11, .07, .12], 10, 5, sharp=180))
g = join(sp); g.paint('#c91a12').tint('#ff7a4a', smoothstep(g.v[:, 2], .3, 1.0)); m.add(g.use('fx'), 'fx_splash', fx=True)
lag = lambda f, i: float(np.interp(f, [0, 8, 13, 22 + 1.6 * (3 - i), 28 + 1.6 * (3 - i), 38, 48], [0, 0, 0, 0, 1, 1, 0]))
m.act('attack', 68, curve_((0, ZERO), (9, (0, .30, 0, -8, 0, 0)), (13, (0, .34, 0, -10, 0, 0)), (21, (0, -D * .6, 1.3, 10, 0, 0)), (25, (0, -D * .88, 1.0, 20, 0, 0)), (29, (0, -D, 0, 6, 0, 0)), (40, (0, -D, 0, 0, 0, 0)), (49, (0, -D * .45, .5, -6, 0, 0)), (57, ZERO), (68, ZERO)),
      press=lambda f: float(np.interp(f, [0, 6, 12, 15, 26, 29, 34, 38], [0, 120, 150, 0, 0, 110, 60, 0])), free=lambda i, f: (0, -(.30 + .28 * i) * lag(f, i), -.10 * i * lag(f, i), 9 * i * lag(f, i), 0, 0) if i and 22 <= f < 46 else None, hit=29, sharp_=range(18, 38), fx=[dict(bone='fx_splash', start=28, peak=35, hold=37, end=46)])
m.act('defend', 58, curve_((0, ZERO), (5, (0, .08, .10, -3, 0, 0)), (10, (0, .0, 0, 0, 0, 0)), (58, ZERO)), free=lambda i, f: (lambda k: (-m.L[i]['at'][0] * k, -m.L[i]['at'][1] * k, -(0, 0, .03, .10)[i] * k, -(0, 4, 8, -15)[i] * k, 0, 0))(float(np.interp(f, [4, 9, 44, 51], [0, 1, 1, 0]))) if i and 4 <= f < 53 else None, guard=(9, 44), sharp_=range(4, 14))
u = lambda f, a, b=15: float(smoothstep(f, a, a + b))
m.act('defeat', 58, curve_((0, ZERO), (7, (0, .1, 0, -5, 3, 0)), (13, ZERO), (58, ZERO)), free=lambda i, f: None if f < 12 or not i else ((0, .25, -.45, .9)[i] * u(f, 12 + (3 - i) * 2), (0, -.75, -1.5, -2.0)[i] * u(f, 12 + (3 - i) * 2), (0, -.28, -.62, -1.02)[i] * u(f, 15 + (3 - i) * 2), (0, 18, 14, 40)[i] * u(f, 12 + (3 - i) * 2), (0, 0, 0, 25)[i] * u(f, 12), (0, 10, -20, 60)[i] * u(f, 12)), stay=True)
if __name__ == '__main__':
    m.done(yaw=20, pitch=20, zoom=1.2, fov=36)

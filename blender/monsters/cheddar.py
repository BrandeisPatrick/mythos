"""Aged Cheddar: a block of it, and the slice just cut from it, so warm that its corners run."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('cheddar', 'Aged Cheddar', [(block_(aged=True), dict(turn=20)), (cheese_(aged=True), dict(turn=65))], pivot=.3, role='small', attribute='LIGHT', type='Food', level=2, atk=1200, defense=1200, accent='#ffc23a', range='melee', reach=3.0,
          lore='Two winters in the cellar taught it patience; one minute of heat and it gives everything.')
W = 2 * math.pi / 96
m.act('idle', 96, lambda f: (0, 0, .03 * math.sin(W * f), 1.5 * math.sin(W * f), 1.5 * math.sin(W * f + 1.6), 0), bend=lambda i, j, f: 11 * math.sin(W * f + j * 1.57), cycles=4, loop=True, step=4)
m.act('summon', 64, drop={0: (3.3, 1), 1: (3.9, 12)}, bend=lambda i, j, f: float(np.interp(f, [0, 23, 29, 36, 46], [36, 44, -10, 6, 0])), sharp_=range(12, 40))
D = 2.3
# the block pushes forward, the slice leaves it, flies on and folds itself over whoever stands there
to = curve_((14, (0, 0, 0, 0, 0, 0)), (20, (0, -.35, .75, -14, 0, 0)), (25, (0, -1.3, .75, 14, 0, 0)), (29, (0, -1.75, .05, 24, 0, 0)), (37, (0, -1.75, -.15, 16, 0, 0)), (46, (0, -.7, .70, -14, 0, 0)), (54, (0, 0, .02, 0, 0, 0)))
m.act('attack', 70, curve_((0, ZERO), (9, (0, .30, 0, -8, 0, 0)), (13, (0, .34, 0, -10, 0, 0)), (22, (0, -D * .6, .55, 10, 0, 0)), (28, (0, -D * .75, 0, 4, 0, 0)), (38, (0, -D * .75, 0, 0, 0, 0)), (49, (0, -D * .3, .35, -4, 0, 0)), (57, ZERO), (70, ZERO)),
      free=lambda i, f: tuple(to(f)) if i and 15 <= f < 54 else None, bend=lambda i, j, f: float(np.interp(f, [0, 8, 14, 23, 28, 38, 46, 54], [0, -10, -12, 58, -34, -30, 22, 0])), hit=29, sharp_=range(14, 40))
m.act('defend', 58, curve_((0, ZERO), (5, (0, .05, .08, -3, 0, 0)), (10, ZERO), (58, ZERO)), press=lambda f: float(np.interp(f, [0, 5, 9, 14, 43, 47], [0, -20, 120, 70, 70, 0])), bend=lambda i, j, f: float(np.interp(f, [0, 5, 10, 44, 51], [0, 26, -30, -30, 0])), guard=(9, 44), sharp_=range(4, 14))
u = lambda f, a, b=15: float(smoothstep(f, a, a + b))
m.act('defeat', 56, curve_((0, ZERO), (7, (0, .1, 0, -5, 3, 0)), (13, ZERO), (56, ZERO)), free=lambda i, f: None if f < 11 or not i else (.25 * u(f, 11, 24), -1.35 * u(f, 11, 24), -.62 * u(f, 16, 18), 20 * u(f, 11, 12) - 16 * u(f, 24, 12), 0, 16 * u(f, 12)), bend=lambda i, j, f: float(np.interp(f, [0, 10, 22, 40], [0, 6, 20, 46])), stay=True)
if __name__ == '__main__':
    m.done(yaw=20, pitch=18, zoom=1.2, fov=34)

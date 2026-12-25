"""Crisp Lettuce: a handful of leaves, just washed."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('lettuce', 'Crisp Lettuce', [(salad_(), dict(up=.10)), (salad_(4, 9), dict(turn=38, up=-.10))], pivot=.1, role='normal', attribute='EARTH', type='Food', level=2, atk=700, defense=1300, accent='#a8d84a', range='melee', reach=3.0,
          lore='Picked behind the kitchen with the dew still on it, and it snaps when you break it.')
m.stance({b: tuple(np.array((d[1], -d[0], 0)) * (20, 46)[i]) for i, l in enumerate(m.L) for b, d in l['flaps']})      # an open head: the outer leaves lean out, the inner ones stand
W = 2 * math.pi / 96
m.act('idle', 96, lambda f: (0, 0, .03 * math.sin(W * f), 1.2 * math.sin(W * f), 1.2 * math.sin(W * f + 1.6), 3 * math.sin(W * f)), bend=lambda i, j, f: 7 + 7 * math.sin(W * f + j * 1.26), cycles=4, loop=True, step=4)
m.act('summon', 58, drop={0: (2.9, 1), 1: (3.2, 5)}, drive=curve_((0, (0, 0, 0, 0, 0, -120)), (20, (0, 0, 0, 0, 0, -14)), (32, ZERO), (58, ZERO)), bend=lambda i, j, f: float(np.interp(f, [0, 14, 18, 24, 32, 42], [44, 48, -12, 26, 4, 7])), sharp_=range(12, 34))
D = 2.4
m.act('attack', 68, curve_((0, ZERO), (9, (0, .35, -.02, -8, 0, -50)), (13, (0, .40, .0, -10, 0, -60)), (21, (0, -D * .55, 1.3, 16, 0, 90)), (29, (0, -D, .35, 12, 0, 250)), (36, (0, -D, .10, 2, 0, 310)), (43, (0, -D + .1, .05, 0, 0, 330)), (52, (0, -D * .4, .7, -8, 0, 352)), (60, (0, 0, 0, 0, 0, 360)), (68, (0, 0, 0, 0, 0, 360))), bend=lambda i, j, f: float(np.interp(f, [0, 8, 14, 22, 28, 32, 40, 52, 60], [7, 50, 58, 34, -26, 24, 4, 20, 7])), hit=29, sharp_=range(16, 40))
m.act('defend', 58, curve_((0, ZERO), (6, (0, 0, .15, 0, 0, 20)), (10, (0, 0, .05, 0, 0, -10)), (44, (0, 0, .05, 0, 0, -10)), (52, ZERO), (58, ZERO)), bend=lambda i, j, f: float(np.interp(f, [0, 4, 10, 44, 50], [7, -12, 74, 72, 7])), guard=(9, 44))
m.act('defeat', 54, curve_((0, ZERO), (7, (0, 0, .35, 0, 0, 20)), (20, (0, 0, -.02, 0, 0, 34)), (54, (0, 0, -.04, 0, 0, 36))), bend=lambda i, j, f: float(np.interp(f, [0, 7, 20, 30], [7, 40, -14, -10])), stay=True)
if __name__ == '__main__':
    m.done(yaw=20, pitch=26, zoom=1.2, fov=34)

"""Crispy Fillet: a whole fillet, breaded and fried until it rings."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('fillet', 'Crispy Fillet', [(fish_(), dict(turn=22)), (lemon_(), dict(at=(-.20, -.14), up=.055, tilt=(3, -2)))], pivot=.25, role='normal', attribute='WATER', type='Food', level=3, atk=1300, defense=900, accent='#ffc86a', range='melee', reach=3.0,
          lore='It came up with the morning boat, and by noon you hear it crackle.')
m.steams([(-.8, -.3, .4), (.6, .2, .4)], 1.3)
W = 2 * math.pi / 96
m.act('idle', 96, lambda f: (0, 0, .02 * math.sin(W * f), 1.2 * math.sin(W * f + 1), 1.6 * math.sin(W * f), 2 * math.sin(W * f)), bend=lambda i, j, f: 4 * math.sin(W * f + j * 2.6), cycles=4, loop=True, step=4, fx=m.puffs((0, 4), (1, 46)))
m.act('summon', 54, drop={0: (3.5, 1), 1: (4.2, 9)}, drive=curve_((0, (0, 0, 0, 0, -20, -30)), (17, (0, 0, 0, 0, -7, 0)), (20, (0, 0, 0, 0, 5, 0)), (24, (0, 0, 0, 0, -2, 0)), (28, ZERO), (54, ZERO)), sharp_=range(14, 30), fx=m.puffs((0, 9), (1, 10)))
D = 2.5
m.act('attack', 68, curve_((0, ZERO), (9, (0, .40, .0, -14, 0, 0)), (13, (0, .45, .05, -18, 0, -10)), (21, (0, -D * .5, 1.7, 40, 0, 60)), (25, (0, -D * .85, 1.4, 25, 0, 70)), (29, (0, -D, .0, 0, 0, 66)), (32, (0, -D, .22, -4, 0, 62)), (36, (0, -D, 0, 0, 0, 60)), (42, (0, -D + .1, 0, 0, 0, 56)), (51, (0, -D * .4, .9, -12, 0, 20)), (59, ZERO), (68, ZERO)), bend=lambda i, j, f: float(np.interp(f, [0, 10, 14, 24, 29, 34, 40], [0, 16, 20, -26, 14, -4, 0])), hit=29, sharp_=range(18, 38))
m.act('defend', 58, curve_((0, ZERO), (6, (0, .05, .50, -25, 0, -12)), (10, (0, -.10, .72, 78, 0, -24)), (13, (0, -.10, .70, 82, 0, -24)), (44, (0, -.10, .72, 80, 0, -24)), (52, (0, 0, .05, 6, 0, 0)), (55, ZERO), (58, ZERO)), guard=(9, 44))
m.act('defeat', 54, curve_((0, ZERO), (8, (0, .1, .55, 0, 14, 10)), (17, (.2, -.3, 0, 0, -5, 34)), (22, (.22, -.35, .06, 0, 3, 38)), (27, (.24, -.38, 0, 0, 0, 40)), (54, (.24, -.38, 0, 0, 0, 40))), bend=lambda i, j, f: float(np.interp(f, [0, 8, 17, 24], [0, -12, 10, -5])), stay=True)
if __name__ == '__main__':
    m.done(yaw=-6, pitch=30, zoom=1.2, fov=34)

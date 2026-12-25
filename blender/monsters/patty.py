"""Flame Patty: one hand-shaped patty off the open fire."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('patty', 'Flame Patty', [meat_()], pivot=.2, role='small', attribute='FIRE', type='Food', level=4, atk=1800, defense=1100, accent='#ff7a2e', range='melee', reach=3.0,
          lore='Over the open fire it sings, and the whole road knows that the kitchen is open.')
m.steams([(-.45, -.25, .35), (.5, .2, .35), (.0, .5, .35)], 1.5)
W = 2 * math.pi / 96
m.act('idle', 96, lambda f: (0, 0, .0, 1.2 * math.sin(W * f), 1.2 * math.sin(W * f + 1.6), 2 * math.sin(W * f)), press=lambda f: 30 * math.sin(2 * W * f) + 12 * math.sin(5 * W * f), cycles=4, loop=True, step=3, fx=m.puffs((0, 2), (1, 34), (2, 50)))
m.act('summon', 52, drop={0: (3.7, 1)}, drive=curve_((0, (0, 0, 0, 16, 8, -60)), (17, (0, 0, 0, 9, 4, -8)), (20, (0, 0, 0, -3, -2, 0)), (25, ZERO), (52, ZERO)), sharp_=range(14, 28), fx=m.puffs((0, 9), (1, 8), (2, 10)))
D = 2.6                                                                          # it throws itself like a disc
m.act('attack', 68, curve_((0, ZERO), (9, (0, .45, .15, -12, 0, -70)), (13, (0, .50, .22, -14, 0, -85)), (20, (0, -D * .45, 1.15, 14, 4, 170)), (28, (0, -D, .95, 24, 0, 500)), (31, (0, -D - .1, .70, 10, -8, 580)), (37, (0, -D + .25, .0, 0, 0, 660)), (43, (0, -D + .45, .0, 0, 0, 700)), (52, (0, -.8, .7, -10, 0, 716)), (59, (0, 0, 0, 0, 0, 720)), (68, (0, 0, 0, 0, 0, 720))), hit=28, step=1, fx=m.puffs((0, 12)))
m.act('defend', 58, curve_((0, ZERO), (6, (0, .05, .55, -30, 0, 0)), (10, (0, -.15, .92, 74, 0, 0)), (13, (0, -.15, .88, 80, 0, 0)), (28, (0, -.12, .90, 77, 2, 0)), (44, (0, -.12, .90, 77, -2, 0)), (52, (0, 0, .05, 8, 0, 0)), (55, ZERO), (58, ZERO)), guard=(9, 44))
m.act('defeat', 54, curve_((0, ZERO), (8, (0, .1, .5, -20, 10, 20)), (17, (.25, -.35, 0, 4, 5, 70)), (21, (.3, -.45, .10, -2, -4, 80)), (26, (.32, -.5, 0, 0, 0, 84)), (54, (.32, -.5, -.02, 0, 0, 84))), stay=True, fx=m.puffs((0, 14)))
if __name__ == '__main__':
    m.done(yaw=22, pitch=32, zoom=1.2, fov=34)

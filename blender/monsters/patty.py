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
D = 2.6                                                                          # up on its edge, spinning like a coin; then a hot disc that skims in on a curve, cuts, glances off, flips twice and lands sizzling
way = curve_((0, ZERO), (3, (0, .10, .42, 34, 0, 60)), (6, (0, .25, 1.02, 78, 0, 190)), (9, (.1, .34, .80, 48, 0, 330)), (12, (.45, .20, .34, 8, -10, 360)), (17, (1.05, -D * .30, .22, 2, -20, 360)), (22, (.95, -D * .66, .26, 3, -17, 360)), (28, (0, -D, .52, 8, -3, 360)))
off = curve_((28, (0, -D, .52, 8, -3, 0)), (31, (0, -D + .22, 1.30, -110, 0, 0)), (34, (0, -D + .45, 1.72, -330, 0, 0)), (37, (0, -D + .66, 1.18, -560, 0, 0)), (40, (0, -D + .80, 0, -720, 0, 0)), (42, (0, -D + .82, .07, -717, 0, 0)), (45, (0, -D + .84, 0, -720, 0, 0)), (52, (0, -D + .86, 0, -720, 0, 0)), (62, (0, -.10, 0, -720, 0, 0)), (68, (0, 0, 0, -720, 0, 0)))
spin = curve_((8, 0.), (13, 130.), (19, 480.), (28, 1060.), (32, 1200.), (40, 1350.), (52, 1390.), (62, 1440.), (68, 1440.))
m.act('attack', 68, lambda f: way(f) if f <= 28 else off(f), hit=28, step=1)


def steam_(f):
    """Three ribbons lie behind the disc while it flies; where it comes down they rise."""
    out = {}
    for k in range(3):
        a = 14 + 2 * k; b = 41 + 2 * k; at = way(min(max(f - 1.5, 0), 28)); lie = f < 37; size = float(np.interp(f, [a - 3, a + 2, 28, 33], [.001, .85, .85, .001]) if lie else np.interp(f, [b, b + 7, b + 11, 67], [.001, .75, .75, .001]))
        out[f'fx_st{k + 1}'] = dict(loc=(at[0] * .9, at[1] + 1.0, at[2] - .05) if lie else (0, -D + .84, 0), rot=(-86, 0, (k - 1) * 9) if lie else (0, 0, 0), scale=size) if f < 68 else dict(scale=.001)
    return out


m.lead('attack', lambda i, f: dict(rot=(0, 0, float(spin(f)))), steam_)
m.act('defend', 58, curve_((0, ZERO), (6, (0, .05, .55, -30, 0, 0)), (10, (0, -.15, .92, 74, 0, 0)), (13, (0, -.15, .88, 80, 0, 0)), (28, (0, -.12, .90, 77, 2, 0)), (44, (0, -.12, .90, 77, -2, 0)), (52, (0, 0, .05, 8, 0, 0)), (55, ZERO), (58, ZERO)), guard=(9, 44))
m.act('defeat', 54, curve_((0, ZERO), (8, (0, .1, .5, -20, 10, 20)), (17, (.25, -.35, 0, 4, 5, 70)), (21, (.3, -.45, .10, -2, -4, 80)), (26, (.32, -.5, 0, 0, 0, 84)), (54, (.32, -.5, -.02, 0, 0, 84))), stay=True, fx=m.puffs((0, 14)))
if __name__ == '__main__':
    m.done(yaw=22, pitch=32, zoom=1.2, fov=34)

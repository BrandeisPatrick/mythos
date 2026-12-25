"""Golden Bun: a sesame bun, cut and toasted, its two halves waiting for something between them."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('bun', 'Golden Bun', [bread_low(), (bread_top(), dict(at=(0, .30), up=.03, tilt=(-17, 0)))], role='normal', attribute='LIGHT', type='Food', level=2, atk=800, defense=1200, accent='#ffb347', range='melee', reach=3.0,
          lore='Baked before sunrise, and still warm when the first guest comes in.')
m.steams([(-.5, -.5, .7), (.6, .1, .8)], 1.3)
m.act('idle', 96, lambda f: (0, 0, 0, .8 * math.sin(2 * math.pi * f / 96), 1.2 * math.sin(2 * math.pi * f / 96 + 1), 1.5 * math.sin(2 * math.pi * f / 96)), press=lambda f: 22 + 26 * math.sin(2 * math.pi * f / 96), cycles=4, loop=True, step=4, fx=m.puffs((0, 4), (1, 46)))
m.act('summon', 58, drop={0: (3.3, 1), 1: (3.6, 11)}, fx=m.puffs((1, 16)))
D = 2.2
m.act('attack', 66, curve_((0, ZERO), (8, (0, .28, 0, -7, 0, 0)), (12, (0, .32, 0, -9, 0, 0)), (20, (0, -D * .6, 1.35, 14, 0, 0)), (24, (0, -D * .85, 1.15, 24, 0, 0)), (28, (0, -D, 0, 5, 0, 0)), (38, (0, -D, 0, 0, 0, 0)), (47, (0, -D * .45, .5, -6, 0, 0)), (55, ZERO), (66, ZERO)), press=lambda f: float(np.interp(f, [0, 6, 11, 14, 25, 28, 32, 36], [0, 110, 140, 0, 0, 120, 60, 0])), hit=28, sharp_=range(18, 34))
m.act('defend', 58, curve_((0, ZERO), (5, (0, .1, .10, -3, 0, 0)), (10, (0, 0, 0, 0, 0, 0)), (58, ZERO)), free=lambda i, f: (0, -.30 * float(np.interp(f, [4, 9, 44, 51], [0, 1, 1, 0])), -.10 * float(np.interp(f, [4, 9, 44, 51], [0, 1, 1, 0])), 17 * float(np.interp(f, [4, 9, 44, 51], [0, 1, 1, 0])), 0, 0) if i and 4 <= f < 53 else None, guard=(9, 44), sharp_=range(4, 14))
m.act('defeat', 56, curve_((0, ZERO), (7, (0, .1, 0, -5, 3, 0)), (13, ZERO), (56, ZERO)), free=lambda i, f: None if f < 12 or not i else (.95 * float(smoothstep(f, 12, 28)), -1.25 * float(smoothstep(f, 12, 28)), .30 * float(smoothstep(f, 12, 18)) * (1 - float(smoothstep(f, 18, 30))) - .36 * float(smoothstep(f, 18, 30)), 17 * float(smoothstep(f, 12, 30)), 14 * float(smoothstep(f, 12, 26)), 50 * float(smoothstep(f, 12, 32))), stay=True)
if __name__ == '__main__':
    m.done(yaw=24, pitch=20, zoom=1.2, fov=36)

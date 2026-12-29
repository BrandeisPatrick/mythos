"""Golden Bun: a sesame bun, cut and toasted, its two halves waiting for something between them."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('bun', 'Golden Bun', [bread_low(), (bread_top(), dict(at=(0, .30), up=.03, tilt=(-17, 0)))], role='small', attribute='LIGHT', type='Food', level=1, atk=600, defense=1600, accent='#ffb347', range='melee', reach=3.0,
          lore='Baked before sunrise, and still warm when the first guest comes in.')
m.steams([(-.5, -.5, .7), (.6, .1, .8)], 1.3)
m.act('idle', 96, lambda f: (0, 0, 0, .8 * math.sin(2 * math.pi * f / 96), 1.2 * math.sin(2 * math.pi * f / 96 + 1), 1.5 * math.sin(2 * math.pi * f / 96)), press=lambda f: 22 + 26 * math.sin(2 * math.pi * f / 96), cycles=4, loop=True, step=4, fx=m.puffs((0, 4), (1, 46)))
m.act('summon', 58, drop={0: (3.3, 1), 1: (3.6, 11)}, fx=m.puffs((1, 16)))
D = 2.2                                                                          # the bun is a mouth: it opens on the way, snaps shut on whoever stands there and chews twice
m.act('attack', 66, curve_((0, ZERO), (7, (0, .26, 0, -4, 0, 0)), (12, (0, .32, 0, -7, 0, 0)), (17, (0, -D * .35, .50, -20, 0, 0)), (22, (0, -D * .80, .72, -17, 0, 0)), (25, (0, -D * .95, .55, -8, 0, 0)), (28, (0, -D, .24, 9, 0, 0)), (31, (0, -D, .05, 4, 0, 0)), (34, (0, -D * .99, .12, 7, 0, 0)), (37, (0, -D * .97, 0, 0, 0, 0)), (41, (0, -D * .93, 0, 2, 0, 0)), (49, (0, -D * .42, .34, -6, 0, 0)), (56, ZERO), (66, ZERO)),
      press=lambda f: float(np.interp(f, [0, 6, 11, 14], [0, 110, 140, 0])), hit=28, sharp_=range(10, 58))
jaw = curve_((0, 0.), (6, 7.), (11, 13.), (15, -14.), (20, -46.), (24, -56.), (26, -34.), (28, 17.), (31, -9.), (34, 16.), (37, -2.), (40, 15.), (46, 2.), (52, -5.), (58, 0.), (66, 0.))


def lid(i, f):
    """The upper half turns about its back edge when it opens and sits down flat when it closes."""
    if not i or not 1 < f < 65:
        return None
    a = float(jaw(f)); t = math.radians(a); w = float(np.interp(f, [1, 5, 58, 65], [0, 1, 1, 0]))
    return dict(loc=(0, 1.2 * (1 - math.cos(t)), -1.2 * math.sin(t)) if a < 0 else (0, -.30 * a / 17, -.10 * a / 17), rot=(a, 0, 0), w=w)


m.lead('attack', lid)
m.act('defend', 58, curve_((0, ZERO), (5, (0, .1, .10, -3, 0, 0)), (10, (0, 0, 0, 0, 0, 0)), (58, ZERO)), free=lambda i, f: (0, -.30 * float(np.interp(f, [4, 9, 44, 51], [0, 1, 1, 0])), -.10 * float(np.interp(f, [4, 9, 44, 51], [0, 1, 1, 0])), 17 * float(np.interp(f, [4, 9, 44, 51], [0, 1, 1, 0])), 0, 0) if i and 4 <= f < 53 else None, guard=(9, 44), sharp_=range(4, 14))
m.act('defeat', 56, curve_((0, ZERO), (7, (0, .1, 0, -5, 3, 0)), (13, ZERO), (56, ZERO)), free=lambda i, f: None if f < 12 or not i else (.95 * float(smoothstep(f, 12, 28)), -1.25 * float(smoothstep(f, 12, 28)), .30 * float(smoothstep(f, 12, 18)) * (1 - float(smoothstep(f, 18, 30))) - .36 * float(smoothstep(f, 18, 30)), 17 * float(smoothstep(f, 12, 30)), 14 * float(smoothstep(f, 12, 26)), 50 * float(smoothstep(f, 12, 32))), stay=True)
if __name__ == '__main__':
    m.done(yaw=24, pitch=20, zoom=1.2, fov=36)

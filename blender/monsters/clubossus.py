"""Clubossus: every part of the kitchen, one on the other."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('clubossus', 'Clubossus', [bread_low(), salad_(), meat_(), (cheese_(), dict(turn=65)), slice_(), (fish_(), dict(turn=24)), (salad_(5, 9), dict(turn=30)), (meat_(), dict(turn=50)), (cheese_(), dict(turn=20)), bread_top()], role='fusion', needs=['bun', 'patty', 'patty', 'cheddar', 'cheddar'], attribute='FIRE', type='Food', level=8, atk=3000, defense=2700, accent='#ffa53a', range='melee', reach=3.6,
          lore='Everything this kitchen has, stacked as high as the lamp allows, and it is for whoever made it all the way here.')
dish_moves(m)
D, H = 2.3, 29                                                                   # the tower comes apart in the air and its three storeys thud down on him one after the other: at 29, 32 and 35
storey = lambda i: 0 if i < 3 else 1 if i < 7 else 2
LEAVE = (0, 29.5, 31.5)


def held(i, f):
    k = storey(i); return (0, 0, (0, .75, 1.75)[k] * float(smoothstep(f, 15, 24)), 0, 0, (0, 14, -14)[k] * float(smoothstep(f, 15, 26))) if k and 14 <= f < LEAVE[k] else None


m.act('attack', 76, curve_((0, ZERO), (7, (0, .22, 0, -4, 0, 0)), (13, (0, .30, 0, -7, 0, 0)), (21, (0, -D * .58, .95, 5, 0, 0)), (25, (0, -D * .88, .85, 7, 0, 0)), (29, (0, -D, 0, 3, 0, 0)), (34, (0, -D, 0, 0, 0, 0)), (46, (0, -D * .97, 0, 0, 0, 0)), (56, (0, -D * .45, .30, -5, 0, 0)), (65, ZERO), (76, ZERO)),
      free=held, press=lambda f: float(np.interp(f, [0, 6, 12, 15, 34.5, 36, 44, 50], [0, 130, 170, 0, 0, 120, 90, 0])), hit=H, sharp_=range(12, 48), fx=m.puffs((2, 34)))
m.lead('attack', lambda i, f: dict(loc=(0, 0, 0), w=float(np.interp(f, [37, 40, 50, 60], [0, .6, .6, 0]))) if i and 37 < f < 60 else None)      # it settles with weight, it does not hop apart again
if __name__ == '__main__':
    m.done(yaw=22, pitch=2, zoom=1.2, fov=36)

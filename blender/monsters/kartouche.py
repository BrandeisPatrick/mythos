"""Kartouche, Imp of the Apex: one jet engine that got loose. A short fat tube, one turbine, one flame, and a ring of gills round its waist: it breathes. The gills lift, light shows
under them, it coughs and jumps like a motor that wants to go. At the last bend it turns round, spreads every gill and gives him the whole flame.
"""
import os
import sys
V = int(os.environ.get("V", "2"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer_parts import *

c = unit('kartouche', 'Kartouche, Imp of the Apex', '11', attribute='WIND', atk=1300, defense=1500, reach=2.4, **solo(-.415, .80),
         lore='No wing, no wheel, no driver: one engine that nobody could hold back any longer. It takes the inside of every bend, and whoever closes the door on it looks into the flame.')
engine(c, (0, 0, .80), 1., num='11', gills=5, rake=.17 if V == 1 else .0, nose=V)      # a number that reads the same from both sides of the table
c.cardfx = True
c.fx_set(-2.6, R=.20, high=.8, arc=1.2)
c.stance({})
c.keep = dict(r=8)
JET = [j for j in c.bones if j.startswith('jet_')]
lung = lambda K, L, *steps: breath(c, K, L, over(*steps))
K = puffs({}, JET, (0, .8), (14, .7), (17, .25), (20, 1.7), (25, .9), (38, .8), (41, .2), (43, 1.2), (45, .2), (48, 2.0), (55, 1.0), (72, .8))
lung(K, 72, (0, .0), (15, .72), (18, .62), (21, .0), (26, .04), (39, .68), (43, .45), (46, .62), (49, .0), (55, .0), (72, .0))      # in through the gills, and out behind
c.drive('idle', 72, {0: {}, 10: dict(z=.05, p=1), 17: dict(z=-.02, p=-4, y=.04), 20: dict(z=.13, p=9, y=-.10, r=6), 27: dict(z=.0, p=-2, y=-.02), 34: dict(z=.04, p=1, y=0, r=-3), 41: dict(z=-.02, p=-4, y=.03), 43: dict(z=.05, p=4, y=-.03), 45: dict(z=.02, p=-2, y=-.01), 48: dict(z=.19, p=12, y=-.14, r=-9), 56: dict(z=-.01, p=-3, y=-.03), 64: dict(z=.04, p=1, y=0, r=0)}, K, loop=True)
H = 36                                                                          # two coughs, off it goes, swings its tail round and burns him; the thrust pushes it off him slowly, then throws it home
K = puffs({}, JET, (0, .8), (5, .2), (7, 1.4), (10, .2), (13, 1.8), (17, .3), (21, 2.0), (29, 1.5), (33, 1.3), (H, 4.2), (H + 8, 4.8), (H + 15, 3.4), (H + 21, 3.8), (H + 26, 1.2), (H + 31, .4), (H + 37, 1.2), (84, .8))
lung(K, 84, (0, .0), (6, .7), (8, .0), (11, .7), (14, 0), (18, .9), (22, .1), (H - 4, .15), (H + 1, 1.), (H + 14, .82), (H + 21, 1.), (H + 29, .2), (H + 38, .5), (84, .0))
c.graze(K, H, (0, -2.3, .85), (0, -1, .25), 1.5, spread=.55, size=1.5, lag=.8)
c.drive('attack', 84, {7: dict(z=.08, p=7, y=-.05), 10: dict(z=0, p=-3, y=.06), 13: dict(z=.12, p=10, y=.02), 18: dict(z=0, p=-5, y=.22, r=0), 24: dict(y=-.35, z=.06, yaw=-22, r=-26, p=2), 30: dict(y=-.95, z=.10, yaw=-88, r=-34), H - 1: dict(y=-1.15, z=.05, yaw=-172, r=-8), H: dict(y=-1.18, z=.05, yaw=-180, r=0, p=2), H + 4: dict(y=-1.02, z=.10, p=9, yaw=-181, r=5), H + 9: dict(y=-.94, z=.05, p=5, yaw=-176, r=-7), H + 15: dict(y=-.76, z=.13, p=11, yaw=-185, r=6), H + 21: dict(y=-.55, z=.10, p=7, yaw=-182, r=-4), H + 27: dict(y=.0, z=.18, p=4, yaw=-190), H + 35: dict(y=.22, z=.10, p=-3, yaw=-272, r=-16), 78: dict(y=.02, z=.02, yaw=-356, r=2, p=2), 84: dict(yaw=-360)}, K, hit=H, step=1)
K = puffs({}, JET, (0, .8), (8, .3), (14, 1.6), (30, 1.3), (35, 2.3), (44, 1.5), (52, .4), (58, .8))
lung(K, 58, (0, .0), (10, .5), (15, 0), (33, 0), (36, .7), (42, .15), (50, .6), (58, .0))
c.drive('defend', 58, {6: dict(z=.03, p=3), 15: dict(yaw=84, r=-20, z=.16, y=.18), 24: dict(yaw=90, r=-24, z=.21, y=.18), 33: dict(yaw=88, r=-20, z=.17, y=.16), 37: dict(yaw=101, r=-41, z=.30, y=.54), 43: dict(yaw=84, r=-17, z=.16, y=.22), 52: dict(yaw=4, r=4, z=.02, y=0), 58: {}}, K, guard=(14, 43))
K = puffs({}, JET, (0, .5), (5, 1.2), (12, 3.0), (20, 2.6), (24, 1.2), (28, 2.0), (32, .3), (36, 1.6), (41, .3), (45, 1.2), (60, .8))
lung(K, 60, (0, 0), (8, .1), (14, 1.), (23, .9), (28, .3), (33, .9), (38, .0), (46, .7), (60, .0))
c.drive('summon', 60, {0: dict(z=5.2, p=86, r=14), 8: dict(z=2.9, p=90, r=5), 15: dict(z=1.25, p=92, r=-4), 21: dict(z=.62, p=88, r=3), 26: dict(z=.80, p=84, r=0), 33: dict(z=.55, p=30, y=.10), 37: dict(z=.18, p=-14, y=-.12), 42: dict(z=.10, p=7, y=-.05, r=-4), 48: dict(z=0, p=-3, y=0), 60: dict(p=0, r=0)}, K, step=1)     # it lands like a rocket: down on its flame, every gill spread to brake, and tips forward into flight
c.sink = .05                                                                    # struck, it spins once about itself, drops on its flank, rolls on a little, and the last breath leaves it
c.crash({0: {}, 7: dict(z=.30, p=14, y=.10, yaw=8), 14: dict(z=.55, p=34, r=70, y=.18, yaw=26), 21: dict(z=.28, p=10, r=170, y=.22, yaw=44), 29: dict(z=-1, p=-4, r=262, yaw=56, y=.24), 34: dict(z=-1, p=2, r=292, yaw=60), 40: dict(z=-1, p=0, r=276, yaw=59), 50: dict(z=-1, r=280, yaw=59, y=.24)}, extra=lung({}, 50, (0, .3), (7, .9), (13, .3), (20, .8), (27, .1), (31, 1.), (50, .55)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=10, yaw=38, pitch=12, zoom=1.0, shift=(0, 0), fov=40), ao_tint=hull('#0a1422'))

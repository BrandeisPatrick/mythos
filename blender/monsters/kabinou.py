"""Kabinou, the Lookout: a lone cabin with a small engine in its tail and a visor of glass, like a helmet. Nobody sits in it: under the visor a single lamp stands on a stalk, and it lifts the
visor to look out. Left, right, and quickly shut again. It strikes with its round nose, low and upwards, and is so light that it tumbles home over its own tail.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer_parts import *

c = unit('kabinou', 'Kabinou, the Lookout', '12', pitch=6, yf=-.30, info_h=(.7, .7), R=(.68, .68), head=-.10, attribute='LIGHT', atk=1600, defense=1300, reach=2.4,
         lore='The seat is empty, the lamp is on. It keeps looking about for the rest of the machine, and until it finds it, it drives alone.')

cabin(c, (0, 0, .62), 1., num='12')
c.jets.append(c.plasma('m', (0, 1.0, .62), (0, 1, .02), 1.0, .17, bone='hips'))
JET = [j for j in c.bones if j.startswith('jet_')]
c.cardfx = True
c.fx_set(-2.5, R=.20, high=.8, arc=1.2)
c.stance({})
c.keep = dict(r=4)
AX, UP = Vector(c.Rot @ A(1, 0, 0)), Vector(c.Rot @ A(0, 0, 1))


def peer(K, L, visor, side=((0, 0),), step=2):
    """visor: 0 shut, 1 wide open. The lamp looks out from under it: side to its left, and it rises as the visor opens."""
    a, b = over(*visor), over(*side) if len(side) > 1 else (lambda f: side[0][1])
    for f in range(0, L + 1, step):
        v = float(a(f)); K.setdefault(f, {})['visor'] = dict(rot=tuple(math.degrees(q) for q in Quaternion(AX, math.radians(-58 * v)).to_euler('XYZ')))
        K[f]['lamp'] = dict(rot=tuple(math.degrees(q) for q in Quaternion(UP, math.radians(float(b(f)))).to_euler('XYZ')), loc=(0, 0, -.12 + .16 * min(max(v, 0), 1)))
    return K


K = peer({}, 108, ((0, 0), (8, 0), (15, 1.05), (20, .92), (54, .92), (58, .3), (62, 0), (72, 0), (76, .35), (88, .35), (91, 0), (108, 0)), ((0, 0), (16, 0), (22, 45), (33, 50), (40, -45), (52, -52), (58, 0), (108, 0)))
c.drive('idle', 108, {0: {}, 10: dict(z=.04, hp=-3), 18: dict(hy=20, hr=0, yaw=9, r=-7, z=.03), 34: dict(hy=22, yaw=11, r=-7, z=.10), 43: dict(hy=-20, yaw=-9, r=7, z=.03), 56: dict(hy=-23, yaw=-11, r=8, z=.10), 64: dict(hy=0, hp=0, yaw=0, r=0, z=-.01, p=-4), 76: dict(hp=6, p=7, z=.12), 88: dict(hp=6, p=7, z=.10), 97: dict(hp=-2, p=-2, z=0)}, K, loop=True)     # up with the visor, left, right, shut; and once a small gap towards you
H = 35                                                                          # visor shut, it dives in low and turns as it goes: a round nose that bores itself in, and the last turn throws it off him
K = puffs({}, JET, (0, 1), (10, .5), (17, .6), (22, 2.6), (H + 9, 2.4), (H + 13, .4), (H + 30, 1.2), (80, 1))
peer(K, 80, ((0, 0), (5, .6), (12, .7), (16, 0), (H + 31, 0), (H + 36, 1.), (H + 40, .9), (80, 0)))
c.graze(K, H, (0, -2.45, .80), (0, -.5, .9), 1.3, spread=.6, size=1.5, lag=1.4)
c.drive('attack', 80, {8: dict(z=.06, p=8, hp=5, y=.04), 18: dict(z=-.02, p=-12, hp=-5, y=.50, r=-24), 23: dict(z=.02, p=-12, y=.40, r=10), 29: dict(z=.06, p=-9, y=-.50, r=170), H: dict(z=.10, p=-4, y=-1.45, hp=-3, r=370), H + 4: dict(z=.10, p=-4, y=-1.72, hp=0, r=490), H + 9: dict(z=.12, p=-2, y=-1.80, r=640), H + 14: dict(z=.36, p=22, y=-1.30, r=716), H + 20: dict(z=.62, p=26, y=-.65, r=742), H + 27: dict(z=.30, p=6, y=-.12, r=712), H + 33: dict(z=-.02, p=-4, y=0, r=724), 80: dict(r=720)}, K, hit=H, step=1)
K = peer(puffs({}, JET, (0, 1), (15, .4), (33, .4), (37, 1.8), (43, .4), (58, 1)), 58, ((0, 0), (5, .5), (10, .4), (14, 0), (34, 0), (36, .16), (39, 0), (48, 0), (53, .55), (58, 0)))
c.drive('defend', 58, {6: dict(hp=6), 15: dict(p=38, hp=-10, y=.26, z=.14), 24: dict(p=42, hp=-12, y=.26, z=.18, r=-5), 33: dict(p=39, hp=-10, y=.26, z=.15, r=2), 37: dict(p=60, hp=6, y=.64, z=.24, r=9), 43: dict(p=35, hp=-13, y=.28, z=.13, r=-2), 52: dict(p=-3, hp=4, y=0, z=.01), 58: {}}, K, guard=(14, 44))
K = puffs({}, JET, (0, 2.2), (16, 1.6), (24, .5), (40, .8), (64, 1)); peer(K, 64, ((0, 0), (27, 0), (33, 1.1), (37, .92), (54, .92), (59, 0), (64, 0)), ((0, 0), (34, 0), (39, 45), (43, 48), (49, -45), (54, -48), (59, 0), (64, 0)))
c.drive('summon', 64, {0: dict(y=3.2, z=.7, p=-10, r=-28), 14: dict(y=.5, z=.24, p=-6, r=12, yaw=4), 23: dict(y=-.10, z=.05, p=10, r=0, yaw=0), 31: dict(y=0, z=.02, p=0, hy=0), 38: dict(hy=24, yaw=7, r=-5), 43: dict(hy=24), 50: dict(hy=-24, yaw=-7, r=5), 55: dict(hy=-22), 64: dict(hy=0, yaw=0, r=0)}, K)
c.sink = .05                                                                    # struck, it goes over backwards, lands on its side and rocks like a dropped helmet; the visor falls open and the lamp hangs out
c.crash({0: {}, 7: dict(z=.24, p=40, y=.10, hp=4), 14: dict(z=.55, p=70, r=40, y=.18, yaw=10), 21: dict(z=.25, p=34, r=92, y=.22, yaw=22), 29: dict(z=-1, p=-4, r=108, yaw=34, y=.24), 34: dict(z=-1, p=-2, r=82, yaw=38), 39: dict(z=-1, p=-3, r=98, yaw=37), 44: dict(z=-1, r=88, yaw=37), 50: dict(z=-1, p=-3, r=92, yaw=37, y=.24)}, extra=peer({}, 50, ((0, 0), (7, .1), (27, .05), (31, .9), (35, .6), (40, .78), (50, .72)), ((0, 0), (31, 0), (38, 30), (50, 26))))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=2, yaw=52, pitch=14, zoom=1.0, shift=(0, 0), fov=40), ao_tint=hull('#0a1422'))

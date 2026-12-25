"""Torquebull, the Unbroken: a spear through a turbine. One ring, taller than any other racer, and a hull that is nothing but the axle of it; three lances run forward from
the rim. The biggest engine of the fleet, and the simplest shape.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

Z = 1.72
c = Flyer('torquebull', 'Torquebull, the Unbroken', yf=-1.0, yr=.95, track=(.4, .0), R=(.3, 1.52), info_h=(Z, Z), pitch=3, rise=.10, number='1', lean=((0, 0, 0), (90, 0, 0)),
          head=-1.4, hip=((.2, -.7, Z), (.1, .8, Z)), attribute='WIND', level=8, atk=3100, defense=1900, reach=4.2,
          lore='He won the crown of the long road in a single race and has never slowed down since. '
               'Those who hear one engine in the dark step aside; the others are remembered as a line of light on the asphalt.')
w = cv((-4.3, .014), (-3.5, .075), (-2.5, .165), (-1.6, .270), (-.7, .360), (.4, .420), (1.4, .400), (2.2, .32))
top = cv((-4.3, Z + .01), (-3.5, Z + .055), (-2.5, Z + .135), (-1.6, Z + .235), (-.7, Z + .330), (.4, Z + .390), (1.4, Z + .370), (2.2, Z + .30))
bot = cv((-4.3, Z - .01), (-3.5, Z - .060), (-2.5, Z - .130), (-1.6, Z - .210), (-.7, Z - .290), (.4, Z - .350), (1.4, Z - .340), (2.2, Z - .28))
mid = cv((-4.3, Z), (2.2, Z))
c.fuselage(w, top, bot, mid, -4.3, 2.2, seams=(-3.4, -2.55, -.55, .20, 1.6), steel=-3.4, line=(-3.3, .45), dorsal=-2.0, tail=(.05, 4., Z), team=(-.95, Z + .10, .075),
           marks=[[(-2.55, Z + .06), (-.55, Z + .19)], [(-2.3, Z - .06), (-.55, Z - .16)]])
c.canopy(cv((-2.35, .02), (-1.95, .130), (-1.40, .195), (-.85, .19), (-.35, .11)), cv((-2.35, Z + .14), (-1.95, Z + .32), (-1.45, Z + .475), (-.95, Z + .51), (-.35, Z + .40)), -2.35, -.35, bows=(-1.82, -.88))
e, M = c.hoop('RL', H=.46, blades=17, plates=9, core=.36, hubcap=False, inner=.80)
R = 1.52
for i, a in enumerate((90, 210, 330)):                                          # three lances on the rim, each with a blade that runs back
    u = A(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); o = A(0, .95, Z) + u * R * .93
    c.lance([tuple(o + A(0, y, 0) - u * d) for y, d in ((-2.75, .16), (-1.7, .05), (-.55, .0), (.25, .0), (1.15, .06))], [(.007, .007), (.060, .090), (.105, .160), (.105, .160), (.03, .05)], 'hubRL', both=False)
    s_ = [tuple(o + A(0, y, 0) + u * d) for y, d in ((-.35, .06), (.35, .38), (1.45, .86))]
    t_ = [tuple(o + A(0, y, 0) + u * d) for y, d in ((.85, .04), (1.15, .38), (1.60, .84))]
    if i == 0:
        c.blade(s_, t_, [.09, .06, .008], 'hubRL', 'side', both=False, num=(.95 + .62, Z + R + .02, .30), n=12)
    elif i == 2:                                                                # the left lower one and its twin
        c.blade(s_, t_, [.09, .06, .008], ('hubRL', 'hubRL'), 'top', n=12)
c.blade([(.12, -3.0, Z), (.42, -2.45, Z - .02), (.80, -1.75, Z - .06)], [(.17, -2.15, Z), (.45, -1.92, Z - .02), (.82, -1.62, Z - .06)], [.05, .035, .006], 'chest', w=.018, inn=.026, n=9)
c.bell('main', (0, 2.12, Z), .46, L=.66, flame=2.1)
c.fx_set(-4.6, R=.30, dust=6, wall=7, arc=2.0, high=1.2)
c.stance({})
c.keep = dict(r=5)
c.drive('idle', 96, {0: {}, 24: dict(z=.05, r=-3, p=.8), 48: dict(z=-.02, r=2, p=-.6), 72: dict(z=.05, r=3, p=.5)}, loop=True)
H = 44
K = {}
c.gust(K, 24, c.jets, 2.3, 22); c.blow(K, H, 1.2)
c.drive('attack', 84, {10: dict(y=.4, p=-1, spinR=1), 26: dict(y=.95, p=-3, z=.05, spinR=4, r=-8), 34: dict(y=.2, p=1, r=10, spinR=6), H: dict(y=-2.0, p=2, r=20, spinR=9), H + 5: dict(y=-2.35, p=5, z=.12, r=8, spinR=10), H + 16: dict(y=-2.1, p=9, z=.2, r=-2, spinR=11), 74: dict(y=-.1, p=1, spinR=12), 84: dict(spinR=12)}, K, hit=H)
K = {}
c.screen(K, 13, 28, 1.1); c.gust(K, 10, c.jets, .6, 30)
c.drive('defend', 70, {8: dict(p=2), 20: dict(y=.75, p=11, z=.22, spinR=4), 34: dict(y=.7, p=13, z=.26, spinR=8, r=-3), 50: dict(y=.75, p=11, z=.22, spinR=11), 62: dict(y=0, p=-1, z=.02, spinR=12), 70: dict(spinR=12)}, K, guard=(18, 52))
K = {}
c.gust(K, 1, c.jets, 2.4, 22)
c.drive('summon', 66, {0: dict(y=5.2, z=1.1, p=-6, r=30, spinR=0), 20: dict(y=.6, z=.35, p=-1, r=14, spinR=4), 30: dict(y=-.5, z=.15, p=9, r=0, spinR=5), 42: dict(y=-.05, z=.18, p=6, spinR=6), 54: dict(y=.02, z=0, p=-1, spinR=6), 66: dict(spinR=6)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=24, yaw=33, pitch=-5, zoom=1.34, shift=(0.001, -0.033), fov=46), ao_tint=hull('#0a1422'))

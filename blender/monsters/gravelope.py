"""Gravelope, Leaper of the Loose Stones: a raid flyer for bad country. A short high hull hung between four arms that rise like the strokes of an X, a ring of light at the
end of each; where the others skim, this one jumps.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Flyer('gravelope', 'Gravelope, Leaper of the Loose Stones', yf=-1.05, yr=1.10, track=(1.50, 1.62), R=(.50, .66), info_h=(.98, 1.92), pitch=4, rise=.10, number='12', lean=((26, 22, 0), (38, 30, 0)),
          head=-1.0, hip=((.30, -.70, 1.0), (.30, .70, 1.1)), attribute='EARTH', level=4, atk=1700, defense=1400, reach=3.4,
          lore='Between two bends it touches the ground only to be polite. What follows it across the plain is a cloud of dust that has not settled for years.')
w = cv((-3.0, .014), (-2.4, .10), (-1.6, .23), (-.7, .36), (.3, .42), (1.1, .37), (1.7, .28))
top = cv((-3.0, .885), (-2.4, .97), (-1.6, 1.11), (-.7, 1.27), (.3, 1.42), (1.1, 1.44), (1.7, 1.36))
bot = cv((-3.0, .865), (-2.4, .80), (-1.6, .72), (-.7, .66), (.3, .68), (1.1, .80), (1.7, .96))
mid = cv((-3.0, .875), (-1.6, .92), (.3, 1.02), (1.7, 1.14))
c.fuselage(w, top, bot, mid, -3.0, 1.7, seams=(-2.35, -1.55, -.25, .55, 1.25), steel=-2.35, dorsal=-1.3, tail=(.05, 4., 1.15), num=(.95, 1.24, .22), marks=[[(-1.55, .80), (-.25, .78), (.55, .84)], [(-.25, 1.18), (.55, 1.24), (1.25, 1.28)]])
c.canopy(cv((-1.45, .02), (-1.05, .14), (-.55, .215), (-.05, .21), (.40, .13)), cv((-1.45, 1.12), (-1.05, 1.33), (-.60, 1.53), (-.15, 1.59), (.40, 1.47)), -1.45, .40, bows=(-.98, -.12))
for n in SPOTS:
    c.hoop(n, H=.28 if n[0] == 'R' else .24, blades=11 if n[0] == 'R' else 9)
c.blade([(.28, -.95, .98), (.65, -1.12, 1.02), (1.10, -1.22, 1.0)], [(.30, .10, .98), (.65, -.52, 1.02), (1.10, -.80, 1.0)], [.15, .11, .07], 'chest', gun=[(.3, -.55), (1.2, -1.0), (1.2, -.6), (.3, .2)])
c.blade([(.28, .10, 1.20), (.70, .42, 1.52), (1.14, .72, 1.86)], [(.30, 1.45, 1.20), (.70, 1.32, 1.52), (1.14, 1.34, 1.86)], [.17, .12, .07], 'hips', gun=[(.3, .8), (1.2, 1.0), (1.2, 1.4), (.3, 1.6)], seams=([(.62, .3), (.66, 1.5)],))
c.lance([(.30, -2.35, .52), (.34, -1.5, .47), (.36, -.4, .46), (.34, .5, .50), (.28, 1.2, .66)], [(.006, .006), (.04, .06), (.055, .085), (.055, .085), (.01, .02)], 'hips')                            # two keels under the hull
c.blade([(.34, -.55, .50), (.33, -.40, .64), (.30, -.25, .80)], [(.34, -.10, .50), (.33, .02, .64), (.30, .15, .80)], [.05, .05, .05], 'hips', 'side', w=.001, n=5)
c.blade([(.34, .35, .52), (.33, .45, .66), (.30, .55, .84)], [(.34, .75, .54), (.33, .85, .68), (.30, .95, .86)], [.05, .05, .05], 'hips', 'side', w=.001, n=5)
c.bell('main', (0, 1.62, 1.16), .32, L=.50, flame=1.1)
c.fx_set(-3.8, R=.28, dust=6, high=.6)
c.stance({})
c.keep = dict(r=6)
c.drive('idle', 84, {0: {}, 14: dict(z=.09, p=1), 28: dict(z=-.02, r=-4), 46: dict(z=.10, p=-1, r=2), 64: dict(z=.0, r=4)}, loop=True)
H = 44
K = {}
c.gust(K, 14, c.jets, 2.4, 14); c.blow(K, H)
c.drive('attack', 76, {12: dict(y=.35, z=-.12, p=6), 20: dict(y=.1, z=.75, p=22, r=-4), 28: dict(y=-.7, z=1.55, p=6, r=6), 36: dict(y=-1.5, z=1.35, p=-26), H: dict(y=-1.95, z=.10, p=-12), H + 5: dict(y=-2.0, z=.02, p=2), H + 13: dict(y=-1.8, z=.30, p=8), 68: dict(y=-.05, z=.04, p=0)}, K, hit=H)
K = {}
c.screen(K, 11, 24)
c.drive('defend', 62, {8: dict(z=.08), 17: dict(p=48, z=.45, y=.45), 30: dict(p=52, z=.50, y=.45, r=-4), 44: dict(p=48, z=.45, y=.45), 55: dict(p=-2, z=.03, y=0)}, K, guard=(15, 46))
K = {}
c.gust(K, 1, c.jets, 2.4, 14)
c.drive('summon', 62, {0: dict(y=3.0, z=2.4, p=-14, r=-10), 12: dict(y=1.3, z=1.5, p=-18), 22: dict(y=0, z=-.05, p=0, r=0), 32: dict(z=.50, p=10), 42: dict(z=.02, p=0), 52: dict(z=.12, p=2)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=46, yaw=34, pitch=-6, zoom=1.26, shift=(0.050, -0.041), fov=46), ao_tint=hull('#0a1422'))

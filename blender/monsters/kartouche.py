"""Kartouche, Imp of the Apex: two engines and hardly anything between them. The pod is as narrow as the pilot's shoulders, the turbines on both sides are each bigger than the
whole pod; small, mean and always on the inside of the bend.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

X, ZE, RE = .92, .92, .56
c = Flyer('kartouche', 'Kartouche, Imp of the Apex', yf=-1.02, yr=.62, track=(X, X), R=(RE, .3), info_h=(ZE, ZE), pitch=4, rise=.22, number='3', lean=((90, 0, 0), (90, 0, 0)),
          head=-.9, hip=((.2, -.5, .85), (.2, .5, .85)), attribute='WIND', level=3, atk=1400, defense=1500, reach=3.0,
          lore='Too small for the big grid, so it learned to take the inside of every bend. Whoever closes the door on it looks into two hot turbines.')
w = cv((-2.5, .014), (-2.0, .08), (-1.3, .17), (-.5, .24), (.4, .25), (1.1, .15))
top = cv((-2.5, .70), (-2.0, .76), (-1.3, .86), (-.5, .98), (.4, 1.02), (1.1, .96))
bot = cv((-2.5, .68), (-2.0, .63), (-1.3, .57), (-.5, .52), (.4, .56), (1.1, .74))
mid = cv((-2.5, .69), (-1.3, .70), (.4, .78), (1.1, .84))
c.fuselage(w, top, bot, mid, -2.5, 1.1, seams=(-1.95, -1.25, .55), steel=-1.95, dorsal=-1.0, tail=(.05, 4., .84), marks=[[(-1.25, .63), (.55, .64)]], ny=56)
c.canopy(cv((-1.15, .02), (-.85, .115), (-.40, .165), (.05, .16), (.45, .10)), cv((-1.15, .87), (-.85, 1.03), (-.45, 1.18), (-.05, 1.23), (.45, 1.12)), -1.15, .45, bows=(-.75, .0))
for n in ('FL', 'FR'):
    c.hoop(n, H=.30, blades=11, plates=5, core=.36, inner=.78)
for q, n in ((1, 'FL'), (-1, 'FR')):                                            # the engine behind each ring: a long drum that narrows
    g = lathe([(RE * .80, -.92), (RE * .93, -.86), (RE * .95, -.30), (RE * .88, .35), (RE * .70, .95), (RE * .64, 1.02), (0, 1.02)], 36, 1, 40).rot(x=-90).move(q * X, 0, ZE)

    def drum(t, q=q):
        x, z, y = t.x - q * X, t.z - ZE, t.y; a = np.arctan2(z, x * q)
        coat(t, NAVY); coat(t, GUN, t.soft(np.abs(((a / (2 * math.pi) * 5) % 1) - .5) - .30, .004) * t.soft(y + .62) * t.soft(.35 - y)); coat(t, GUN, t.soft(y - .35))
        for y0 in (-.62, .35, .80):
            seam(t, t.band(y, y0, .012))
        t.paint('#02050a', t.band(y, .42, .050)); t.paint(ICE, t.band(y, .42, .020))
        t.paint(ICE1, view(t, 'side').text(c.number, (-.12, ZE + .02), .36, .25, .19)); dots(t, a * RE, y + .70, .14, .009, 1., '#9fb4c8')
    c.put(g.use('bone'), f'hub{n}', paint=drum)
    c.put(lathe([(0, -1.95), (.018, -1.80), (.085, -1.35), (.135, -1.10), (.15, -.98), (0, -.98)], 24, 1, 60).rot(x=-90).move(q * X, 0, ZE).use('metal'), f'hub{n}', paint=lambda t: (coat(t, IRON), t.paint('#dfeaf2', t.soft(-1.55 - t.y, .06)), t.paint(ICE, t.band(t.y, -1.12, .016))))
c.bell('e', (X, .96, ZE), .38, L=.42, flame=1.25, both=True)
# one arched wing over the pod holds both engines
c.blade([(.0, -.05, 1.52), (.42, .0, 1.46), (.80, .10, 1.28)], [(.0, .95, 1.62), (.42, .85, 1.52), (.80, .72, 1.30)], [.09, .09, .10], 'hips', seams=([(.45, -.05), (.48, .9)],), n=10)
c.blade([(0, .0, 1.04), (0, .14, 1.28), (0, .28, 1.54)], [(0, .80, 1.0), (0, .80, 1.28), (0, .85, 1.54)], [.10, .08, .07], 'hips', 'side', both=False, n=8)
c.blade([(.18, -.70, .72), (.32, -.60, .78), (.48, -.52, .84)], [(.20, .10, .74), (.32, .05, .80), (.48, .0, .86)], [.09, .08, .08], 'chest', n=6)
c.fx_set(-3.3, R=.22, high=.8, arc=1.4)
c.stance({})
c.keep = dict(r=8)
c.drive('idle', 72, {0: {}, 12: dict(z=.05, r=-8, x=.03), 26: dict(z=-.02, r=4), 38: dict(z=.04, r=9, x=-.03), 54: dict(z=0, r=-3)}, loop=True)
H = 36                                                                          # it weaves up to him, throws itself broadside and slaps him with the whole flank
K = {}
c.gust(K, 14, c.jets, 2.2, 20)
c.graze(K, H, (.2, -3.3, 1.0), (.75, -1, .35), 1.7, lag=.5)
c.drive('attack', 68, {8: dict(y=.35, p=-2), 15: dict(y=.1, x=.65, r=-38, yaw=10, z=.12), 23: dict(y=-.6, x=-.75, r=40, yaw=-24, z=.15), 29: dict(y=-1.1, x=-.60, r=20, yaw=14, z=.12), H: dict(y=-1.75, x=-.15, r=-20, yaw=76, z=.10), H + 3: dict(y=-2.15, x=.1, r=-26, yaw=88), H + 8: dict(y=-2.65, x=.75, r=-16, yaw=92, z=.14),
                       H + 14: dict(y=-2.3, x=1.25, r=-34, yaw=150, z=.16), H + 21: dict(y=-.9, x=.9, r=-30, yaw=262, z=.12), 64: dict(y=-.03, x=.03, r=4, yaw=352, z=.02), 68: dict(yaw=360)}, K, hit=H, step=1)
K = {}
c.screen(K, 10, 22, .9)
c.drive('defend', 58, {6: dict(z=.04), 15: dict(p=-14, y=.35, z=.10, spinF=2), 27: dict(p=-15, y=.38, z=.12, r=-14, spinF=5), 41: dict(p=-14, y=.35, z=.10, r=0, spinF=8), 51: dict(p=2, y=0, z=.02), 58: dict(spinF=9)}, K, guard=(14, 43))
K = {}
c.gust(K, 1, c.jets, 2.2, 16)
c.drive('summon', 58, {0: dict(y=3.6, x=1.2, z=.7, r=-60, yaw=20), 12: dict(y=1.0, x=-.5, z=.5, r=50, yaw=-14), 22: dict(y=-.3, x=.1, z=.1, r=-20, yaw=4, p=6), 32: dict(y=0, x=0, z=.12, r=8, p=6, yaw=0), 46: dict(r=0, p=0, z=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=16, yaw=24, pitch=-3, zoom=1.53, shift=(-0.027, 0.020), fov=46), ao_tint=hull('#0a1422'))

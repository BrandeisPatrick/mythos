"""Behemotor, the Rolling Bastion: a racer that rides a giant saw blade. One turbine as wide as a road, seven scythes on its rim, and on top of it a needle with a cockpit.
The whole rim turns: slowly while he waits, and so fast that only a disc of light is left when he tips it on edge and cuts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

R, Z = 1.50, 1.0
c = Flyer('behemotor', 'Behemotor, the Rolling Bastion', yf=-1.0, yr=.0, track=(.4, .0), R=(.3, R), info_h=(Z, Z), pitch=-9, rise=.85, number='96', lean=((0, 0, 0), (0, 0, 0)), head=-1.4, hip=((.2, -.7, Z), (.1, .3, Z)), attribute='EARTH', level=7, atk=2600, defense=2900, reach=4.0,
          lore='Five tons that brake with light and corner with contempt. The marshals wave the yellow flag not for him, but for whatever stood in the bend.')
c.hoop('RL', H=.42, blades=19, plates=7, core=.30, hubcap=False, inner=.80, whole=True)
pol = lambda r, a, z=Z: (r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z)
for i in range(7):
    a = 360 / 7 * i + 22
    le = [pol(1.42, a - 8), pol(1.92, a + 6), pol(2.26, a + 24), pol(2.50, a + 46)]; te = [pol(1.42, a + 30), pol(1.68, a + 32), pol(2.00, a + 37), pol(2.48, a + 47)]

    def scythe(t, le=le, te=te):
        V = View(t, t.x, t.y, np.ones(len(t.x))); r = np.hypot(t.x, t.y)
        coat(t, NAVY); coat(t, GUN, t.soft(1.72 - r)); seam(t, t.band(r, 1.72, .014)); coat(t, IRON, V.ink([[p[:2] for p in spline(np.asarray(te, float), 4)]], .16)); light_edge(t, V, [p[:2] for p in spline(np.asarray(le, float), 5)], .034, .050)
    c.put(sheet(le, te, [.20, .15, .10, .008], 16), 'wheelRL', paint=scythe)
w = cv((-3.3, .014), (-2.7, .09), (-1.9, .19), (-1.0, .28), (.0, .33), (.8, .27), (1.45, .16)); top = cv((-3.3, 1.27), (-2.7, 1.33), (-1.9, 1.43), (-1.0, 1.55), (.0, 1.62), (.8, 1.55), (1.45, 1.42))
bot = cv((-3.3, 1.25), (-2.7, 1.20), (-1.9, 1.14), (-1.0, 1.08), (.8, 1.08), (1.45, 1.20)); mid = cv((-3.3, 1.26), (-1.0, 1.30), (1.45, 1.32))
c.fuselage(w, top, bot, mid, -3.3, 1.45, seams=(-2.6, -1.75, .45), steel=-2.6, dorsal=-1.5, tail=(.05, 4., 1.31), num=(.68, 1.44, .16), ny=60)
c.canopy(cv((-1.55, .02), (-1.15, .13), (-.65, .20), (-.15, .19), (.35, .11)), cv((-1.55, 1.46), (-1.15, 1.63), (-.68, 1.80), (-.2, 1.84), (.35, 1.71)), -1.55, .35, bows=(-1.05, -.12))
c.blade([(0, .25, 1.55), (0, .95, 1.82), (0, 1.75, 2.35)], [(0, 1.45, 1.40), (0, 1.65, 1.76), (0, 1.98, 2.33)], [.09, .07, .008], 'hips', 'side', both=False, n=12)
c.bell('m', (0, 1.38, 1.31), .22, L=.40, flame=1.3)
c.fx_set(-4.4, R=.36, dust=7, wall=8, arc=2.2, high=1.0)
c.pace = 48
c.skirt = np.array([c.at(*pol(2.52, a, z)) for a in range(0, 360, 10) for z in (Z - .22, Z + .22)])
c.stance({})
c.keep = dict(r=16)
c.drive('idle', 96, {0: {}, 24: dict(z=.06, p=1.5, r=-4), 48: dict(z=-.02, p=-1), 72: dict(z=.06, r=4)}, loop=True)
H = 48
K = {}
c.gust(K, 24, c.jets, 2.2, 24); c.blow(K, H, 1.25)
# winds up lying back, tips the blade on edge, and rolls it through the target
c.drive('attack', 90, {12: dict(y=.40, z=.10, p=8, spinR=.6), 24: dict(y=.65, z=.35, p=14, r=6, spinR=2.6), 34: dict(y=-.25, z=.95, p=16, r=52, spinR=5.2), 42: dict(y=-1.25, z=.90, p=18, r=66, spinR=7.6), H: dict(y=-1.90, z=.55, p=14, r=68, spinR=9.4), H + 6: dict(y=-2.15, z=.55, p=12, r=62, spinR=11.0), H + 18: dict(y=-1.60, z=.60, p=8, r=20, spinR=13.0), 80: dict(y=-.10, z=.08, p=0, r=0, spinR=14.7), 90: dict(spinR=15)}, K, hit=H)
K = {}
c.screen(K, 13, 30, 1.1)
# stands the disc up before himself: a wall that turns
c.drive('defend', 72, {8: dict(z=.08, p=-3, spinR=.3), 20: dict(y=.55, z=.55, p=92, r=-14, spinR=2.5), 36: dict(y=.55, z=.62, p=95, r=-16, spinR=6), 50: dict(y=.55, z=.55, p=92, r=-14, spinR=9), 63: dict(y=0, z=.05, p=-2, r=0, spinR=10.7), 72: dict(spinR=11)}, K, guard=(19, 52))
K = {}
c.gust(K, 1, c.jets, 2.0, 22)
c.drive('summon', 68, {0: dict(y=2.8, z=3.0, p=12, r=50, spinR=0), 18: dict(y=1.0, z=1.6, p=8, r=30, spinR=4.5), 32: dict(y=-.05, z=.0, p=0, r=-4, spinR=7), 42: dict(y=0, z=.30, p=7, r=0, spinR=8), 56: dict(z=.0, p=0, spinR=8.9), 68: dict(spinR=9)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=29, zoom=1.36, shift=(.007, -.022), fov=44), ao_tint=hull('#0a1422'))

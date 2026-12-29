"""DRAFT, still only. Behemotor A: a racer that rides a giant saw blade. One turbine as wide as a road, seven scythes on its rim, a needle on top."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from racer import *

R, Z = 1.50, 1.0
c = Flyer('behemotor', 'Behemotor, the Rolling Bastion', yf=-1.0, yr=.0, track=(.4, .0), R=(.3, R), info_h=(Z, Z), pitch=-20, rise=1.2, number='96', lean=((0, 0, 0), (0, 0, 0)), head=-1.4, hip=((.2, -.7, Z), (.1, .3, Z)), attribute='EARTH', level=7, atk=2600, defense=2900, lore='draft')
c.hoop('RL', H=.42, blades=19, plates=7, core=.30, hubcap=False, inner=.80)
pol = lambda r, a, z=Z: (r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z)
for i in range(7):
    a = 360 / 7 * i + 22
    le = [pol(1.42, a - 8), pol(1.92, a + 6), pol(2.26, a + 24), pol(2.50, a + 46)]; te = [pol(1.42, a + 30), pol(1.68, a + 32), pol(2.00, a + 37), pol(2.48, a + 47)]

    def scythe(t, le=le, te=te):
        V = View(t, t.x, t.y, np.ones(len(t.x))); r = np.hypot(t.x, t.y)
        coat(t, NAVY); coat(t, GUN, t.soft(1.72 - r)); seam(t, t.band(r, 1.72, .014)); coat(t, IRON, V.ink([[p[:2] for p in spline(np.asarray(te, float), 4)]], .16)); light_edge(t, V, [p[:2] for p in spline(np.asarray(le, float), 5)], .034, .050)
    c.put(sheet(le, te, [.20, .15, .10, .008], 16), 'hubRL', paint=scythe)
w = cv((-3.3, .014), (-2.7, .09), (-1.9, .19), (-1.0, .28), (.0, .33), (.8, .27), (1.45, .16)); top = cv((-3.3, 1.27), (-2.7, 1.33), (-1.9, 1.43), (-1.0, 1.55), (.0, 1.62), (.8, 1.55), (1.45, 1.42))
bot = cv((-3.3, 1.25), (-2.7, 1.20), (-1.9, 1.14), (-1.0, 1.08), (.8, 1.08), (1.45, 1.20)); mid = cv((-3.3, 1.26), (-1.0, 1.30), (1.45, 1.32))
c.fuselage(w, top, bot, mid, -3.3, 1.45, seams=(-2.6, -1.75, .45), steel=-2.6, dorsal=-1.5, tail=(.05, 4., 1.31), num=(.68, 1.44, .16), ny=60)
c.canopy(cv((-1.55, .02), (-1.15, .13), (-.65, .20), (-.15, .19), (.35, .11)), cv((-1.55, 1.46), (-1.15, 1.63), (-.68, 1.80), (-.2, 1.84), (.35, 1.71)), -1.55, .35, bows=(-1.05, -.12))
c.blade([(0, .25, 1.55), (0, .95, 1.82), (0, 1.75, 2.35)], [(0, 1.45, 1.40), (0, 1.65, 1.76), (0, 1.98, 2.33)], [.09, .07, .008], 'hips', 'side', both=False, n=12)
c.bell('m', (0, 1.38, 1.31), .22, L=.40, flame=1.3)
c.stance({}); c.keep = dict(r=16); c.fx_set(-4, dust=2, wall=2, back=1)
c.drive('idle', 20, {0: {}}, loop=True)
c.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=20, zoom=1.3, shift=(.045, -.075), fov=44), ao_tint=hull('#0a1422'))

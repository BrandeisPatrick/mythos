"""Behemotor, the Rolling Bastion: the hauler that pulls the whole race behind it. A prow like an anvil, a bare reactor open to the sky, and four ring engines so heavy that
the hull looks hung between them. It does not swerve.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Flyer('behemotor', 'Behemotor, the Rolling Bastion', yf=-1.20, yr=1.35, track=(1.66, 1.78), R=(.74, .92), info_h=(1.0, 1.06), pitch=4, rise=.28, number='96', lean=((58, 14, 0), (58, 14, 0)),
          head=-1.3, hip=((.7, -.9, 1.0), (.7, 1.0, 1.05)), attribute='EARTH', level=7, atk=2600, defense=2900, reach=4.0,
          lore='Five tons that brake with light and corner with contempt. The marshals wave the yellow flag not for him, but for whatever stood in the bend.')
w = cv((-3.2, .50), (-2.7, .57), (-1.9, .66), (-.8, .74), (.6, .80), (1.7, .74), (2.3, .62))
top = cv((-3.2, .70), (-2.7, .88), (-1.9, 1.20), (-.8, 1.42), (.6, 1.44), (1.7, 1.40), (2.3, 1.30))
bot = cv((-3.2, .54), (-2.7, .47), (-1.9, .50), (-.8, .54), (.6, .56), (1.7, .64), (2.3, .78))
mid = cv((-3.2, .62), (-1.9, .80), (.6, .98), (2.3, 1.04))
sec = lambda y: creased([(0, bot(y)), (w(y) * .62, bot(y) + .01), (w(y) * .96, mid(y) - .10), (w(y) * 1.03, mid(y)), (w(y) * .99, mid(y) + (top(y) - mid(y)) * .40), (w(y) * .72, top(y) - .01), (0, top(y))], .035)


def armour(t):
    side = view(t, 'side'); f = view(t, 'face')
    coat(t, IRON, t.soft(-2.95 - t.y)); t.paint(ICE, t.soft(-3.17 - t.y, .006) * t.soft(.44 - np.abs(t.x)) * t.soft(.022 - np.abs(t.z - .62)))
    d = View(t, -t.x, -t.y, smoothstep(t.n[:, 2], .3, .6)); t.paint(ICE1, d.text(c.number, (0, 2.28), .34, .21, .17))
    seam(t, d.ink([[(-.42, 2.7), (-.52, 1.75)], [(.42, 2.7), (.52, 1.75)]], .014))


B = c.fuselage(w, top, bot, mid, -3.2, 2.3, sec=sec, seams=(-2.95, -1.85, -.35, 1.85), line=(-2.85, 2.2), dorsal=-9, nose=(.05, 3., .62), tail=(.06, 4., 1.04), num=(1.05, 1.21, .24), team=(-1.1, 1.13, .11), marks=[[(-2.95, .60), (-1.85, .66), (1.85, .74)], [(-.35, 1.30), (1.85, 1.30)]], paint=armour, stripe=(0., .08, ((-9, -1.98),)))
c.canopy(cv((-1.90, .08), (-1.55, .33), (-1.10, .40), (-.70, .38), (-.30, .28)), cv((-1.90, 1.20), (-1.55, 1.46), (-1.10, 1.70), (-.75, 1.74), (-.30, 1.58)), -1.90, -.30, bows=(-1.42, -.80))
for n in SPOTS:
    c.hoop(n, H=.44 if n[0] == 'F' else .54, blades=11 if n[0] == 'F' else 13, plates=5, core=.32)
for y0, x1, z1, hw_ in ((-1.20, 1.08, .98, .34), (1.35, 1.06, 1.02, .42)):       # one thick arm to each ring
    c.blade([(.60, y0 - hw_ - .12, z1), (.85, y0 - hw_, z1), (x1 + .06, y0 - hw_ * .8, z1)], [(.60, y0 + hw_ + .22, z1), (.85, y0 + hw_ + .05, z1), (x1 + .06, y0 + hw_ * .8, z1)], [.30, .26, .22], 'chest' if y0 < 0 else 'hips', gun=[(.7, y0 - 1), (.92, y0 - 1), (.92, y0 + 1), (.7, y0 + 1)], n=7)
# ---- the boast: the reactor, a drum of light behind black ribs
YA, YB, ZC, RC = .0, 1.72, 1.62, .66
g = lathe([(0, YA), (RC * .82, YA), (RC, YA + .12), (RC, YB - .12), (RC * .82, YB), (0, YB)], 40, 1, 50).rot(x=-90).move(0, 0, ZC)


def core(t):
    a = np.arctan2(t.z - ZC, t.x); n = t.noise(.28, 3, 4, stretch=(1, .5, 1)); k = np.clip(np.abs(((t.y - YA) / (YB - YA)) * 5 % 1 - .5) * 2, 0, 1)
    t.paint(t.ramp(1 - k * .75 + n * .35, [(0, DEEP), (.35, lit('#2f9ad6')), (.65, ICE), (1, '#ffffff')]))


c.put(g.use('glow:' + ICE), 'hips', paint=core)
ribs = None
for i in range(6):
    y = YA + (YB - YA) * i / 5; a = np.linspace(-.5, math.pi + .5, 17); r = RC + (.07 if 0 < i < 5 else .03)
    g = tube([(r * math.cos(q), y, ZC + r * math.sin(q)) for q in a], [(.058, .070) if 0 < i < 5 else (.10, .10)] * 17, 8, 1, sharp=40)
    ribs = g if ribs is None else ribs + g
for a in (math.pi / 2,):
    ribs = ribs + tube([((RC + .075) * math.cos(a), YA - .04, ZC + (RC + .075) * math.sin(a)), ((RC + .075) * math.cos(a), YB + .04, ZC + (RC + .075) * math.sin(a))], (.055, .045), 8)
c.put(ribs.use('metal'), 'hips', paint=lambda t: (coat(t, IRON), dots(t, np.arctan2(t.z - ZC, t.x) * RC, ((t.y - YA) / ((YB - YA) / 5) + .5) % 1 - .5, .22, .014, 1., '#9fb4c8')))
c.lance([(.42, -3.75, .60), (.50, -3.1, .56), (.58, -2.2, .56), (.60, -1.2, .58), (.56, -.4, .62)], [(.010, .010), (.075, .10), (.10, .14), (.09, .13), (.02, .03)], 'chest', lit=(.45, .85), tip=.12)      # two rams under the prow
c.bell('m', (.34, 2.22, 1.0), .36, L=.52, flame=1.4, both=True)
c.fx_set(-4.5, R=.40, dust=7, wall=8, arc=2.2)
c.stance({})
c.keep = dict(r=3)
c.drive('idle', 100, {0: {}, 25: dict(z=.04, p=.6, r=-1.5), 50: dict(z=-.02, p=-.5), 75: dict(z=.04, r=1.5)}, loop=True)
H = 48
K = {}
c.gust(K, 22, c.jets, 2.0, 24); c.blow(K, H, 1.25)
c.drive('attack', 88, {12: dict(y=.45, p=-2, z=-.03), 24: dict(y=.60, p=8, z=.12, spinR=1, spinF=1), 35: dict(y=-.70, p=26, z=.70, spinR=3, spinF=3), 41: dict(y=-1.35, p=24, z=.80), H: dict(y=-1.95, p=-5, z=.0, spinR=4, spinF=4), H + 5: dict(y=-2.0, p=-2, z=-.05), H + 17: dict(y=-1.75, p=3, z=.10), 78: dict(y=-.08, p=0, z=.0, spinR=6, spinF=6), 88: dict(spinR=6, spinF=6)}, K, hit=H)
K = {}
c.screen(K, 14, 30, 1.1)
c.drive('defend', 72, {8: dict(yaw=5), 21: dict(yaw=-72, r=-16, z=.12, y=-.1), 36: dict(yaw=-78, r=-20, z=.16, y=-.1), 50: dict(yaw=-74, r=-16, z=.12, y=-.1), 63: dict(yaw=-3, r=2, z=.02, y=0)}, K, guard=(20, 52))
K = {}
c.gust(K, 1, c.jets, 2.0, 24)
c.drive('summon', 68, {0: dict(y=4.6, z=1.6, p=-5), 24: dict(y=.4, z=.60, p=-3), 34: dict(y=-.10, z=-.05, p=2), 42: dict(y=0, z=.18, p=8), 56: dict(z=-.01, p=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=25, yaw=33, pitch=2, zoom=1.22, shift=(0.019, -0.002), fov=46), ao_tint=hull('#0a1422'))

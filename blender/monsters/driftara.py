"""Driftara, Queen of the Hairpin: a crescent moon that races. One long curved blade opens forward around a slim hull, its left horn longer than the right, and between the
horns two rings lean into the bend. She turns inside her own length and cuts with the rim.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Flyer('driftara', 'Driftara, Queen of the Hairpin', yf=-1.0, yr=.12, track=(.5, .90), R=(.3, .52), info_h=(.9, .98), pitch=6, rise=.44, number='5', lean=((0, 0, 0), (20, 26, 0)),
          head=-1.0, hip=((.25, -.60, .9), (.30, .30, .95)), attribute='DARK', level=5, atk=2200, defense=1800, reach=3.4,
          lore='No road has ever led her straight to anyone, and no one she circled has seen the end of the bend. '
               'What you see coming is a new moon; what you feel is its edge.')
w = cv((-2.7, .012), (-2.1, .085), (-1.3, .185), (-.4, .275), (.5, .28), (1.35, .20))
top = cv((-2.7, .865), (-2.1, .92), (-1.3, 1.02), (-.4, 1.14), (.5, 1.18), (1.35, 1.10))
bot = cv((-2.7, .845), (-2.1, .80), (-1.3, .74), (-.4, .68), (.5, .70), (1.35, .82))
mid = cv((-2.7, .855), (-1.3, .875), (.5, .94), (1.35, .97))
c.fuselage(w, top, bot, mid, -2.7, 1.35, seams=(-2.05, -1.30, -.05, .75), steel=-2.05, dorsal=-1.1, tail=(.05, 4., .97), marks=[[(-1.3, .82), (-.05, .80), (.75, .82)]], ny=60)
c.canopy(cv((-1.25, .02), (-.92, .115), (-.45, .175), (.02, .17), (.45, .10)), cv((-1.25, 1.02), (-.92, 1.18), (-.48, 1.35), (-.05, 1.39), (.45, 1.28)), -1.25, .45, bows=(-.82, -.02))
for n in ('RL', 'RR'):
    c.hoop(n, H=.24, blades=11)
c.blade([(.20, -.55, .92), (.32, -.36, .93), (.42, -.20, .94)], [(.22, .75, .94), (.34, .62, .95), (.44, .48, .96)], [.12, .10, .07], 'hips', n=7)
# ---- the crescent
CY = -.15
th = np.radians(np.linspace(-122, 158, 25))                                     # from the right horn round the stern to the long left one
k_ = np.linspace(-1, 1, 25); fat = np.clip(1 - np.abs(k_) ** 2.2, 0, 1)
ro = 1.96 + .30 * np.clip(k_, 0, 1) ** 2; ri = ro - (.03 + .74 * fat)
zz = 1.02 + .34 * np.abs(k_) ** 2.0
LE = [(r * math.sin(a), CY + r * math.cos(a), z) for r, a, z in zip(ro, th, zz)]; TE = [(r * math.sin(a), CY + r * math.cos(a), z - .02) for r, a, z in zip(ri, th, zz)]


def moon(t):
    r, a = np.hypot(t.x, t.y - CY), np.arctan2(t.x, t.y - CY); a = np.where(a < math.radians(-150), a + 2 * math.pi, a)
    out = np.interp(a, th, ro); inn = np.interp(a, th, ri)
    coat(t, NAVY); coat(t, GUN, t.soft(out - .30 - r) * t.soft(.95 - np.abs(np.interp(a, th, k_)) * 1.35))
    seam(t, t.band(r, out - .30, .012) * t.soft(.95 - np.abs(np.interp(a, th, k_)) * 1.35)); f = (a / math.radians(20)) % 1
    seam(t, t.band((f - .5) * math.radians(20) * r, 0, .012) * t.soft(r - inn - .05) * t.soft(out - .14 - r) * t.soft(math.radians(82) - np.abs(a)))
    d = out - r
    t.paint('#02050a', t.soft(.10 - d)); t.paint(ICE, t.band(d, .055, .034)); t.paint(ICE1, t.band(d, .055, .014))
    V = View(t, -t.x, 0 - t.y, smoothstep(np.abs(t.n[:, 2]), .2, .5)); t.paint(ICE1, V.text(c.number, (-.62, -1.36), .34, .23, .17))


c.put(sheet(LE, TE, .015 + .145 * fat, 64), 'hips', paint=moon)
c.blade([(0, .30, 1.12), (0, .95, 1.34), (0, 1.75, 1.88)], [(0, 1.60, 1.02), (0, 1.72, 1.34), (0, 1.95, 1.86)], [.09, .07, .008], 'hips', 'side', both=False, n=12)
c.bell('m', (.34, 1.42, .94), .22, L=.46, flame=1.1, both=True)
TR = c.smoke('trail', [(1.2 * math.cos(a) + .2, -1.5 + 1.7 * math.sin(a), .30) for a in np.radians(np.linspace(60, -80, 5))], .26, 60)
c.fx_set(-3.6, dust=4)
c.cardfx = False                                                                # her card is a frame of the blow: without the dust
c.stance({})
c.keep = dict(r=15)
c.drive('idle', 90, {0: {}, 22: dict(z=.06, r=-6, yaw=-4), 45: dict(z=-.02, r=3), 68: dict(z=.06, r=7, yaw=4)}, loop=True)
H = 40                                                                          # she drifts past him, turning, and the outer edge of the moon runs along him
K = {}
c.gust(K, 12, c.jets, 2.1, 22)
c.graze(K, H - 1, (.1, -3.75, 1.15), (-1, -.55, .25), 2.0, spread=.30, lag=.7)
c.drive('attack', 78, {12: dict(y=.35, yaw=-16, r=-8), 22: dict(y=-.20, x=.70, yaw=-50, r=-34, z=.18), 28: dict(y=-.85, x=.85, yaw=-10, r=-16, z=.24), 34: dict(y=-1.45, x=.60, yaw=78, r=14, z=.26), H: dict(y=-1.75, x=.10, yaw=186, r=20, z=.22), H + 5: dict(y=-1.80, x=-.45, yaw=276, r=18, z=.20), H + 11: dict(y=-1.35, x=-.75, yaw=340, r=2, z=.14), H + 19: dict(y=-.6, x=-.40, yaw=364, r=-12, z=.08), 72: dict(y=-.02, x=0, yaw=361, r=0, z=.0), 78: dict(yaw=360)}, K, hit=H, step=1)
K = {}
c.screen(K, 11, 22)
c.drive('defend', 64, {7: dict(yaw=8), 18: dict(yaw=182, r=-22, p=-20, z=.30, y=-.35), 30: dict(yaw=186, r=-20, p=-24, z=.34, y=-.35), 45: dict(yaw=182, r=-22, p=-20, z=.30, y=-.35), 57: dict(yaw=356, r=4, p=0, z=.04, y=0), 64: dict(yaw=360)}, K, guard=(17, 47))
K = {}
c.gust(K, 1, c.jets, 2.1, 20)
c.drive('summon', 62, {0: dict(y=3.0, x=-2.0, z=1.2, yaw=95, r=-50), 14: dict(y=1.0, x=-.9, z=.6, yaw=70, r=-46), 28: dict(y=-.15, x=0, z=.15, yaw=8, r=-20), 38: dict(yaw=-6, z=.14, r=8), 52: dict(yaw=0, z=.0, r=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=49, yaw=4, pitch=12, zoom=1.17, shift=(-0.059, -0.053), fov=46), ao_tint=hull('#0a1422'))

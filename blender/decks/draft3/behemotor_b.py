"""DRAFT, still only. Behemotor B: a dragster that drags a captive star. The longest nose of the fleet, and behind it four sickles that hold a small sun."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from racer import *

S, RS = A(0, 2.10, 1.24), .88
c = Flyer('behemotor', 'Behemotor, the Rolling Bastion', yf=-.9, yr=-.15, track=(.5, 1.62), R=(.3, .56), info_h=(1.0, .92), pitch=-6, rise=1.0, number='96', lean=((0, 0, 0), (40, 24, 0)), head=-1.6, hip=((.2, -.7, 1.0), (.3, .1, 1.0)), attribute='EARTH', level=7, atk=2600, defense=2900, lore='draft')
w = cv((-5.0, .014), (-4.1, .08), (-3.0, .16), (-1.9, .25), (-.9, .35), (.1, .42), (.95, .34)); top = cv((-5.0, .93), (-4.1, .98), (-3.0, 1.06), (-1.9, 1.17), (-.9, 1.30), (.1, 1.42), (.95, 1.46))
bot = cv((-5.0, .91), (-4.1, .85), (-3.0, .79), (-1.9, .73), (-.9, .68), (.1, .70), (.95, .92)); mid = cv((-5.0, .92), (-1.9, .95), (.1, 1.04), (.95, 1.16))
c.fuselage(w, top, bot, mid, -5.0, .95, seams=(-4.0, -3.0, -2.0, -.10), steel=-4.0, dorsal=-1.9, tail=(.05, 4., 1.18), team=(-2.45, 1.02, .06), marks=[[(-3.0, .90), (-2.0, .86), (-.1, .84)]])
c.canopy(cv((-1.85, .02), (-1.45, .13), (-.95, .21), (-.45, .21), (.10, .12)), cv((-1.85, 1.18), (-1.45, 1.38), (-.98, 1.56), (-.5, 1.62), (.10, 1.53)), -1.85, .10, bows=(-1.36, -.42))
for n in ('RL', 'RR'):
    c.hoop(n, H=.24, blades=11)
c.blade([(.28, -1.45, .98), (.70, -.95, .97), (1.14, -.50, .95)], [(.32, .60, .98), (.70, .42, .96), (1.14, .28, .94)], [.14, .11, .08], 'hips', n=10, seams=([(.68, -.9), (.72, .4)],))


def sun(t):
    d = np.stack([t.x, t.y, t.z], 1) - S; d = d / np.linalg.norm(d, axis=1)[:, None]; e = A(.52, -.85, .05); c_ = np.clip(d @ (e / np.linalg.norm(e)), 0, 1)       # bright in the middle, deep at the rim, like a ball of gas
    n = t.noise(.50, 5, 3, stretch=(1, .45, 1)); f = t.noise(.10, 4, 8, stretch=(1, .3, 1))
    t.paint(t.ramp(c_ * 1.02 + n * .22 + f * .16, [(0, lit('#0c5c92')), (.30, LIGHT), (.62, ICE), (.86, ICE1), (1.05, '#ffffff')]))


c.put(ball((RS,) * 3, 48, 32).move(*S).use('glow:' + ICE), 'hips', paint=sun)
# ---- four sickles round the star, set like an X, their points far behind it
ph = np.radians(np.linspace(4, 150, 24)); k = np.linspace(0, 1, 24); fat = np.sin(np.pi * np.clip(k * .84 + .16, 0, 1)) ** 1.1; fat[-1] = 0
ri = 1.10 + .16 * k + 1.25 * k ** 3; ro = ri + .03 + .66 * fat
for q, ax in ((1, A(1, 0, .62)), (-1, A(-1, 0, .62)), (2, A(1, 0, -.62)), (-2, A(-1, 0, -.62))):
    ax = ax / np.linalg.norm(ax)
    I, O = [tuple(S + A(0, -1, 0) * r * math.cos(p) + ax * r * math.sin(p)) for r, p, j in zip(ri, ph, k)], [tuple(S + A(0, -1, 0) * r * math.cos(p) + ax * r * math.sin(p)) for r, p, j in zip(ro, ph, k)]

    def sickle(t, ax=ax):
        d = np.stack([t.x, t.y, t.z], 1) - S; u, v = d @ ax, -d[:, 1]; r, a = np.hypot(u, v), np.arctan2(u, v); a = np.where(a < -1, a + 2 * math.pi, a); i_, o_ = np.interp(a, ph, ri), np.interp(a, ph, ro)
        coat(t, NAVY); m = t.soft(r - i_ - .17) * t.soft(o_ - .10 - r); coat(t, GUN, m); seam(t, t.band(r - i_, .17, .012) * t.soft(o_ - .10 - r))
        for q_ in range(1, 6):
            seam(t, t.soft(.006 - np.abs(a - .42 * q_) * r) * m)
        t.paint('#020304', t.soft(.095 - (r - i_))); t.paint(ICE, t.band(r - i_, .050, .040)); t.paint(ICE1, t.band(r - i_, .050, .015))
        t.light(.5, smoothstep(r - i_, .55, .0), ICE)
    c.put(sheet(O, I, .02 + .15 * fat, 48), 'hips', paint=sickle)
JET = c.plasma('star', tuple(S + A(0, RS * .75, 0)), (0, 1, .06), 2.6, .62)
c.stance({}); c.keep = dict(r=20); c.fx_set(-6, dust=2, wall=2, back=1)
c.drive('idle', 20, {0: {}}, loop=True)
c.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=14, zoom=1.2, fov=44), ao_tint=hull('#0a1422'))

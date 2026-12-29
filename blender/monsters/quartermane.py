"""Quartermane, Lion of the Boulevard: the muscle car of the fleet. A bonnet without end, a low roof far back, and behind it an air brake of five broad blades that
stands open like a fan.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Flyer('quartermane', 'Quartermane, Lion of the Boulevard', yf=-1.55, yr=1.0, track=(1.02, 1.26), R=(.42, .66), info_h=(.52, .62), pitch=5, rise=.30, number='68', lean=((24, 20, 0), (30, 24, 0)),
          head=-1.2, hip=((.5, -1.2, .6), (.5, .8, .7)), attribute='FIRE', level=5, atk=2300, defense=1500, reach=3.6,
          lore='He lies along the boulevard and lets the lights change twice. On the third green he opens his fan, and the street remembers '
               'the length of a quarter mile by the width of his shadow.')
w = cv((-3.3, .30), (-3.0, .38), (-2.3, .48), (-1.3, .52), (-.3, .58), (.7, .74), (1.5, .60), (1.95, .50))
top = cv((-3.3, .60), (-3.0, .68), (-2.3, .82), (-1.3, .93), (-.3, 1.00), (.7, 1.04), (1.5, 1.04), (1.95, 1.0))
bot = cv((-3.3, .50), (-3.0, .45), (-2.3, .42), (-1.3, .38), (-.3, .36), (.7, .38), (1.5, .46), (1.95, .58))
mid = cv((-3.3, .55), (-2.3, .64), (-.3, .70), (.7, .76), (1.95, .80))
sec = lambda y: creased([(0, bot(y)), (w(y) * .55, bot(y) + .01), (w(y) * .93, mid(y) - .12 * (mid(y) - bot(y)) / .3), (w(y) * 1.05, mid(y)), (w(y) * .97, mid(y) + (top(y) - mid(y)) * .45), (w(y) * .70, top(y) - .02), (w(y) * .30, top(y) - .035), (w(y) * .22, top(y) + .03), (0, top(y) + .035)], .025)


def bonnet(t):
    t.paint(ICE, t.soft(-3.268 - t.y, .006) * t.soft(.26 - np.abs(t.x)) * t.soft(.018 - np.abs(t.z - .55)))
    d = view(t, 'hood', 0)
    for q in (1, -1):
        seam(t, d.ink([[(q * .30, -2.6), (q * .40, -.45)], [(q * .40, -.45), (q * .12, -.30)]], .013))
        for i in range(4):
            seam(t, d.ink([[(q * .22, -1.15 + .11 * i), (q * .34, -1.10 + .11 * i)]], .035), -.02)
    roundel_ = View(t, -t.x, -1.95 - t.y, smoothstep(t.n[:, 2], .2, .5)); t.paint(ICE1, roundel_.text(c.number, (0, 0), .34, .20, .17))


B = c.fuselage(w, top, bot, mid, -3.3, 1.95, sec=sec, seams=(-2.75, -.30, 1.20), line=(-2.7, 1.8), dorsal=-9, tail=(.05, 4., .78), nose=(.05, 3., .55), team=(-.55, .87, .085), marks=[[(-2.75, .54), (-1.3, .52), (1.2, .54)], [(.35, .92), (1.2, .94)]], paint=bonnet, stripe=(0., .075, ((-9, -1.68),)))
c.canopy(cv((-.42, .06), (-.10, .33), (.35, .43), (.80, .41), (1.35, .30)), cv((-.42, 1.04), (-.10, 1.21), (.35, 1.36), (.75, 1.37), (1.35, 1.17)), -.42, 1.35, bows=(.02, .72), base=lambda y: top(y) + .01)
for n in SPOTS:
    c.hoop(n, H=.28 if n[0] == 'F' else .36, blades=9 if n[0] == 'F' else 13)
c.blade([(.45, -2.15, .60), (.62, -1.80, .58), (.80, -1.55, .55)], [(.50, -.75, .62), (.64, -.95, .60), (.80, -1.15, .56)], [.14, .11, .08], 'chest', n=8)
c.blade([(.55, .0, .68), (.75, .40, .68), (.94, .75, .66)], [(.55, 1.70, .72), (.78, 1.55, .72), (.96, 1.35, .68)], [.18, .14, .10], 'hips', n=8, seams=([(.75, .3), (.78, 1.6)],))
# ---- the scoop: light in the bonnet
c.put(tube([(0, -1.15, 1.02), (0, -.95, 1.07), (0, -.55, 1.06), (0, -.25, 1.01)], [(.20, .085), (.20, .10), (.17, .07), (.08, .01)], 14, 4, cap='flat', sharp=50).use('bone'), 'chest', paint=lambda t: (coat(t, NAVY), t.paint(ICE, t.soft(-1.145 - t.y, .004)), t.paint('#02050a', t.soft(-1.145 - t.y, .004) * t.stripes(t.x, .08, .35))))
# ---- the boast: nine fins from one root, open like a hand
N, WIDE = 5, [(0, .10), (.12, .11), (.30, .17), (.88, .30), (1.0, .27)]         # half width along a blade: broad and flat, cut off straight at the end
for i in range(N):
    a = math.radians(14 + 152 * i / (N - 1)); k = math.sin(a) ** .7
    u, L = A(math.cos(a), 0, math.sin(a)), 1.02 + .72 * k
    v = A(-math.sin(a), 0, math.cos(a)); o = A(0, 1.42, .92)
    c.bone(f'fan{i}', c.at(*o), c.at(*(o + u * .5)), 'hips')                       # each blade turns on the common root, like a hand
    P = lambda r, side: tuple(o + u * r * L + A(0, .06 + .52 * r ** 1.6, 0) + v * side)
    le, te = [P(r, -w_) for r, w_ in WIDE], [P(r + (.0 if r < 1 else .05), w_) for r, w_ in WIDE]

    def brake(t, L=L, o=o, u=u, v=v):
        d3 = np.stack([t.x, t.y, t.z], 1) - o; r, s_ = (d3 @ u) / L, d3 @ v; half = np.interp(r, *zip(*WIDE)); d = np.minimum(half - np.abs(s_), (1.0 + .025 - r) * L)
        coat(t, NAVY); coat(t, GUN, t.soft(d - .09) * t.soft(r - .30)); seam(t, t.band(d, .09, .012) * t.soft(r - .30)); seam(t, t.band(r, .62, .014) * t.soft(d - .09)); seam(t, t.band(r, .30, .012))
        for y_ in (.38, .70):                                                  # two pairs of holes, as an air brake has them
            for q in (-.42, .42):                                              # two small ones far apart: they never touch
                o_ = t.soft(.017 - np.hypot(s_ - q * (half - .09), (r - y_ - .06) * L)); seam(t, o_, -.012); t.paint('#02050a', o_)
        t.paint('#02050a', t.soft(.064 - d) * t.soft(r - .20)); t.paint(ICE, t.band(d, .038, .030) * t.soft(r - .20)); t.paint(ICE1, t.band(d, .038, .011) * t.soft(r - .20))
    c.put(sheet(le, te, [.07, .07, .065, .055, .04], 16), f'fan{i}', paint=brake)
c.put(lathe([(0, -.10), (.34, -.10), (.40, .0), (.34, .14), (0, .14)], 28, 1, 40).rot(x=-90).move(0, 1.52, .92).use('metal'), 'hips', paint=lambda t: (coat(t, IRON), t.paint(ICE, t.band(np.hypot(t.x, t.z - .92), .30, .022))))
c.bell('m', (.26, 1.88, .76), .26, L=.46, flame=1.3, both=True)
c.fx_set(-3.9, R=.30, dust=6)
c.stance({})
c.keep = dict(r=4)
c.drive('idle', 90, {0: {}, 22: dict(z=.04, r=-2, p=.8), 45: dict(z=-.02, r=2, p=-.6), 68: dict(z=.04, r=3)}, loop=True, shake=.004)
H = 40                                                                          # he rears up on his hind rings, the whole bonnet comes down on him, and the brake flies open


def fan(K, steps):
    """{frame: how far the hand is open}: 1 as it stands at rest, .3 a closed hand (one blade behind the other), 1.15 wide."""
    f = sorted(steps); k = pchip(f, [steps[i] for i in f])
    for j in range(f[0], f[-1] + 1):
        w_ = float(k(j)); ax = A(*(c.Rot @ A(0, 1, 0)))
        for i in range(N):
            a = (76 - 38 * i) * (1 - w_); q = Quaternion(Vector(ax), -math.radians(a))
            K.setdefault(j, {})[f'fan{i}'] = dict(rot=tuple(math.degrees(v) for v in q.to_euler('XYZ')), loc=tuple(ax * .085 * (i - 2) * min(1, max(0, 1 - w_) * 1.6)))


K = {}
c.gust(K, 12, c.jets, 2.5, 26)
fan(K, {0: 1, 8: .95, 20: .34, 33: .30, H: .55, H + 4: 1.17, H + 12: 1.12, H + 26: 1, 76: 1})
c.graze(K, H + 1, (0, -5.1, .9), (0, -1, -.05), 1.7, spread=.65)
c.drive('attack', 76, {10: dict(y=.40, p=-3, z=-.04), 18: dict(y=.65, p=4, z=.0), 27: dict(y=.35, p=27, z=.10), 33: dict(y=-.55, p=33, z=.16), 37: dict(y=-1.45, p=24, z=.12), H: dict(y=-1.95, p=9, z=.05), H + 3: dict(y=-2.30, p=-5, z=.02), H + 6: dict(y=-2.20, p=-3, z=.0), H + 12: dict(y=-1.35, p=8, z=.10), H + 19: dict(y=-.75, p=-1, z=.02), 70: dict(y=-.04, p=0)}, K, hit=H, step=1)
K = {}
c.screen(K, 11, 26)
c.drive('defend', 64, {8: dict(z=.04), 18: dict(yaw=148, y=-.5, r=-10, z=.10), 24: dict(yaw=160, y=-.6, r=0), 44: dict(yaw=158, y=-.6, z=.08), 56: dict(yaw=350, y=0, r=8, z=.04), 64: dict(yaw=360)}, K, guard=(17, 46))
K = {}
c.gust(K, 1, c.jets, 2.4, 20)
c.drive('summon', 62, {0: dict(y=4.6, p=2, z=.2), 20: dict(y=.3, p=0, z=.05), 27: dict(y=-.25, p=-6, z=.0), 38: dict(y=0, p=10, z=.15), 50: dict(p=-1, z=.0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=68, yaw=32, pitch=-2, zoom=1.34, shift=(-0.010, -0.033), fov=46), ao_tint=hull('#0a1422'))

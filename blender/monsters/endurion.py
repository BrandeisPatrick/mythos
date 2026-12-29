"""Endurion, Watchman of the Long Night: a flying wing for the race that lasts till morning. One piece from tip to tip, a bar of light along the whole of its front, a tall
fin behind the canopy. It fights from afar: the bar gathers in two lamps, and two beams meet on the target.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Flyer('endurion', 'Endurion, Watchman of the Long Night', yf=-1.3, yr=.72, track=(1.0, 1.10), R=(.3, .56), info_h=(.8, .96), pitch=5, rise=.42, number='24', lean=((0, 0, 0), (10, 4, 0)),
          head=-1.2, hip=((.4, -.7, .8), (.4, .6, .82)), attribute='LIGHT', level=6, atk=2300, defense=2100, range='ranged',
          lore='While the others sleep it is still driving. It has seen every hour of the night twice, and what it lights up has no hour left to hide in.')
w = cv((-3.3, .02), (-2.6, .22), (-1.9, .48), (-1.2, .88), (-.4, 1.46), (.35, 2.06), (.75, 2.30), (1.05, 2.26), (1.6, 1.75))
top = cv((-3.3, .82), (-2.6, .92), (-1.9, 1.02), (-1.2, 1.09), (-.4, 1.12), (.35, 1.11), (1.05, 1.07), (1.6, .98))
bot = cv((-3.3, .79), (-2.6, .70), (-1.9, .62), (-1.2, .58), (-.4, .57), (.35, .60), (1.05, .68), (1.6, .80))
mid = lambda y: .805 + .02 * np.clip((np.asarray(y) + 3.3) / 4.9, 0, 1)
hw = cv((-3.3, .02), (-2.6, .20), (-1.9, .36), (-1.2, .46), (.35, .50), (1.6, .42))


def sec(y):
    a, z, b, m, h = w(y), top(y), bot(y), float(mid(y)), min(hw(y), w(y) * .92)
    e = .035 + .03 * min(a, 1)                                                   # a thin edge outside, the hull swells only in the middle
    return creased([(0, b), (h * .60, b + .01), (h + (a - h) * .22, m - e * 1.5), (a * .985, m - e * .55), (a, m), (a * .985, m + e * .55), (h + (a - h) * .25, m + e * 1.9), (h * .72, z - (z - m) * .22), (h * .26, z), (0, z)], .02)


def wing(t):
    a, y = np.abs(t.x), t.y; e = w(y); V = view(t, 'deck', 0); up = smoothstep(np.abs(t.n[:, 2]), .2, .5)
    # the bar of light: along the whole front edge, from the nose to the tips
    d = np.abs(e - a) * np.interp(y, [-3.3, -1.9, .3, .75], [.95, .80, .75, .3])
    f = t.soft(.70 - y, .02) * t.soft(y + 3.12)
    t.paint('#02050a', t.soft(.105 - d) * f); t.paint(ICE, t.soft(.068 - d) * f); t.paint(ICE1, t.soft(.034 - d) * f)
    coat(t, GUN, up * t.soft(a - .62) * t.soft(y - .98)); seam(t, t.band(y, .98, .012) * t.soft(a - .55) * up)
    for x0 in (.62, 1.72):
        seam(t, t.band(a, x0, .012) * up * t.soft(e - .14 - a) * t.soft(y + .9))


c.fuselage(w, top, bot, mid, -3.3, 1.6, sec=sec, seams=(-2.55,), steel=None, line=(9, 9.5), dorsal=-9, tail=(.04, 5., .87), paint=wing, stripe=(0., .07, ()), bones=('hips', 'chest'))
c.canopy(cv((-1.95, .03), (-1.55, .16), (-.95, .25), (-.35, .24), (.25, .13)), cv((-1.95, 1.01), (-1.55, 1.19), (-1.0, 1.37), (-.5, 1.40), (.25, 1.24)), -1.95, .25, bows=(-1.45, -.42))
for n in ('RL', 'RR'):
    c.hoop(n, H=.40, blades=13)
    q = SPOTS[n][0]; M = euler(10, q * 4, 0)                                     # the same turbine seen from below
    d = lathe([(0, .0), (.42, .0), (.42, -.05), (.12, -.07), (.05, -.16), (0, -.18)], 30, 1, 60).move(0, 0, -.23); d.p0 = d.v.copy(); d.v = c.at(d.v @ M.T + A(q * 1.10, .72, .96))
    c.add(d.use('glow:' + ICE).brush(lambda t: fan_light(t, .42, 13)), 'wheel' + n)
c.blade([(0, -.05, 1.18), (0, .55, 1.40), (0, 1.20, 1.86), (0, 1.95, 2.35)], [(0, 1.45, .98), (0, 1.62, 1.36), (0, 1.88, 1.80), (0, 2.15, 2.33)], [.10, .08, .05, .008], 'hips', 'side', both=False, num=(1.42, 1.50, .28), seams=([(.75, 1.2), (1.45, 1.75)],))
c.blade([(2.24, .30, .84), (2.33, .72, 1.12), (2.44, 1.30, 1.52)], [(2.24, 1.32, .84), (2.33, 1.40, 1.12), (2.44, 1.62, 1.50)], [.07, .05, .008], 'hips', 'side', n=10)
for q in (1, -1):                                                              # the two lamps under the wing that throw the beams
    g = lathe([(0, 0), (.10, 0), (.13, .05), (.14, .30), (.11, .90), (.03, 1.25), (0, 1.25)], 22, 1, 50).rot(x=-90).move(q * .62, -1.55, .60)
    c.put(g.use('metal'), 'chest', paint=lambda t: (coat(t, IRON), t.paint(t.ramp(np.hypot(np.abs(t.x) - .62, t.z - .60) / .10, [(0, '#ffffff'), (.6, ICE), (1, DEEP)]), t.soft(-1.545 - t.y, .004)), t.paint(ICE, t.band(t.y, -1.42, .016))))
c.bell('m', (.27, 1.50, .86), .25, L=.46, flame=1.2, both=True)
END = A(0, -6.2, 1.2)
c.fx_set(-6.2, R=.28, arc=1.5, high=1.2)
BEAM = []
for q, n in ((1, 'L'), (-1, 'R')):                                              # two soft beams, widest at the target, clear at the rim
    p = c.at(q * .62, -1.60, .60); d = END - p; L_ = np.linalg.norm(d); d /= L_
    b = c.fx('beam' + n, p, d, 1.); BEAM.append(b)
    s1 = np.cross(d, UP); s1 /= np.linalg.norm(s1)
    for ax in (s1, np.cross(s1, d)):
        Y = np.linspace(0, 1, 15)
        v = np.vstack([p + np.outer(Y * L_, d) + np.outer((.09 + .16 * Y) * w_, ax) for w_ in (-1, -.5, 0, .5, 1)])
        al = np.concatenate([a * .95 * smoothstep(Y, 0, .04) * (1 - .35 * smoothstep(Y, .8, 1)) for a in (0, .45, 1, .45, 0)])
        f = [(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i) for j in range(4) for i in range(14)]
        c.add(Geo(v, f, np.column_stack([np.tile(rgb(lit('#b8ecff')), (75, 1)), al]), mat='fx', sharp=180), b)
c.stance({})
c.keep = dict(r=8)
c.drive('idle', 96, {0: {}, 24: dict(z=.06, r=-5, p=.8), 48: dict(z=-.02, r=2, p=-.6), 72: dict(z=.06, r=6)}, loop=True)
# attack: he slides out to his left, lays himself on the other side and comes across; while the light that ran along the wings leaves the two lamps, the whole wing tilts through from one side to the other, the beams stay on their point; the last of it pulls him up and home
H, LONG = 40, 80
WAY = {0: {}, 8: dict(x=.16, y=.12, z=.34, p=4, r=22), 16: dict(x=.46, y=.16, z=.74, p=6, r=26, yaw=-3), 24: dict(x=.50, y=.06, z=.66, p=2, r=-36, yaw=-5), 31: dict(x=.28, y=-.02, z=.60, p=-1, r=-54, yaw=-3), H: dict(x=-.18, y=.0, z=.42, p=0, r=-6, yaw=2),
       46: dict(x=-.42, y=.10, z=.58, p=7, r=26, yaw=4), 52: dict(x=-.48, y=.28, z=1.12, p=22, r=36, yaw=3), 60: dict(x=-.30, y=.26, z=.92, p=17, r=14, yaw=1), 69: dict(x=-.08, y=.08, z=.30, p=4, r=0), LONG: {}}


def over_(q):
    """One value of the way, at any frame, as drive() has it."""
    t = {0: 0, LONG: 0, **{f: k[q] for f, k in WAY.items() if q in k}}; x = sorted(t)
    return pchip(x, [t[f] for f in x])


WAY_ = {q: over_(q) for q in ('x', 'y', 'z', 'p', 'r', 'yaw')}


def ride(P, f):
    """Where a point of the hull is at this frame, and where the target is, both as the effects of the road see them (they go along with it, but do not tip with the hull)."""
    e = {q: float(v(f)) for q, v in WAY_.items()}; pv = A(0, c.yr, c.R[1])
    return pv + euler(-e['p'], e['r'] + c.keep['r'], 0) @ (np.asarray(P, float) - pv), euler(z=e['yaw']).T @ (END - A(e['x'], e['y'], e['z']))


def turn_(a, b):
    return tuple(math.degrees(x) for x in Vector(tuple(a)).rotation_difference(Vector(tuple(b))).to_euler('XYZ'))


K = {}
for i, (b, d) in enumerate(c.f_sp):                                             # ten sparks of it, five on either wing
    q, f0 = (1, -1)[i % 2], 5 + 3 * (i // 2)
    for j in range(15):
        u = j / 14; Y = .62 - 2.15 * u ** 1.15; X = float(w(Y)) - .06; h = c.bones[b][0]; p = c.at(q * (X + (.62 - X) * smoothstep(u, .80, 1)), Y, .86 - .22 * float(smoothstep(u, .75, 1)))
        t = c.at(q * float(w(Y - .1)), Y - .1, 0) - c.at(q * float(w(Y)), Y, 0); a_, b_ = ride(p, f0 + j)[0], ride(p + t, f0 + j)[0]
        K.setdefault(f0 + j, {})[b] = dict(scale=max(2.8 * math.sin(math.pi * min(.97, .15 + .85 * u)), HIDDEN), loc=tuple(a_ - h), rot=turn_(d, b_ - a_))
    K.setdefault(f0 - 1, {})[b] = dict(scale=HIDDEN, loc=(0, 0, 0)); K.setdefault(f0 + 15, {})[b] = dict(scale=HIDDEN, loc=(0, 0, 0))
for b in BEAM:                                                                  # the beams stay in the lamps with one end and on the target with the other, however the wing lies
    h, d0 = A(*c.bones[b][0]), END - A(*c.bones[b][0]); K.setdefault(31, {})[b] = dict(scale=HIDDEN)
    for f in range(32, H + 9):                                                   # out before he pulls up
        long = min(1, .06 + .94 * ((f - 32) / (H - 32)) ** 1.3); wide = .45 + .90 * long if f <= H + 3 else 1.35 * (1 - (f - H - 3) / 6); a_, e_ = ride(h, f)
        K.setdefault(f, {})[b] = dict(scale=(wide, long * float(np.linalg.norm(e_ - a_) / np.linalg.norm(d0)), wide), loc=tuple(a_ - h), rot=turn_(d0, e_ - a_))
    K.setdefault(H + 9, {})[b] = dict(scale=HIDDEN)
c.gust(K, 17, c.jets, 1.9, 16); c.gust(K, 44, c.jets, 2.2, 14)
c.drive('attack', LONG, WAY, K, hit=H, step=1)
K = {}
c.screen(K, 12, 26)
c.drive('defend', 64, {8: dict(z=.06), 18: dict(p=58, z=.75, y=.55, r=-8), 30: dict(p=62, z=.80, y=.55, r=-10), 46: dict(p=58, z=.75, y=.55, r=-8), 57: dict(p=-2, z=.05, y=0, r=0)}, K, guard=(16, 48))
K = {}
c.gust(K, 1, c.jets, 2.2, 20)
c.drive('summon', 62, {0: dict(y=4.0, z=2.0, p=-16, r=34), 18: dict(y=1.0, z=.55, p=-6, r=26), 30: dict(y=-.2, z=.10, p=12, r=-4), 42: dict(y=0, z=.16, p=5), 54: dict(z=.0, p=-1)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=18, yaw=26, pitch=-4, zoom=1.40, shift=(0.037, -0.052), fov=46), ao_tint=hull('#0a1422'))

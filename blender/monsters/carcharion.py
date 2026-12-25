"""Carcharion, White Verdict: the great white. A barrel of muscle, a ragged water line breaking
over its back like surf, old harpoon scars healed with gold, and jaws that slide forward when they close."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#2368c8', '#17489a', '#74b4f0')

hull = Hull([(-1.78, 1.22, .15, .12, .09, 2), (-1.45, 1.18, .25, .21, .17, 2), (-1.1, 1.15, .36, .32, .30, 2.1), (-.6, 1.14, .465, .43, .43, 2.1), (-.1, 1.14, .49, .47, .45, 2.05),
             (.5, 1.15, .39, .39, .34, 2), (1.0, 1.17, .23, .25, .20, 2), (1.45, 1.19, .12, .115, .10, 2), (1.8, 1.2, .085, .05, .05, 2)], nose=.26,
            warp=lambda P, v, y: P * 1 + np.stack([np.sign(P[..., 0]) * .022 * np.exp(-((y + 1.33) / .12) ** 2 - ((v - .55) / .2) ** 2), 0 * y, .02 * np.exp(-((y + 1.33) / .14) ** 2 - ((v - .55) / .25) ** 2)], -1))
m = Shark('carcharion', 'Carcharion, White Verdict', hull, [-.72, -.35, .05, .48, .9, 1.3, 1.78], jaw=dict(y0=-1.46, y1=-.95, w=.315),
          type='Great White', level=6, atk=2400, defense=1800, accent='#ff6a3a', range='melee', reach=3.6,
          lore='It circles a ship three times before it judges. No crew has ever asked what the fourth circle is for.')
m.style = dict(yaw=5, tail=11, curve=14, droop=-1.5, lag=.6, gape=25, fins=dict(pec1=1, pec2=1.4))
S = -.62


LINE = lambda y: .40 + .11 * np.sin(y * 5.2 + 1) - .50 * smoothstep(-y, .95, 1.45) - .25 * smoothstep(y, .7, 1.6)


def surf(t, back):
    """The white of the flank breaks over the back: a second line of foam runs ahead of it, with a few round flecks thrown upwards."""
    d = t.x - LINE(t.y) + t.noise(.26, 11, 2, on='w') * .17
    on = back * smoothstep(t.y, -.98, -.75) * smoothstep(-t.y, -1.6, -1.2)
    ahead = t.soft((.048 + .034 * t.noise(.2, 5, 1, on='w')) - np.abs(d - .19 - .06 * np.sin(t.y * 9)), .008)
    t.light(.35, smoothstep(.17 - d, 0, .12) * on, '#bfe2fb')
    t.paint('#f4fbff', ahead * on * .92).raise_(.005, ahead * on)
    p, k = t.spots(.19, .034, 6, on='w', vary=.7, jitter=.9)
    t.paint('#eaf7ff', p * on * (d > .24) * (d < .56) * (k > .35) * .9)


def scar(t, back):
    surf(t, back)
    for i, (a, b) in enumerate((((-.02, .92), (.16, .28)), ((.07, .95), (.25, .33)), ((.16, .97), (.33, .42)))):
        d = np.abs(t.y - (a[0] + (a[1] - t.x) * .27)) - .012 * np.sin(np.clip((t.x - b[1]) / (a[1] - b[1]), 0, 1) * math.pi)
        q = t.soft(-d) * (t.x > b[1]) * (t.x < a[1]) * (t.wx > 0)
        t.shade(.5, t.soft(.020 - d - .012) * (t.x > b[1]) * (t.x < a[1]) * (t.wx > 0), '#0a2560')
        t.paint(GOLD, q).raise_(-.005, q)


skin = coat(line=LINE, wobble=.17, every=.26, pattern=scar,
            gill=dict(y=-.76, step=.078, low=-.46, high=.62, width=.026), mark=dict(at=(0, -.42), size=.40), seam=(-.4, 1.7, .22), eyes=(.285, -1.34, 1.24, .055), nose=(-1.62, -.35, .06))
m.body(skin, fine=.032, coarse=.07, cols=64, up=.13, down=.09, chin=.12)
m.gums(.022)
m.teeth((14, 12), (.135, .10), wide=.78)
m.eye(-1.34, .30, .052, brow=22)

pec = m.finbones('pec', [(.36, -.30, 1.0), (.75, -.02, .86), (1.12, .30, .74)], 'chest')
m.fin('pec', [(.30, -.42, 1.02), (.62, -.24, .92), (.95, .06, .80), (1.17, .40, .71)], [(.30, .06, 1.0), (.55, .12, .92), (.88, .30, .81), (1.13, .47, .72)], .10,
      finish_fin(under=MILK, tip=DEEP, tip_at=.86, rays=1), pec, mirror=True)
d = m.finbones('dors', [(0, -.02, 1.5), (0, .22, 1.95), (0, .38, 2.25)], 'chest', '')
m.fin('dors', [(0, -.22, 1.50), (0, .0, 1.76), (0, .20, 2.04), (0, .40, 2.26)], [(0, .42, 1.50), (0, .31, 1.64), (0, .32, 1.95), (0, .44, 2.25)], .11, finish_fin(tip=CORAL, tip_at=.80, rays=1), d)
m.fin('dors2', [(0, 1.05, 1.36), (0, 1.17, 1.46), (0, 1.25, 1.50)], [(0, 1.22, 1.33), (0, 1.24, 1.42), (0, 1.29, 1.49)], .035, finish_fin(tip=DEEP, tip_at=.6))
m.fin('pelv', [(.13, .72, 1.0), (.27, .84, .92), (.33, .94, .88)], [(.10, .98, 1.02), (.23, .96, .94), (.32, 1.0, .88)], .05, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 1.78, 1.24), (0, 2.12, 1.80), m.tail[-1]), m.bone('flukeL', (0, 1.78, 1.16), (0, 2.0, .72), m.tail[-1])]
m.fin('fluke', [(0, 2.12, .55), (0, 1.90, .82), (0, 1.66, 1.12), (0, 1.62, 1.25), (0, 1.84, 1.56), (0, 2.22, 1.98)], [(0, 2.19, .56), (0, 2.02, .90), (0, 1.96, 1.14), (0, 1.97, 1.26), (0, 2.08, 1.58), (0, 2.30, 1.98)],
      .15, finish_fin(both_ends=True, tip=CORAL, tip_at=.86, rays=1), fl, both_ends=True, spread=.5)
m.style['soft'] = [('flukeU', 4.2, 9), ('flukeL', 4.0, 7)]
m.style['hold'] = {'head': (-5, 0, 0), 'neck': (-4, 0, 0)}

pool(m, 1.15)
m.bone('fx_bite', (0, -3.2, 1.2), (0, -3.2, 1.5), 'root')
m.bone('fx_splash', (0, -3.3, 1.1), (0, -3.3, 1.4), 'root')
m.bone('fx_guard', (0, -1.0, 1.1), (0, -1.0, 1.4), 'root')
for q in (1, -1):       # two waves that close like jaws
    m.add(crescent(.72, 1.05, 25, 155, seg=30).scale(1, 1, q).rot(12 * q, 0, 0).move(0, -3.2, 1.2), 'fx_bite')
m.add(drops(14, .8, (.02, .05), 5, shape=lambda r: (lambda a: A(math.cos(a) * r.uniform(.5, .95), r.uniform(-.5, .1), math.sin(a) * r.uniform(.5, .95)))(r.uniform(0, 6.28))).move(0, -3.3, 1.15), 'fx_splash')
m.add(shell(1.35).move(0, -.55, 1.1), 'fx_guard')

m.stance({})
Z = (0, 0, 0)
m.swim('idle', 90, cycles=1, loop=True)
H = 27
m.swim('attack', 66, {
    'body': dict(loc=[(0, Z), (14, (.1, .55, -.35)), (22, (0, -.9, .1)), (H, (0, -1.9, .18)), (35, (0, -2.0, .1)), (50, (0, -.7, .12)), (66, Z)],
                 rot=[(0, Z), (14, (16, 0, -12)), (22, (-26, 0, 6)), (H, (-4, 0, 0)), (31, (8, 0, 0)), (40, (3, 0, 12)), (54, (0, 0, -4)), (66, Z)]),
    'head': dict(rot=[(0, Z), (14, (8, 0, -14)), (23, (-26, 0, 4)), (H, (8, 0, 0)), (31, (6, 0, 16)), (35, (6, 0, -16)), (39, (4, 0, 12)), (46, Z), (66, Z)]),
    'neck': dict(rot=[(0, Z), (14, (4, 0, -8)), (23, (-10, 0, 0)), (H, (4, 0, 0)), (31, (0, 0, 8)), (35, (0, 0, -8)), (44, Z), (66, Z)]),
    'jaw': dict(rot=[(0, Z), (12, (-16, 0, 0)), (22, (26, 0, 0)), (24, (28, 0, 0)), (H, (-15, 0, 0)), (39, (-15, 0, 0)), (48, (4, 0, 0)), (66, Z)], loc=[(0, Z), (15, Z), (23, (0, -.06, 0)), (H, (0, -.07, .01)), (40, Z), (66, Z)]),
    'gum': dict(loc=[(0, Z), (15, Z), (23, (0, -.08, -.05)), (H, (0, -.05, -.03)), (40, Z), (66, Z)]),
    **{b: dict(rot=[(0, Z), (14, (0, 0, 9 * (1 if i < 3 else -.4))), (22, (4, 0, -7)), (H, (-5, 0, 3)), (36, (2, 0, -2)), (66, Z)]) for i, b in enumerate(m.tail)},
    'pec1.L': dict(rot=[(0, Z), (14, (0, -16, 0)), (23, (0, 20, 14)), (36, (0, -12, 0)), (66, Z)]), 'pec1.R': dict(rot=[(0, Z), (14, (0, 16, 0)), (23, (0, -20, -14)), (36, (0, 12, 0)), (66, Z)]),
    'fx_bite': dict(scale=[(0, 0), (H - 4, 0), (H, 1), (H + 6, 1.12), (H + 10, 0), (66, 0)]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 4, 1), (H + 11, 1.5), (H + 15, 0), (66, 0)], loc=[(0, Z), (H, Z), (H + 15, (0, 0, -.35)), (66, (0, 0, -.35))]),
}, cycles=2, gain=[(0, 1), (14, .5), (H, .35), (40, 1), (66, 1)], extra=(H,), hit=H)
m.swim('defend', 60, {
    'body': dict(loc=[(0, Z), (12, (.1, .35, .05)), (24, (.1, .45, .05)), (28, (.1, .75, .08)), (36, (.1, .4, .05)), (46, (.1, .3, .05)), (60, Z)], rot=[(0, Z), (12, (-8, 14, 34)), (44, (-8, 14, 34)), (60, Z)]),
    'head': dict(rot=[(0, Z), (12, (2, 0, -18)), (44, (2, 0, -18)), (60, Z)]), 'neck': dict(rot=[(0, Z), (12, (0, 0, -10)), (44, (0, 0, -10)), (60, Z)]),
    'jaw': dict(rot=[(0, Z), (12, (-9, 0, 0)), (44, (-9, 0, 0)), (60, Z)]),
    **{b: dict(rot=[(0, Z), (12, (0, 0, 9)), (44, (0, 0, 9)), (60, Z)]) for b in m.tail[:4]},
    'pec1.L': dict(rot=[(0, Z), (12, (0, 26, -26)), (44, (0, 26, -26)), (60, Z)]),
    'fx_guard': dict(scale=[(0, 0), (6, 0), (13, 1), (26, 1), (29, 1.10), (34, 1), (44, 1), (50, 0), (60, 0)]),
}, cycles=1, gain=[(0, 1), (12, .4), (44, .4), (60, 1)], guard=(12, 45))
rise(m)

if __name__ == '__main__':
    m.done(clip='attack', frame=20, yaw=50, pitch=30)

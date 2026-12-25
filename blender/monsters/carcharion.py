"""Carcharion, White Verdict: the great white in the moment of the breach. It stands out of a wave that curls round it like a torn cape; slim and hard, the skull a helm of ship's armour
grown into the skin, burning slits under the brow, fins like blades, jaws that slide forward when they close."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1d56ac', '#0d2452', '#6fb0ee')

hull = Hull([(-1.84, 1.22, .15, .12, .09, 2), (-1.48, 1.18, .27, .22, .18, 2.1), (-1.1, 1.15, .365, .32, .29, 2.1), (-.6, 1.14, .42, .39, .38, 2.1), (-.1, 1.14, .41, .41, .37, 2.05),
             (.5, 1.15, .32, .33, .28, 2), (1.0, 1.17, .19, .21, .17, 2), (1.45, 1.19, .11, .11, .09, 2), (1.9, 1.2, .08, .05, .05, 2)], nose=.26)
m = Shark('carcharion', 'Carcharion, White Verdict', hull, [-.72, -.35, .05, .48, .9, 1.35, 1.88], jaw=dict(y0=-1.46, y1=-.95, w=.315),
          type='Great White', level=6, atk=2400, defense=1800, accent='#ff6a3a', range='melee', reach=3.6,
          lore='It circles a ship three times before it judges. No crew has ever asked what the fourth circle is for.')
m.style = dict(yaw=5, tail=11, curve=24, droop=-1.5, lag=.6, gape=30, rear=44, lift=.42, level=1.25, fins=dict(pec1=1, pec2=1.4))
S = -.62


LINE = lambda y: .10 + .10 * np.sin(y * 5.2 + 1) - .55 * smoothstep(-y, .95, 1.35) - .45 * smoothstep(-y, 1.4, 1.6) - .15 * smoothstep(y, .7, 1.6)


def surf(t, back):
    """The white of the flank breaks over the back in long torn strokes, like spray that runs off."""
    d = t.x - LINE(t.y) + t.noise(.26, 11, 2, on='w') * .14
    on = back * smoothstep(t.y, -.85, -.55) * smoothstep(-t.y, -1.7, -1.3)
    for k, (h, w) in enumerate(((.16, .050), (.34, .034))):
        a = t.soft(w * (.55 + .9 * t.noise(.22, 5 + k, 1, on='w')) - np.abs(d - h - .07 * np.sin(t.y * 8 + 2 * k)), .008)
        t.paint('#dff0fc', a * on * (.9 - .35 * k)).raise_(.005, a * on)
    rings(t, .15, -.36, -.6, 1.6)


skin = coat(line=LINE, wobble=.14, every=.26, pattern=surf, water=0, belly='#e2ecf3', gill=dict(y=-.74, step=.070, low=-.50, high=.30, width=.028), nose=(-1.66, -.35, .06), eyes=(*hull.at(-1.34, .33)[0], .092))
m.body(skin, fine=.032, coarse=.07, cols=64, up=.13, down=.09, chin=.13, guard_=.64)
m.rails((.040, .030), out=.008)
m.teeth((15, 14), (.185, .15), wide=.60, thick=.36, hook=.42, lean=.32, sink=.01)
m.armour(-1.82, -.66, [(0, 66), (.20, 72), (.36, 64), (.48, 54), (.62, 62), (.80, 80), (1, 86)], H=.045, crest=.085, horn=.34, sweep=.06, flare=.07, brow=(-1.33, .065, .20), at=.74, rows=34, cols=49, ends=(.6, 1), paint=plating(line=.022, at=.046))
m.armour(-.76, -.16, [(0, 54), (.5, 62), (1, 54)], H=.04, crest=.05, horn=.24, flare=.09, at=.62, sweep=.10, paint=plating(line=.020, at=.044, keel=False, mark=dict(at=(0, -.40), size=.27)))
m.slit(-1.34, .36, long=.19, high=.40, tilt=24, sink=.05)
m.gem(-1.56, .075, out=.105)

pec = m.finbones('pec', [(.36, -.30, 1.0), (.75, -.02, .86), (1.12, .30, .74)], 'chest')
m.fin('pec', [(.27, -.42, 1.02), (.64, -.26, .92), (1.02, .06, .80), (1.32, .52, .71), (1.44, .88, .68)], [(.27, .06, 1.0), (.55, .10, .92), (.90, .32, .81), (1.24, .70, .72), (1.42, .93, .68)], .085,
      finish_fin(under=MILK, rays=1, pattern=edge), pec, mirror=True)
d = m.finbones('dors', [(0, .06, 1.5), (0, .34, 1.98), (0, .62, 2.36)], 'chest', '')
m.fin('dors', [(0, -.10, 1.47), (0, .16, 1.80), (0, .42, 2.12), (0, .78, 2.42)], [(0, .50, 1.44), (0, .40, 1.62), (0, .50, 1.98), (0, .81, 2.40)], .10, finish_fin(rays=1, pattern=edge), d)
m.fin('dors2', [(0, 1.08, 1.33), (0, 1.22, 1.45), (0, 1.36, 1.52)], [(0, 1.27, 1.30), (0, 1.29, 1.41), (0, 1.38, 1.51)], .03, finish_fin())
m.fin('pelv', [(.13, .72, 1.0), (.27, .84, .92), (.33, .94, .88)], [(.10, .98, 1.02), (.23, .96, .94), (.32, 1.0, .88)], .05, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 1.78, 1.24), (0, 2.12, 1.80), m.tail[-1]), m.bone('flukeL', (0, 1.78, 1.16), (0, 2.0, .72), m.tail[-1])]
m.fin('fluke', [(0, 2.18, .46), (0, 1.92, .80), (0, 1.66, 1.12), (0, 1.62, 1.25), (0, 1.86, 1.60), (0, 2.34, 2.10)], [(0, 2.24, .47), (0, 2.03, .90), (0, 1.96, 1.14), (0, 1.97, 1.26), (0, 2.10, 1.60), (0, 2.40, 2.09)],
      .15, finish_fin(both_ends=True, rays=1, pattern=edge), fl, both_ends=True, spread=.5)
m.style['soft'] = [('flukeU', 4.2, 9), ('flukeL', 4.0, 7)]
m.style['hold'] = {'head': (-5, 0, 0), 'neck': (-4, 0, 0)}

m.bone('wave', (0, .15, .02), (0, .15, .5), 'root')
m.add(surge((1.30, 1.02), (78, 335), top=1.55, wide=1.05).move(0, .22, 0), 'wave')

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
    'wave': dict(scale=[(0, 1), (14, (1.08, .72, 1.08)), (22, (1.04, 1.10, 1.04)), (32, (1.10, .55, 1.10)), (50, (1.02, .85, 1.02)), (66, 1)]),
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
rise(m, extra_={'wave': dict(scale=[(0, .001), (16, (.5, .2, .5)), (30, (1.1, .9, 1.1)), (42, (1.05, 1.08, 1.05)), (54, 1), (66, 1)])})

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=62, pitch=14, fill=1.0)

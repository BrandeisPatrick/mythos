"""Finnarel, the Fin: a smooth drop of a shark, and on it the great fin of the ace, almost as long as the body is. All one ever sees of it is the fin: it sinks into the table until nothing else stands out,
and cuts its circles there."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1d4f9e', '#0f2f6a', '#5da2ea')

hull = Hull([(-.86, .82, .085, .07, .06, 2), (-.70, .82, .19, .15, .13, 2), (-.40, .82, .295, .235, .21, 2), (-.02, .82, .325, .26, .24, 2), (.34, .83, .235, .20, .17, 2), (.66, .85, .12, .115, .10, 2), (.92, .86, .06, .055, .05, 2)], nose=.16)
m = Shark('finnarel', 'Finnarel, the Fin', hull, [-.46, -.20, .04, .32, .60, .90], type='Shark', level=4, atk=1200, defense=1500, accent='#ff6a3a', range='melee', reach=2.9,
          lore='Everybody has seen the fin. Nobody has stayed to see the rest, and it would be a disappointment.')
m.style = dict(sweep=.115, waves=.80, nose=.12, gape=0, rear=3, lift=.05, fins=dict(pec1=1))

skin = coat(belly='#8fbdea', line=lambda y: -.52 + .04 * np.sin(y * 5), wobble=.05, every=.3, water=.18, gill=dict(y=-.40, step=.050, n=3, low=-.40, high=.20, width=.016))
m.body(skin, fine=.026, coarse=.06, cols=56)
m.eye(-.60, .18, .046, sink=.62, lid=66, brow=16)
d = m.finbones('dors', [(0, .02, 1.06), (0, .14, 1.50), (0, .34, 1.95), (0, .58, 2.38)], 'chest', '')
m.fin('dors', [(0, -.44, 1.00), (0, -.24, 1.42), (0, .06, 1.92), (0, .54, 2.42)], [(0, .46, 1.00), (0, .36, 1.36), (0, .42, 1.84), (0, .66, 2.38)], .17, finish_fin(tip=CORAL, tip_at=.80, rays=1), d)
pec = m.finbones('pec', [(.24, -.14, .76), (.50, .04, .66)], 'chest')
m.fin('pec', [(.18, -.24, .78), (.36, -.14, .70), (.56, .08, .62)], [(.18, .06, .77), (.36, .10, .70), (.53, .18, .62)], .06, finish_fin(under=MILK, tip=DEEP, tip_at=.86), pec, mirror=True)
fl = [m.bone('flukeU', (0, .88, .89), (0, 1.12, 1.24), m.tail[-1]), m.bone('flukeL', (0, .88, .84), (0, 1.0, .62), m.tail[-1])]
m.fin('fluke', [(0, 1.06, .56), (0, .94, .68), (0, .80, .82), (0, .79, .90), (0, .92, 1.08), (0, 1.16, 1.34)], [(0, 1.12, .56), (0, 1.04, .72), (0, 1.00, .84), (0, 1.01, .92), (0, 1.09, 1.10), (0, 1.22, 1.33)],
      .09, finish_fin(both_ends=True, tip=CORAL, tip_at=.84), fl, both_ends=True, spread=.5)
m.style['soft'] = [('flukeU', 4.2, 9), ('flukeL', 4.0, 7)]

pool(m, .80)
m.bone('fx_wake', (0, 0, .03), (0, 0, .33), 'root')
for q in (1, -1):         # the water it cuts open: two strokes that run back from the fin
    g = tube([(.03 * q, -.52, .03), (.16 * q, -.10, .03), (.34 * q, .45, .03), (.52 * q, 1.05, .03)], [.020, .050, .040, .006], 8, 4)
    g.v[:, 2] = .03 + (g.v[:, 2] - .03) * .5; m.add(g.paint('#9fdcff', alpha=.9).use('fx'), 'fx_wake', fx=True)
m.bone('fx_hit', (0, -2.75, 1.05), (0, -2.75, 1.35), 'root')
m.add(drops(14, .8, (.03, .065), 5, shape=lambda r: (lambda a: A(math.cos(a) * r.uniform(.4, .9), r.uniform(-.3, .2), math.sin(a) * r.uniform(.4, .9)))(r.uniform(0, 6.28))).move(0, -2.75, 1.05), 'fx_hit')

m.stance({})
Z = (0, 0, 0)
DOWN, DIP = -1.19, -7                                                          # so deep, and the nose so much higher than the tail, that only the great fin looks out and never the point of the tail
# rest: mostly the fin alone. It holds its place against the water: two strokes push it forward, then it drifts back, slowly, and the fin always shows its side; at last it comes up, looks to one side and to the other, and sinks again
CUT = [(32, 0, .10, 0), (44, .05, -.12, 8), (54, .07, -.36, 4), (74, .02, -.12, -8), (92, -.04, .16, -5), (104, -.06, -.10, -10), (114, -.05, -.32, -3), (130, -.01, -.16, 4), (144, 0, 0, 0)]          # frame, aside, forward, turn
m.cruise(None, 28)
m.swim('walk', 28, {'body': dict(loc=[(0, (0, 0, DOWN)), (28, (0, 0, DOWN))], rot=[(0, (DIP, 0, 0)), (28, (DIP, 0, 0))]), 'fx_wake': dict(scale=[(0, 1.05), (28, 1.05)])},
       cycles=2, amp=1.25, step=1, bob=0, scull=0, rear=[(0, 0), (28, 0)], loop=True, stride=round(2 * .85 * 2.08 * 30, 1))          # it goes home as one knows it: the fin alone, cutting the water
m.swim('idle', 196, {'body': dict(loc=[(0, (0, .04, .10)), (12, (0, .06, .06)), (22, (0, .05, -.55)), *[(f, (x, y, DOWN)) for f, x, y, _ in CUT], (154, (0, .06, -.62)), (163, (0, .03, .16)), (180, (0, 0, .08)), (196, (0, .04, .10))],
                                  rot=[(0, (-6, 0, -16)), (12, (4, 0, -8)), (22, (12, 0, 0)), *[(f, (DIP, 0, w)) for f, _, _, w in CUT], (154, (-24, 0, 0)), (163, (-13, 0, 6)), (172, (-7, 6, 22)), (180, (-7, 4, 20)), (190, (-7, -6, -16)), (196, (-6, 0, -16))]),
                     'fx_wake': dict(scale=[(0, 0), (30, 0), (36, .55), (48, 1.0), (56, .8), (74, .42), (92, .42), (104, .95), (114, .8), (130, .45), (146, .35), (151, 0), (196, 0)], loc=[(0, Z), *[(f, (x, y, 0)) for f, x, y, _ in CUT], (196, Z)], rot=[(0, Z), *[(f, (0, 0, w)) for f, _, _, w in CUT], (196, Z)]),
                     'fx_pool': dict(scale=[(0, 0), (12, 0), (22, .70), (34, .5), (42, 0), (142, 0), (152, .72), (162, .60), (168, 0), (196, 0)]), 'fx_pool2': dict(scale=[(0, 0), (196, 0)]), 'fx_spray': dict(scale=[(0, 0), (196, 0)])},
       strokes=[(0, 0), (12, .3), (32, 1), (38, 1.1), (54, 2.6), (92, 3.0), (98, 3.1), (114, 4.6), (144, 5), (163, 6.2), (196, 7)], gain=[(0, .6), (20, 1), (60, .8), (90, .4), (110, 1), (140, .5), (156, 1.3), (170, .7), (196, .6)], loop=True, rear=[(0, 0), (196, 0)], bob=0)
H = 36          # it dives, only the fin comes on, in two long bends; then it is out of the water and the fin comes down on him like an axe. It slips into the floor until only the fin is left, and that is how it swims home (clip walk)
m.swim('attack', 84, {
    'body': dict(loc=[(0, Z), (5, (0, .06, .26)), (10, (0, .02, -.45)), (15, (0, .20, DOWN)), (20, (.26, .10, DOWN)), (25, (-.20, -.42, DOWN)), (29, (0, -.85, DOWN)), (32, (0, -1.08, .10)), (34, (0, -1.24, .52)), (H, (0, -1.48, .22)), (H + 3, (0, -1.58, .10)), (H + 9, (0, -1.56, .02)),
                      (H + 13, (0, -1.50, -.35)), (H + 18, (0, -1.42, DOWN)), (H + 24, (0, -1.20, DOWN)), (H + 38, (0, -.70, DOWN)), (H + 44, (0, -.12, -.35)), (84, Z)],
                 rot=[(0, Z), (5, (-20, 0, 0)), (10, (46, 0, 0)), (15, (DIP, 0, -20)), (20, (DIP, 0, 24)), (25, (DIP, 0, -20)), (29, (-12, 0, 0)), (32, (-52, 0, 0)), (34, (-30, 0, 0)), (H, (72, 0, 0)), (H + 3, (80, 0, 0)), (H + 9, (78, 0, 0)), (H + 13, (40, 0, 0)), (H + 18, (DIP, 0, 6)), (H + 22, (DIP, 0, 0)),
                      (H + 38, (DIP, 0, 0)), (H + 44, (-22, 0, 0)), (84, Z)]),
    'dors1': dict(rot=[(0, Z), (32, (-10, 0, 0)), (34, (-14, 0, 0)), (H, (4, 0, 0)), (H + 4, (-6, 0, 0)), (H + 12, Z), (84, Z)]),
    'fx_wake': dict(scale=[(0, 0), (13, 0), (17, 1), (29, 1.1), (33, 0), (H + 17, 0), (H + 20, .8), (H + 38, .8), (H + 42, 0), (84, 0)], loc=[(0, (0, .20, 0)), (15, (0, .20, 0)), (20, (.26, .10, 0)), (25, (-.20, -.42, 0)), (29, (0, -.85, 0)), (H + 18, (0, -1.42, 0)), (H + 24, (0, -1.20, 0)), (H + 38, (0, -.70, 0)), (84, (0, -.70, 0))], rot=[(0, Z), (15, (0, 0, -20)), (20, (0, 0, 24)), (25, (0, 0, -20)), (29, Z), (84, Z)]),
    'fx_pool': dict(scale=[(0, 0), (7, 0), (12, .9), (18, 0), (84, 0)]), 'fx_pool2': dict(scale=[(0, 0), (28, 0), (32, .9), (37, 1.1), (40, 0), (84, 0)], loc=[(0, (0, -1.05, 0)), (84, (0, -1.05, 0))]),
    'fx_spray': dict(scale=[(0, 0), (29, 0), (33, .8), (H + 1, 1), (H + 5, 0), (84, 0)], loc=[(0, (0, -1.05, 0)), (84, (0, -1.05, 0))]),
    'fx_hit': dict(scale=[(0, 0), (H - 1, 0), (H + 3, 1), (H + 9, 1.35), (H + 13, 0), (84, 0)], loc=[(0, Z), (H, Z), (H + 13, (0, 0, -.35)), (84, (0, 0, -.35))]),
}, strokes=[(0, 0), (6, .6), (14, 1.6), (22, 3.0), (29, 4.4), (33, 5.3), (H + 8, 5.6), (H + 24, 6.4), (84, 8)], gain=[(0, 1), (15, 1.2), (30, 1.4), (H, .5), (H + 8, .25), (H + 24, .9), (84, 1)], extra=range(85), step=1, hit=H, rear=[(0, 0), (84, 0)])
guard(m, 58, turn=66, roll=0, curl=5, rot=(-4, 0), lift=.0, back=.25, at=(0, -.70, 1.10), R=1.15)      # it stands across: the fin is the wall
# on its guard it stays up; a clip of its own, for the circle in the table has no place there
_Q = {k: dict(scale=[(0, 0), (96, 0)]) for k in ('fx_wake', 'fx_pool', 'fx_pool2', 'fx_spray', 'fx_hit', 'fx_guard')}
m.swim('stance', 96, {'body': dict(rot=[(0, (-3, 0, 4)), (48, (-3, 0, -3)), (96, (-3, 0, 4))], loc=[(0, (.07, .18, 0)), (48, (.07, .18, .05)), (96, (.07, .18, 0))]), **_Q}, cycles=2, amp=.8, loop=True, rear=[(0, 0), (96, 0)])
# it comes as one knows it: the great fin alone cuts straight across the card, tips over, and the body follows it out of the table
m.swim('summon', 66, {
    'body': dict(loc=[(0, (-1.25, .10, DOWN - .55)), (7, (-.95, .10, DOWN)), (22, (.75, .06, DOWN)), (26, (.85, .02, DOWN)), (33, (.45, 0, -.35)), (40, (.08, 0, .42)), (49, (0, 0, .02)), (57, (0, 0, .06)), (66, Z)],
                 rot=[(0, (DIP, 0, 90)), (18, (DIP, 0, 90)), (22, (DIP, 6, 86)), (26, (-14, 18, 72)), (33, (-30, 18, 40)), (40, (-16, -8, 8)), (49, (9, 0, -5)), (57, (-3, 0, 0)), (66, Z)]),
    'dors1': dict(rot=[(0, Z), (20, Z), (26, (0, 12, 0)), (34, (0, -10, 0)), (44, Z), (66, Z)]),
    'fx_wake': dict(scale=[(0, 0), (5, 0), (8, 1), (21, 1.1), (25, 0), (66, 0)], loc=[(0, (-1.25, .10, 0)), (7, (-.95, .10, 0)), (22, (.75, .06, 0)), (66, (.75, .06, 0))], rot=[(0, (0, 0, 90)), (66, (0, 0, 90))]),
    'fx_pool': dict(scale=[(0, 0), (24, 0), (31, .9), (40, 1.1), (46, 0), (66, 0)], loc=[(0, (.75, 0, 0)), (66, (.45, 0, 0))]), 'fx_pool2': dict(scale=[(0, 0), (28, 0), (35, .9), (42, 1.2), (47, 0), (66, 0)], loc=[(0, (.75, 0, 0)), (66, (.45, 0, 0))]),
    'fx_spray': dict(scale=[(0, 0), (27, 0), (33, .8), (39, 1), (44, 0), (66, 0)], loc=[(0, (.7, 0, 0)), (33, (.7, 0, .2)), (44, (.5, 0, -.1)), (66, (.5, 0, 0))]),
}, strokes=[(0, 0), (12, 1.2), (24, 2.2), (36, 3.8), (46, 4.4), (66, 5)], gain=[(0, 1.2), (24, 1), (36, 1.4), (50, .8), (66, .7)], rear=[(0, 0), (66, 0)], extra=range(67), step=1)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=52, pitch=12)

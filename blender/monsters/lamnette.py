"""Lamnette, the Pup: the young of the great one, round as a ball, with far too large eyes and its first few teeth. In its throat there is already a little of the blue light. It snaps at everything
that moves, and what it has bitten it will not let go."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1f5cb4', '#12356f', '#68aeee')

hull = Hull([(-.80, .99, .20, .14, .12, 2.2), (-.60, .97, .385, .29, .27, 2.2), (-.20, .96, .51, .42, .42, 2.1), (.18, .98, .455, .39, .37, 2), (.50, 1.03, .25, .24, .20, 2), (.80, 1.08, .11, .12, .10, 2), (1.0, 1.10, .06, .055, .05, 2)], nose=.30)
m = Shark('lamnette', 'Lamnette, the Pup', hull, [-.30, -.06, .16, .42, .68, .98], jaw=dict(y0=-.70, y1=-.28, w=.37, fade=.7), type='Shark', level=4, atk=1400, defense=1300, accent='#5cc8ff', range='melee', reach=2.4,
          lore='It has bitten an anchor, two oars and its own tail. The great one lets it practise.')
m.style = dict(sweep=.15, waves=.62, nose=.22, gape=20, rear=5, lift=.06, fins=dict(pec1=1.6))


def throat(t):
    t.paint(t.ramp(t.z, [(0, '#c8708a'), (.12, '#5a4a86'), (.30, '#1d5f96'), (.60, '#59bdf0'), (1, '#bff0ff')]))


skin = coat(belly='#ffffff', line=lambda y: .20 + .06 * np.sin(y * 5 + 1) - .16 * smoothstep(y, .35, .9), wobble=.05, every=.3, water=.12, gill=dict(y=-.16, step=.055, n=4, low=-.40, high=.30, width=.026), nose=(-.72, -.10, .035))
m.body(skin, fine=.030, coarse=.06, cols=60, up=.15, down=.09, chin=.07, throat=.5, inset=.03, mouth=throat)
m.gums(.018)
m.teeth((6, 5), (.095, .080), wide=.95, span=.72)
m.eye(-.50, .30, .125, iris='#ffa733', sink=.58, lid=38, brow=6, slit=False, pupil=.40, look=(0, -.60, .10))
pec = m.finbones('pec', [(.42, -.10, .86), (.76, .10, .72)], 'chest')
m.fin('pec', [(.36, -.24, .90), (.60, -.14, .80), (.84, .10, .68)], [(.36, .10, .88), (.58, .14, .80), (.80, .24, .69)], .10, finish_fin(under=MILK, tip=CORAL, tip_at=.62), pec, mirror=True)
d = m.finbones('dors', [(0, .02, 1.34), (0, .28, 1.92)], 'chest', '')
m.fin('dors', [(0, -.24, 1.30), (0, -.04, 1.62), (0, .30, 2.00)], [(0, .32, 1.27), (0, .25, 1.54), (0, .40, 1.97)], .12, finish_fin(tip=CORAL, tip_at=.58), d)
fl = [m.bone('flukeU', (0, .96, 1.13), (0, 1.22, 1.46), m.tail[-1]), m.bone('flukeL', (0, .96, 1.07), (0, 1.10, .82), m.tail[-1])]
m.fin('fluke', [(0, 1.14, .74), (0, 1.02, .88), (0, .86, 1.05), (0, .85, 1.14), (0, 1.00, 1.32), (0, 1.26, 1.56)], [(0, 1.21, .75), (0, 1.13, .93), (0, 1.09, 1.07), (0, 1.10, 1.16), (0, 1.18, 1.34), (0, 1.33, 1.55)],
      .11, finish_fin(both_ends=True, tip=CORAL, tip_at=.60), fl, both_ends=True, spread=.5)
m.style['soft'] = [('flukeU', 4.2, 10), ('flukeL', 4.0, 8)]

pool(m, .85)
m.bone('fx_hit', (0, -2.35, 1.0), (0, -2.35, 1.3), 'root')
m.add(drops(12, .8, (.03, .065), 7, shape=lambda r: (lambda a: A(math.cos(a) * r.uniform(.45, .9), r.uniform(-.3, .2), math.sin(a) * r.uniform(.45, .9)))(r.uniform(0, 6.28))).move(0, -2.35, 1.0), 'fx_hit')

m.bone('fx_bite', (0, -1.95, .98), (0, -1.95, 1.28), 'root')
m.bone('fx_biteL', (0, -1.95, .98), (0, -1.95, .68), 'root')
for q, b in ((1, 'fx_bite'), (-1, 'fx_biteL')):       # the bite as light, warm and wide enough to look out round him, for the enemy may be as blue as itself: two rows of teeth that shut
    m.add(crescent(1.02, 1.36, 18, 162, '#ff7a2c', '#fff0d2', 1., seg=30).scale(1, 1, q).move(0, -1.95, .98), b)
    for i in range(5):
        a = math.radians(38 + i * 26); d_ = A(math.cos(a), 0, math.sin(a) * q); e_ = A(-math.sin(a), 0, math.cos(a) * q)
        g = tube([d_ * 1.10, d_ * .84, d_ * .58], [.14, .085, .006], 6, 2).paint('#fff0d2').use('fx'); g.v = g.v + A(0, -1.97, .98); m.add(g, b, fx=True)

m.stance({})
Z = (0, 0, 0)
OFF = {k: dict(scale=[(0, 0), (120, 0)]) for k in ('fx_pool', 'fx_pool2', 'fx_spray', 'fx_bite', 'fx_biteL')}
m.cruise(None, 26, stroke=.8, amp=1.2, jaw=-12, back=22)
# rest: a pup that cannot keep still. A short stroke and a snap to one side, another to the other; then it has beaten so hard with its little tail that it rolls over, catches itself with its fins, and waits a moment
m.rest(122, [(0, 0), (12, .2), (24, 1.6), (34, 1.9), (46, 3.3), (58, 3.6), (76, 5.6), (96, 6.6), (122, 7)], [(0, .5), (12, .6), (20, 1.15), (32, .6), (42, 1.15), (56, .7), (72, 1.1), (96, .7), (122, .5)],
       layers=[m.bend((0, 0), (12, -34), (24, 40), (36, 30), (47, -40), (60, 0), (122, 0), front=1.1, tail=.6), OFF],
       body=[(0, 0, 0, 0, 0, 0, 0), (12, -.02, .14, -.05, 6, 0, -4), (24, .05, -.22, .06, -9, 5, 12), (35, 0, .10, -.02, 6, 0, 8), (47, -.05, -.24, .10, -11, -6, -14), (60, 0, .04, .02, 0, 4, -2), (74, .05, 0, .14, -5, 27, 4), (86, -.04, .02, .06, 2, -17, -3), (98, .01, .02, .0, 1, 7, 0), (122, 0, 0, 0, 0, 0, 0)],
       fins=[(0, 0, 0), (24, -10, 16), (36, 4, 0), (47, -10, 16), (62, 6, 0), (74, -24, -8), (84, 16, -8), (94, -14, 0), (104, 6, 0), (122, 0, 0)],
       jaw=[(0, (-8, 0, 0)), (13, (-6, 0, 0)), (21, (18, 0, 0)), (25, (-20, 0, 0)), (32, (-14, 0, 0)), (44, (20, 0, 0)), (48, (-20, 0, 0)), (58, (-8, 0, 0)), (74, (8, 0, 0)), (90, (-10, 0, 0)), (122, (-8, 0, 0))])
H = 34          # it presses itself down and wriggles like a cat, jumps with its mouth wide open, bites, and shakes: more it than him. Then it lets go and hops home backwards
hang = lambda a: [(H, 0), (H + 8, 0), (H + 12, a), (H + 16, -a), (H + 20, a * .8), (H + 23, -a * .5), (H + 26, 0)]
m.swim('attack', 86, [m.bend(*((f, a * 2.2) for f, a in [(0, 0), *hang(27), (86, 0)]), lag=.8, front=.5), {
    'body': dict(loc=[(0, Z), (12, (0, .10, .05)), (18, (0, .62, -.20)), (25, (0, .72, -.24)), (29, (0, -.10, .02)), (31, (0, -.75, .06)), (H, (0, -1.50, .04)), (H + 5, (0, -1.26, .12)), (H + 8, (0, -1.68, .02)), (H + 18, (0, -1.56, .14)), (H + 25, (0, -1.44, .06)), (H + 32, (0, -.80, .46)), (H + 39, (0, -.10, .06)), (H + 43, (0, 0, -.08)), (86, Z)],
                 scale=[(0, 1), (14, 1), (24, 1.16), (30, .97), (H, 1), (86, 1)],
                 rot=[(0, Z), (12, Z), (16, (8, 5, 14)), (19, (10, -5, -14)), (22, (10, 5, 14)), (25, (12, 0, 0)), (29, (-8, 0, 0)), (31, (-8, 0, 0))] + [(f, (4, a * .7, a)) for f, a in hang(27)] + [(H + 32, (-16, 0, 0)), (H + 40, (8, 0, 0)), (86, Z)]),
    'jaw': dict(rot=[(0, Z), (8, (-14, 0, 0)), (22, (-16, 0, 0)), (27, (26, 0, 0)), (H - 2, (36, 0, 0)), (H, (-20, 0, 0)), (H + 2, (-20, 0, 0)), (H + 6, (36, 0, 0)), (H + 8, (-20, 0, 0)), (H + 25, (-20, 0, 0)), (H + 29, (10, 0, 0)), (86, Z)]),      # wide open, shut, open once more, shut; then it hangs on
    'head': dict(rot=[(0, Z), (24, (-6, 0, 0)), (H - 2, (-24, 0, 0)), (H, (8, 0, 0)), (H + 6, (-22, 0, 0)), (H + 8, (8, 0, 0)), (H + 25, Z), (86, Z)]),
    'pec1.L': dict(rot=[(0, Z), (24, (0, 20, 0)), (30, (0, -34, 0)), (H, (0, 10, 0)), (86, Z)]), 'pec1.R': dict(rot=[(0, Z), (24, (0, -20, 0)), (30, (0, 34, 0)), (H, (0, -10, 0)), (86, Z)]),
    'fx_bite': dict(scale=[(0, 0), (H - 3, 0), (H - 1, .5), (H + 2, .55), (H + 5, 0), (H + 6, 0), (H + 8, .5), (H + 11, .55), (H + 14, 0), (86, 0)], loc=[(0, (0, 0, .30)), (H - 1, (0, 0, .28)), (H + 1, Z), (H + 6, (0, 0, .28)), (H + 9, Z), (86, Z)]),
    'fx_biteL': dict(scale=[(0, 0), (H - 3, 0), (H - 1, .5), (H + 2, .55), (H + 5, 0), (H + 6, 0), (H + 8, .5), (H + 11, .55), (H + 14, 0), (86, 0)], loc=[(0, (0, 0, -.26)), (H - 1, (0, 0, -.24)), (H + 1, Z), (H + 6, (0, 0, -.24)), (H + 9, Z), (86, Z)]),
    'fx_hit': dict(scale=[(0, 0), (H - 1, 0), (H + 4, 1), (H + 10, 1.3), (H + 14, 0), (86, 0)], loc=[(0, Z), (H, Z), (H + 14, (0, 0, -.35)), (86, (0, 0, -.35))]), **{k: v for k, v in OFF.items() if 'bite' not in k},
}], strokes=[(0, 0), (12, 1), (18, 2), (25, 3.2), (31, 4.6), (H + 2, 5.2), (H + 26, 6.0), (H + 40, 7.4), (86, 8)], gain=[(0, .5), (14, .9), (24, .7), (30, 1.4), (H + 2, .3), (H + 24, .2), (H + 32, 1), (86, .5)], extra=range(87), step=1, hit=H, rear=[(0, 0), (86, 0)])
guard(m, 58, turn=22, roll=0, curl=16, rot=(16, 0), lift=-.05, back=.35, at=(0, -.55, 1.0), R=1.15, jaw=-18)      # it makes itself round
# it bites its way in: the open mouth comes up through the card, shuts on the rim, shakes it, and then the whole ball pops out like a cork
m.swim('summon', 64, {
    'body': dict(loc=[(0, (0, .62, -2.5)), (7, (0, .62, -1.55)), (11, (0, .62, -1.18)), (14, (0, .62, -1.24)), (24, (0, .62, -1.20)), (28, (0, .60, -1.5)), (35, (0, .22, .95)), (40, (0, .06, .72)), (47, (0, 0, -.12)), (54, (0, 0, .10)), (64, Z)],
                 rot=[(0, (-84, 0, 0)), (14, (-84, 0, 0)), (17, (-82, 0, 22)), (20, (-82, 0, -22)), (23, (-82, 0, 14)), (28, (-80, 0, 0)), (35, (-52, 0, 0)), (41, (-16, 0, 0)), (47, (12, 0, 0)), (54, (-5, 0, 0)), (64, Z)],
                 scale=[(0, 1), (26, 1), (29, .94), (34, 1.05), (47, 1.04), (52, 1), (64, 1)]),
    'jaw': dict(rot=[(0, (34, 0, 0)), (10, (36, 0, 0)), (12, (-20, 0, 0)), (27, (-20, 0, 0)), (34, (24, 0, 0)), (42, (4, 0, 0)), (49, (14, 0, 0)), (52, (-18, 0, 0)), (64, Z)]),
    'head': dict(rot=[(0, (-20, 0, 0)), (10, (-22, 0, 0)), (12, (6, 0, 0)), (30, Z), (64, Z)]),
    'fx_pool': dict(scale=[(0, 0), (5, 0), (10, .75), (26, .75), (34, 1.2), (41, 0), (64, 0)], loc=[(0, (0, 0, 0)), (64, (0, 0, 0))]), 'fx_pool2': dict(scale=[(0, 0), (27, 0), (33, 1), (41, 1.4), (45, 0), (64, 0)]),
    'fx_spray': dict(scale=[(0, 0), (9, 0), (12, .6), (17, .7), (20, 0), (27, 0), (33, 1.1), (39, 1.2), (43, 0), (64, 0)], loc=[(0, Z), (33, (0, 0, .25)), (43, (0, 0, -.1)), (64, Z)]), **{k: dict(scale=[(0, 0), (64, 0)]) for k in ('fx_bite', 'fx_biteL')},
}, strokes=[(0, 0), (14, 1), (26, 2), (30, 2.6), (40, 4.6), (52, 6), (64, 7)], gain=[(0, .8), (26, .9), (34, 1.5), (48, 1), (64, .5)], rear=[(0, 0), (64, 0)], extra=range(65), step=1)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=30, pitch=10)

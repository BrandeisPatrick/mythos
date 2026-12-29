"""Benbenor, the gold tip of a pyramid that is a beetle with its legs drawn in: four plain golden walls, half a sun on each, a dark foot, six short legs.
It strikes with its tip: it leaps, turns over and bores itself into him like a drill."""
import os
import sys
V = int(os.environ.get("V", "2"))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('benbenor', 'Benbenor, First Stone of the Morning', deck='Egypt', role='small', attribute='LIGHT', type='Insect', level=4, atk=1400, defense=1500, accent='#ffc63a', range='melee', reach=3.0,
           lore='The builders set it last, and it was there first. On clear mornings it is a mile further on, and nobody has ever seen it walk.')
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, 0, .50), (0, 0, .90), 'root')
m.bone('cap', (0, 0, .55), (0, 0, 1.0), 'body')                              # turns about its own axis, whichever way the body lies

W0, Z0, Z1 = .60, .27, 1.30
top = block((W0 * 2, W0 * 2, Z1 - Z0), .015, .035, 3); v = top.v; top.v = np.stack([v[:, 0], v[:, 1], v[:, 2] - v[:, 2].min() + Z0], 1); top.p0 = top.v.copy()


def wall(t):
    side = np.abs(t.n[:, 1]) > np.abs(t.n[:, 0]); u = np.where(side, t.x, t.y); z = t.z
    gold(t, v=np.clip(.22 + .62 * (z - Z0) / (Z1 - Z0) + .10 * t.n[:, 0] + .05 * t.noise(.4, 5, 1), 0, 1))
    out = t.n[:, 2] > -.5
    for q in (.62, .93):                                                    # the joints of the courses
        g = t.soft(.007 - np.abs(z - q)) * out; t.shade(.8, g, '#5a3410'); t.raise_(-.009, g)
    v = z - Z0 - .03                                                        # a false door on every wall, one frame in the other, shut for ever
    for w_, h_, col, dp in ((.150, .27, LAP0, -.006), (.118, .235, None, .004), (.084, .20, LAP0, -.008), (.055, .17, CARN, -.012)):
        k = t.soft(w_ - np.abs(u) - .10 * np.clip(v, 0, 1)) * t.soft(h_ - v) * t.soft(v) * out
        if col is None: gold(t, k, v=.8 + 0 * u)
        else: t.paint(col, k)
        t.raise_(dp, k)
    tip = smoothstep(z, 1.06, 1.12); t.paint(t.ramp(z, [(1.06, '#ffd774'), (1.3, '#fff6d8')]), tip)
    k = t.soft(.012 - np.abs(z - 1.06)) * out; t.paint(LAP0, k)


if V == 1: m.add(top.paint('#ffffff').use('stone').surface('smooth').brush(wall).tile('stone', plain=True), 'cap')
else:                                                                         # its upper stones hang in the air over the lowest course, and light comes out between them
    m.bone('tip', (0, 0, .80), (0, 0, 1.0), 'cap'); F = lambda a, b, za, zb: Geo(np.array([(sx * w, sy * w, z) for w, z in ((a, za), (b, zb)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], sharp=20)
    h_ = lambda z: W0 * (1 - (z - Z0) / (Z1 - Z0)) + .015
    for a_, b_, up_, bone in ((Z0, .60, 0, 'cap'), (.62, 1.29, .10, 'tip')):
        g = F(h_(a_), h_(b_), a_, b_); g.p0 = g.v.copy(); g.v = g.v + A(0, 0, up_); g.dense = 6; m.add(fresh(g).paint('#ffffff').use('stone').surface('smooth').brush(wall).tile('stone', plain=True) if 'fresh' in globals() else g.paint('#ffffff').use('stone').surface('smooth').brush(wall).tile('stone', plain=True), bone)
    m.add(F(.27, .20, .58, .74).paint('#fff0b0').use('glow:#ffd257'), 'cap')
foot = block((1.30, 1.30, .15), 1, .035, 3).move(0, 0, .225)


def plinth(t):
    enamel(t, .45 + t.n[:, 2] * .3)
    low = (t.n[:, 2] < -.7) * 1.; x, y = t.wx, t.wy; r0 = np.hypot(x, y); an = np.arctan2(y, x)      # below: a sun in a square, seen when it flies
    t.paint(LAP0, low); q = t.soft(.020 - np.abs(np.maximum(np.abs(x), np.abs(y)) - .50)) * low; gold(t, q, v=.7 + 0 * x)
    k = t.soft(.17 - r0) * low; t.paint(t.ramp(r0 / .17, [(0, CARN2), (1, CARN)]), k); k = t.soft(.020 - np.abs(r0 - .205)) * low; gold(t, k, v=.8 + 0 * x)
    k = t.soft(.026 - np.abs(((an / (pi / 6) + .5) % 1) - .5) * (pi / 6) * r0) * t.soft(r0 - .26) * t.soft(.40 - r0) * low; gold(t, k, v=.8 + 0 * x)
    r = t.soft(.016 - np.abs(t.wz - .225)) * (np.abs(t.n[:, 2]) < .8); gold(t, r); t.raise_(.007, r)


m.add(foot.paint('#ffffff').use('stone').surface('smooth').brush(plinth).tile('stone', plain=True), 'cap')
LEGS = {'a': (-.40, -.18), 'b': (0, 0), 'c': (.40, .20)}
for k, (y, d) in LEGS.items():
    q = [A(.50, y, .20), A(.80, y + d * .7, .27), A(.90, y + d, .02)]
    m.bone(f'u{k}.L', q[0], q[1], 'cap'); m.bone(f'l{k}.L', q[1], q[2], f'u{k}.L')
    m.add(tube([q[0], q[0] * .4 + q[1] * .6, q[1], q[1] * .4 + q[2] * .6, q[2]], [.050, .066, .054, .046, .018], 16, 5, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(lambda t: (enamel(t, .45 + .35 * t.n[:, 2]), gold(t, t.soft(.05 - t.wz, .01)))), bones=[f'u{k}.L', f'l{k}.L'], power=8, mirror=True)
m.mirror_bones()

for i in range(2):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.75 + .12 * i, .42, .24 + .05 * i, 40, i).move(0, 0, .5), f'fx_wave{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(16, .42, .034, i + 7).move(0, 0, .5), f'fx_grain{i}')
fxbone(m, 'fx_sun'); m.add(sandring(.62, .50, .30, 48, 5).move(0, 0, .5) + sandring(.40, .34, .40, 48, 9).move(0, 0, .5), 'fx_sun')

m.stance({})
legs = lambda a, s=1.: {f'{n}{k}{d}': dict(rot=(0, (a if n == 'u' else -a * .8) * (1 if d == '.L' else -1), 0), **(dict(scale=s) if n == 'u' else {})) for n in 'ul' for k in 'abc' for d in ('.L', '.R')}
P = lambda y=0, z=0, r=0, s=1., yaw=0, roll=0, sp=0, up=0, tw=0: {'body': dict(loc=(0, y, z), rot=(r, roll, yaw), scale=s), 'cap': (0, 0, sp), **({'tip': dict(loc=(0, 0, up), rot=(0, 0, tw))} if V == 2 else {})}
m.clip('idle', 96, dense({24: {**P(0, .035, 1.5, roll=1.5, up=.05), **legs(5)}, 40: {**P(0, .02, up=.06), **legs(2)}, 48: {**P(0, 0, 0, up=.03, tw=45), **legs(0)}, 56: {**P(0, .01, up=0, tw=90), **legs(2)}, 72: {**P(0, .035, 1.5, roll=-1.5, up=.02, tw=90), **legs(5)}, 96: P(tw=90)}, 96), loop=True)

ATT, HIT = 64, 28
IN = legs(-50, .75)                                                         # legs drawn in while it flies
K = {8: {**P(.14, -.11, 4, (1.07, 1.07, .84)), **legs(-14)}, 13: {**P(.20, .05, -12, (.97, .97, 1.06), sp=0), **legs(16)}, 18: {**P(.05, .82, 28, sp=40), **IN}, 23: {**P(-.75, 1.05, 78, sp=230), **IN},
     HIT: {**P(-1.75, .62, 97, (.96, .96, 1.08), sp=480), **IN}, HIT + 3: {**P(-1.98, .56, 99, (1., 1., 1.), sp=630), **IN}, HIT + 7: {**P(-2.08, .56, 97, sp=800), **IN}, HIT + 12: {**P(-1.45, .95, 52, sp=960), **IN}, HIT + 17: {**P(-.80, .48, 6, sp=1050), **legs(12)},
     HIT + 21: {**P(-.50, -.10, 0, (1.07, 1.07, .84), sp=1080), **legs(-14)}, HIT + 26: {**P(-.28, .06, -3, sp=1080), **legs(6)}, 60: {**P(-.02, 0, 0, sp=1080), **legs(0)}, ATT: {**P(sp=1080), **legs(0)}}
fx = {}; HP = A(0, -2.75, 1.05)
for i in range(2):
    q = 1 - 2 * i; f0 = HIT + 4 * i
    show(fx, f'fx_grain{i}', (f0, .3, to(HP)), (f0 + 4, 1.1, to(HP + A(.40 * q, .25, .35)), (0, 60 * q, 0)), (f0 + 9, 1.6, to(HP + A(.7 * q, .5, .2)), (0, 120 * q, 0)), (f0 + 16, .05, to(HP + A(.9 * q, .8, -.8)), (0, 170 * q, 0)))
show(fx, 'fx_wave0', (HIT + 20, .5, to((0, -.5, .02))), (HIT + 24, 1.2, to((0, -.5, .02))), (HIT + 30, (1.7, 1.7, .5), to((0, -.5, .02))), (HIT + 33, (1.8, 1.8, .03), to((0, -.5, .02))))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 60, 11, 45                                                    # it draws its legs in and is gone in the sand up to its golden tip; the blow only pushes it a little deeper
SIT = {**P(.05, -.66, 0, (1., 1., 1.), sp=0), **legs(-55, .55)}
SI2 = {**P(.14, -.78, -9, (1., 1., 1.), sp=0), **legs(-55, .55)}
fx = {}; G0 = (0, .02, .0)                                                   # the sand stands round it like a wall as long as it hides
show(fx, 'fx_sun', (4, .4, to(G0)), (GA, 1.15, to(G0)), (27, 1.15, to(G0)), (30, (1.35, 1.35, 1.35), to(G0)), (36, 1.18, to(G0)), (GB, 1.15, to(G0)), (GB + 6, (1.45, 1.45, .5), to(G0)), (GB + 10, (1.6, 1.6, .03), to(G0)))
show(fx, 'fx_wave1', (6, .5, to((0, 0, .02))), (12, 1.3, to((0, 0, .02))), (20, (1.8, 1.8, .5), to((0, 0, .02))), (24, (2.0, 2.0, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged(dense({4: {**P(0, .08, 0, (.97, .97, 1.05)), **legs(10)}, GA: SIT, 26: SIT, 29: SI2, 36: SIT, GB: SIT, GB + 8: {**P(0, .07, 0, (.98, .98, 1.04)), **legs(12)}}, DEF), fx), guard=(GA, GB))

SUM = 60                                                                    # the tip breaks through the sand first, then the whole stone, and at last it stands up
K = {0: {**P(0, -1.10, 0, sp=-150), **IN}, 5: {**P(0, -.92, 0, sp=-140), **IN}, 20: {**P(0, -.10, 0, sp=-14), **IN}, 25: {**P(0, -.17, 0, (1.03, 1.03, .96), sp=0), **IN}, 33: {**P(0, -.15, 0), **legs(-50, .8)}, 39: {**P(0, .12, -4), **legs(20)}, 46: {**P(0, -.05, 0, (1.03, 1.03, .94)), **legs(-8)}, 53: {**P(), **legs(0)}, SUM: {**P(), **legs(0)}}
fx = {}
for i in range(2): show(fx, f'fx_wave{i}', (1 + 9 * i, .4, to((0, 0, .02))), (8 + 9 * i, 1.0, to((0, 0, .02))), (18 + 9 * i, (1.6, 1.6, .6), to((0, 0, .02))), (24 + 9 * i, (1.9, 1.9, .03), to((0, 0, .02))))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    import battle
    battle.soften = lambda *a, **k: None                                      # four flat walls: rounding them for the card tears the drawn lines
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=20, zoom=1.10), ao=0 if '--draft' in sys.argv else .5)

"""Scorvane, Cliff Drake: a whole dragon that stands up like a cliff. On its hind legs, the neck in an S, both wings straight up; the layers of the rock run
in arcs through the skin of the wings, dark at the arm and pale sand at the rim. Slim where Quarrix is broad. From decks/dragon.py."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

duel()

E = CLIFF
m = Wyrm('scorvane', 'Scorvane, Cliff Drake', deck='Dragon', role='small', attribute='EARTH', type='Dragon', level=3, atk=1200, defense=1900, accent='#ffb02e', range='melee', reach=3.3,
         lore='The masons counted it as part of the cliff and built the gatehouse against its brow. It let them finish the roof before it stood up.')
SP = np.array([(0, 2.90, .50), (0, 2.32, .20), (0, 1.72, .24), (0, 1.20, .62), (0, .80, 1.08), (0, .46, 1.50), (0, .14, 1.98), (0, .06, 2.42), (0, .20, 2.82), (0, .06, 3.22), (0, -.26, 3.42)])
SR = np.array([(.03, .03), (.075, .07), (.13, .125), (.21, .21), (.30, .30), (.27, .28), (.37, .36), (.25, .26), (.175, .185), (.145, .15), (.135, .14)])
fr = Frame(A(0, -.34, 3.47), .84, -12)
HL = (A(.24, .70, 1.06), A(.56, .24, .80), A(.52, .86, .40), A(.56, .60, .09))
FL_ = (A(.30, .02, 1.88), A(.60, .20, 1.54), A(.62, -.34, 1.44), A(.58, -.56, 1.50))
W = dict(shoulder=A(.24, .30, 2.06), elbow=A(.96, .78, 2.66), wrist=A(1.42, .46, 3.62), tips=[A(2.36, 1.02, 4.80), A(2.86, 1.56, 3.92), A(2.70, 1.92, 3.02)], trail=A(1.50, 1.96, 2.02), flank=A(.18, 1.12, 1.24), bow=(0, 0, .13))
ROCK = ('#2a0a12', '#5c1a1e', '#94302a', '#c4543a')


def back(t, c):
    """Three thin layers of sand run round the trunk like rock, the rest is calm; the sign on the shoulder."""
    h = c.s + .012 * cos(c.aa * 3) + t.noise(.6, 3, 2) * .006
    for a_ in (.335, .355, .60, .615, .80):
        t.paint(E['k2'], sm(np.abs(h - a_), .0042, .0026) * (c.k == 0) * sm(c.aa, 2.1, 1.7) * .9)
    sign(t, (.42, -.02, 2.02), (1, -.20, .10), size=.24, col=GOLD1, edge=E['deep'])


def layers(t, a, u, P, mm):
    """Rock layers as arcs across the wing, each with a dark joint: red, rust, ochre, sand."""
    q = u + .06 * np.cos((a - .5) * 2 * pi) * -.5 + t.noise(.45, 3, 2) * .028
    st = [(.0, '#3a0c16'), (.24, '#5c1a1e'), (.25, '#7a2420'), (.42, '#8e2e26'), (.43, '#b04a30'), (.56, '#b85434'), (.57, '#d08a54'), (.70, '#d89a62'), (.71, '#a83e2a'), (.78, '#b04630'), (.79, '#eebf88'), (.95, '#fbe2b8')]
    t.paint(t.ramp(q, st), sm(q, .10, .24))
    for a_ in (.245, .425, .565, .705, .785):
        t.shade(.55, sm(q, a_ - .035, a_ - .002) * sm(q, a_ + .004, a_ - .001), '#2a0610').raise_(.006, sm(q, a_ - .004, a_ + .004))
    t.shade(.45, sm(mm, .07, .0), '#3a0a10')


ft = dict(r=.092, L=.22, claw_l=.21, spread=30, back=True, cl=(E['deep'], '#6a3a28', IV1))
D = drake(m, E, SP, SR, fr, HL, FL_, W, [(.24, .31), (.23, .30), (.145, .165), (.115, .13), (.088, .09), (.09, .09)], [(.16, .18), (.145, .16), (.100, .105), (.082, .085), (.062, .062), (.058, .058)], ft, None,
          lambda sk: hide(sk, E, cols=ROCK, glove=(E['deep'], .55), over=back, belly=(E['k0'], E['k1'], '#e8b47c')), wing_skin(('#3a0c16', '#8e2e26', '#d89a62'), vein='#2a0610', hem='#fff0d0', over=layers, veins=5),
          headkw=dict(cols=ROCK, wide=.98, tris=3400), wingkw=dict(r=.054, bone_paint=horn((E['deep'], '#5c1a1e', '#94302a'), .001), scallop=.21, sag=.12, arm_cols=ROCK), scales=16, hang=A(.10, -1, -.45),
          extra=[ball((.16, .22, .20), 14, 10).move(q * .22, .06, 1.98) for q in (1, -1)])
TAIL, NECK = D.tail, D.neck
BH = horn((E['deep'], '#7a4030', IV1, IV2), 7)
for q in (1, -1):                                                                             # two long spires, straight back and up, and a short pair at the cheek
    m.add(curve_horn([fr(q * .14, -.12, .18), fr(q * .22, -.52, .44), fr(q * .30, -1.08, .72), fr(q * .34, -1.72, 1.16)], .092 * fr.k, 12, 6).brush(BH), 'head')
    m.add(curve_horn([fr(q * .22, -.18, .0), fr(q * .40, -.48, -.04), fr(q * .50, -.88, -.02)], .058 * fr.k, 10, 5).brush(BH), 'head')
KW = dict(el=E, bend=14, curl=22, n=9, sides=10, cols=('#1e0810', '#4a141c', '#7a2622', '#b0482e'))
for k, L, b in ((9, .28, NECK[-2]), (8, .34, NECK[-3]), (7, .42, NECK[0]), (6, .50, 'chest'), (5, .48, 'hips'), (4, .44, 'hips'), (3, .36, TAIL[0]), (2, .26, TAIL[1])):
    T = unit(SP[min(k + 1, 10)] - SP[k - 1]); n = np.cross(T, A(1, 0, 0)); n = n if n @ A(0, 1, .6) > 0 else -n
    m.add(scute(SP[k] + n * SR[k][1] * .82, unit(n * .62 - T), n, L, L * .62, thick=.035, **KW), b)
d0 = unit(SP[0] - SP[1])
m.add(scute(SP[0] - d0 * .10, d0, UP, .80, .36, E, bend=-8, cols=KW['cols'], wide=.40, base=.2, thick=.05), TAIL[-1])

# ---------------------------------------------------------------- stance and movement: upright, claws raised, it looks down on the rival
hind = D.hind
FT = {k: {} for k in hind}
m.stance({'chest': (0, 0, 5), **{b: (0, 0, 4) for b in NECK}, 'head': (2, 0, 8), 'jaw': (20, 0, 0), 'fthigh.L': (-10, 0, 4), 'fthigh.R': (8, 0, -4), 'fshin.L': (-8, 0, 0), **{b: (0, 0, -9) for b in TAIL}})
SOFT = [dict(bones=TAIL, w=.36, gain=.7, amp=2.2, axis=(0, 0, 1), most=26)]
IC = ('#fff0d0', '#eebf88', '#b04a30')
for i in range(3):
    fx_shards(m, f'fx_s{i}', IC, 6, .50 + .12 * i, .75 + .35 * i, 30 + i, sides=5)
fx_ring(m, 'fx_ring', IC, 1.0)
for i in range(4):
    fx_shards(m, f'fx_w{i}', IC, 4, .30, 1.45 if i < 2 else 1.05, 40 + i, lean=.16, sides=5)
mv = lambda name, L, K, feet=None, **k: move(m, name, L, K, FT if feet is None else feet, SOFT, **k)
wings, bend = D.wings, D.bend
arms = lambda x, y=0: {'fthigh.L': (x, 0, 0), 'fthigh.R': (x, 0, 0), 'fshin.L': (y, 0, 0), 'fshin.R': (y, 0, 0)}
mv('idle', 90, merge({0: {}, 45: {'hips': dict(loc=(0, 0, -.03)), 'chest': (-1.5, 0, 0), 'jaw': (-5, 0, 0), **bend(-2, 5), **wings(-5, 4, 4), **arms(-4, 3)}, 90: {}}, wag(TAIL, {0: 0, 24: 1, 66: -1, 90: 0}, 5, 2, 0)), loop=True, step=3)

ATT, HIT = 72, 36                                                                             # wings back, then the whole height of it falls forward
fa = {hind[0]: {24: (0, 0, 0), 29: (0, -.40, .22, -10), 33: (0, -.80, 0), 52: (0, -.80, 0), 58: (0, -.40, .16), 65: (0, 0, 0)}, hind[1]: {}}
K = merge({0: {}, 13: {'hips': dict(loc=(0, .10, -.12), rot=(-6, 0, 0)), 'chest': (-7, 0, 0), **bend(-7, 0, 4), **wings(-10, -6, -6, 10), **arms(-26, -14), 'jaw': (-14, 0, 0)}, 25: {'hips': dict(loc=(0, .14, -.14), rot=(-8, 0, 0)), 'chest': (-9, 0, 0), **bend(-9, 0, 4), **wings(-13, -7, -7, 14), **arms(-34, -18), 'jaw': (0, 0, 0)},
           34: {'hips': dict(loc=(0, -.52, -.30), rot=(28, 0, 0)), 'chest': (12, 0, 0), **bend(4, -8, -26), **wings(34, 10, 10, -10), **arms(22, 12), 'jaw': (20, 0, 0)}, 48: {'hips': dict(loc=(0, -.50, -.28), rot=(26, 0, 0)), 'chest': (11, 0, 0), **bend(4, -8, -24), **wings(24, 8, 8, -6), **arms(16, 8), 'jaw': (16, 0, 0)}, 60: {'jaw': (-8, 0, 0), **bend(-2)}, ATT: {}}, wag(TAIL, {24: 0, 33: 1, 46: -.4, 60: 0}, 8, 0, 1))
for i in range(3):
    p = (((-1) ** i) * .22, -2.75 - .72 * i, 0); f = HIT - 1 + 2 * i
    show(K, f'fx_s{i}', (f, (.7, .1, .7), off(p)), (f + 4, 1.08, off(p)), (f + 7, 1, off(p)), (f + 16, 1, off(p)), (f + 22, (1, .02, 1), off(p)))
show(K, 'fx_ring', (HIT - 1, .4, off((0, -2.7, .03))), (HIT + 9, 1.8, off((0, -2.7, .03))), (HIT + 14, 2.0, off((0, -2.7, -.05))))
mv('attack', ATT, K, fa, hit=HIT)

DEF = 66                                                                                      # the wings close in front like a wall of rock
wall = {'hips': dict(loc=(0, .10, -.26), rot=(4, 0, 0)), 'chest': (6, 0, 0), **bend(5, 0, 6), **wings(46, 16, 14, -40), **arms(-14, -20), 'jaw': (-18, 0, 0)}
K = merge({0: {}, 13: wall, 46: {**wall, 'hips': dict(loc=(0, .10, -.275), rot=(4, 0, 0))}, DEF: {}})
for i in range(4):
    p = ((1 if i % 2 else -1) * (.62 if i < 2 else 1.40), -1.75 + (.0 if i < 2 else .45), 0); q = 10 + i
    show(K, f'fx_w{i}', (q, (.7, .05, .7), off(p)), (q + 5, 1.05, off(p)), (q + 8, 1, off(p)), (46, 1, off(p)), (53, (1, .02, 1), off(p)))
mv('defend', DEF, K, guard=(15, 46))

SUM = 70                                                                                      # it drops from the height of the cliff, lands, stands up and roars
K = merge({0: {'root': dict(loc=(0, 1.6, 4.6)), **wings(-8, -6, 0), 'jaw': (-18, 0, 0)}, 9: {'root': dict(loc=(0, .9, 2.7)), **wings(34, 10, 4), 'jaw': (-18, 0, 0)}, 17: {'root': dict(loc=(0, .3, 1.0)), **wings(-8, -6, 0)}, 24: {'root': dict(loc=(0, 0, 0)), **wings(30, 8, 4)}, 30: {'hips': dict(loc=(0, .04, -.34), rot=(8, 0, 0)), **bend(5), **wings(24, 8, 8)},
           44: {'hips': dict(loc=(0, .04, .02), rot=(-4, 0, 0)), 'chest': (-6, 0, 0), **bend(-6, -8, -2), 'jaw': (16, 0, 0), **wings(-8, -5, -5, 6), **arms(-20, -10)}, 56: {'hips': dict(loc=(0, .04, .02), rot=(-4, 0, 0)), 'chest': (-5, 0, 0), **bend(-5, -8, -2), 'jaw': (12, 0, 0), **wings(-7, -4, -4, 6), **arms(-16, -8)}, SUM: {}})
free = {k: {0: None, 20: None, 24: (0, 0, 0)} for k in FT}
for i in range(4):
    a = 2 * pi * i / 4 + .75; p = (1.15 * cos(a), .5 + 1.35 * sin(a), 0)
    show(K, f'fx_w{i}', (25 + i, (.4, .05, .4), off(p)), (30 + i, .55, off(p)), (48, .55, off(p)), (56, (.6, .02, .6), off(p)))
show(K, 'fx_ring', (24, .5, off((0, .4, .03))), (35, 2.3, off((0, .4, .03))), (41, 2.5, off((0, .4, -.05))))
mv('summon', SUM, K, free)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=48, pitch=-4, zoom=1.28), ao_tint='#3a1030')

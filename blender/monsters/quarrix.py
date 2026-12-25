"""Quarrix, Geode Hatchling: a whole dragon, low before the leap. Outside dark red like the bark of a geode; the wings are its inside: when they open, one sees
agate bands and amber, thin enough for light. Nothing is stuck onto the body. Its warrior is Geodrun. Body, wings and head from decks/dragon.py."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

duel()

E = STONE
m = Wyrm('quarrix', 'Quarrix, Geode Hatchling', deck='Dragon', role='small', attribute='EARTH', type='Dragon', level=3, atk=1400, defense=1900, accent='#ffb53e', range='melee', reach=3.4,
         lore='The miners took it for a stone and carried it home, where it slept through two kings and a flood. It has since woken once, and the hill it disliked is now a valley.')
SP = np.array([(0, 2.95, .62), (0, 2.42, .36), (0, 1.88, .42), (0, 1.40, .66), (0, .96, .86), (0, .48, .92), (0, .00, .94), (0, -.36, 1.10), (0, -.68, 1.36), (0, -1.00, 1.56), (0, -1.34, 1.62)])
SR = np.array([(.03, .03), (.075, .07), (.125, .12), (.19, .19), (.30, .29), (.31, .31), (.40, .39), (.31, .32), (.225, .235), (.18, .19), (.165, .17)])
fr = Frame(A(0, -1.42, 1.66), .90, -8)
HL = (A(.25, .92, .84), A(.52, .60, .60), A(.50, .98, .30), A(.54, .82, .09))
FL_ = (A(.30, -.06, .86), A(.60, .16, .56), A(.58, -.12, .29), A(.62, -.28, .09))
W = dict(shoulder=A(.26, .10, 1.24), elbow=A(.92, .56, 1.82), wrist=A(1.50, .14, 2.42), tips=[A(2.66, .62, 3.02), A(2.86, 1.52, 2.36), A(2.46, 2.14, 1.72)], trail=A(1.32, 1.86, 1.28), flank=A(.20, 1.12, 1.02), bow=(0, 0, .15))
BARK = ('#2c0616', '#651024', '#a01c2a', '#cc3a30')


def back(t, c):
    """Amber runs in a few cracks from the spine down the flanks; the sign on the shoulder."""
    veins(t, c, E, .62, 11, .018, mask=sm(c.aa, 1.5, 1.0) * (c.k == 0) * sm(c.s, .12, .25) * sm(c.s, .82, .70) * sm(t.noise(.7, 5, 1), -.35, -.05))
    sign(t, (.44, -.02, 1.02), (1, -.08, .35), size=.24, col=GOLD1, edge=E['deep'])


def geode(t, a, u, P, mm):
    """The cut face of a geode: dark at the arm, then bands of agate that follow the rim, clear amber at the edge."""
    q = u - .10 * np.abs(a - .5) + t.noise(.40, 3, 2) * .030
    amber = t.ramp(q, [(.30, '#5a1020'), (.52, '#c8501c'), (.72, '#f09a2e'), (.95, '#ffd070')])
    t.paint(amber, sm(q, .26, .50))
    for at_, w_, c_ in ((.45, .022, '#3a0c18'), (.505, .014, '#ffe2a8'), (.60, .030, '#8a2a16'), (.645, .012, '#fff0cc'), (.76, .018, '#c8601c'), (.80, .010, '#fff4d8')):
        t.paint(c_, sm(np.abs(q - at_), w_, w_ * .55) * .92)
    t.shade(.45, sm(mm, .07, .0), '#4a0a10')


ft = dict(r=.088, L=.19, claw_l=.19, spread=30, back=False, cl=(E['deep'], '#7a4a30', IV1))
D = drake(m, E, SP, SR, fr, HL, FL_, W, [(.21, .27), (.20, .26), (.135, .155), (.115, .13), (.090, .09), (.09, .09)], [(.21, .25), (.20, .23), (.140, .145), (.120, .125), (.092, .09), (.09, .09)], ft, ft,
          lambda sk: hide(sk, E, cols=BARK, glove=(E['deep'], .55), over=back, belly=('#5a1a18', '#c8783a', '#f0b464')), wing_skin(('#3a0814', '#7a1420', '#c8501c'), vein='#3a0814', hem='#ffe2a8', over=geode, veins=5),
          headkw=dict(cols=BARK, wide=1.06, tris=3400), wingkw=dict(r=.056, bone_paint=horn((E['deep'], '#5a1424', '#a8301e'), .001), scallop=.21, sag=.12, arm_cols=BARK), scales=16,
          extra=[ball((.19, .26, .22), 14, 10).move(q * .22, .02, 1.02) for q in (1, -1)])
TAIL, NECK = D.tail, D.neck
BH = horn((E['deep'], '#5a2418', '#c8641e', '#ffb53e', '#ffe9b0'), 6)                         # horns of amber: dark at the root, clear at the point
for q in (1, -1):
    m.add(curve_horn([fr(q * .16, -.12, .18), fr(q * .34, -.40, .40), fr(q * .50, -.86, .48), fr(q * .52, -1.36, .74)], .100 * fr.k, 12, 6).brush(BH), 'head')
    m.add(curve_horn([fr(q * .22, -.18, .0), fr(q * .42, -.46, .0), fr(q * .54, -.84, .06)], .062 * fr.k, 10, 5).brush(BH), 'head')
KW = dict(el=E, bend=16, curl=24, n=9, sides=10, cols=('#1e0814', '#4a0e22', '#7a1a28', '#b83028'))
for k, L, b in ((9, .30, NECK[-2]), (8, .38, NECK[-3]), (7, .46, NECK[0]), (6, .54, 'chest'), (5, .52, 'hips'), (4, .46, 'hips'), (3, .36, TAIL[0]), (2, .28, TAIL[1])):     # one crest from the nape to the tail
    m.add(scute(SP[k] + UP * SR[k][1] * .82, A(0, 1, .60), UP, L, L * .62, thick=.035, **KW), b)
d0 = unit(SP[0] - SP[1])
m.add(scute(SP[0] - d0 * .10, d0, UP, .74, .44, E, bend=-8, cols=KW['cols'], wide=.45, base=.2, thick=.05), TAIL[-1])

# ---------------------------------------------------------------- stance and movement: the chest low, wings wide, the jaws open towards the rival
hind, front_ = D.hind, D.front
FT = {k: {} for k in (*hind, *front_)}
m.stance({'chest': (3, 0, 4), **{b: (x, 0, 5) for b, x in zip(NECK, (3, 2, -3, -5))}, 'head': (-3, 0, 7), 'jaw': (24, 0, 0), **{b: (0, 0, -9) for b in TAIL}})
SOFT = [dict(bones=TAIL, w=.36, gain=.7, amp=2.2, axis=(0, 0, 1), most=26)]
IC = (E['k3'], E['k2'], E['k1'])
for i in range(4):
    fx_shards(m, f'fx_s{i}', IC, 5, .42 + .10 * i, .70 + .28 * i, 30 + i)
fx_ring(m, 'fx_ring', IC, 1.0)
for i in range(5):
    fx_shards(m, f'fx_w{i}', IC, 5, .34, .95 + .22 * (i in (1, 3)) + .40 * (i == 2), 40 + i, lean=.25)
mv = lambda name, L, K, feet=None, **k: move(m, name, L, K, FT if feet is None else feet, SOFT, **k)
wings, bend = D.wings, D.bend
mv('idle', 90, merge({0: {}, 45: {'hips': dict(loc=(0, 0, -.03)), 'chest': (-1.5, 0, 0), 'jaw': (-5, 0, 0), **bend(-2, 5), **wings(-7, 4, 5)}, 90: {}}, wag(TAIL, {0: 0, 24: 1, 66: -1, 90: 0}, 5, 2, 0)), loop=True, step=3)

ATT, HIT = 72, 37                                                                             # it rises on its hind legs, wings up, and comes down with both claws
fa = {hind[0]: {}, hind[1]: {}, front_[0]: {7: (0, 0, 0), 16: (0, -.05, .62, -30), 26: (0, -.12, .74, -34), 33: (0, -.62, 0), 50: (0, -.62, 0), 60: (0, -.3, .14, 8)}, front_[1]: {8: (0, 0, 0), 17: (0, -.05, .60, -30), 26: (0, -.12, .72, -34), 33: (0, -.62, 0), 53: (0, -.62, 0), 63: (0, -.3, .14, 8)}}
K = merge({0: {}, 8: {'hips': dict(loc=(0, .06, -.10), rot=(3, 0, 0)), **bend(3), **wings(8, 2, 2), 'jaw': (-14, 0, 0)}, 18: {'hips': dict(loc=(0, .20, .08), rot=(-24, 0, 0)), 'chest': (-8, 0, 0), **bend(3, 0, 12), **wings(-24, -6, -6, 10), 'jaw': (-6, 0, 0)}, 26: {'hips': dict(loc=(0, .20, .11), rot=(-28, 0, 0)), 'chest': (-9, 0, 0), **bend(2, 0, 14), **wings(-30, -8, -8, 14), 'jaw': (8, 0, 0)},
           33: {'hips': dict(loc=(0, -.52, -.12), rot=(9, 0, 0)), 'chest': (6, 0, 0), **bend(1, -8, -6), **wings(26, 8, 10, -14), 'jaw': (18, 0, 0)}, 47: {'hips': dict(loc=(0, -.50, -.10), rot=(8, 0, 0)), 'chest': (5, 0, 0), **bend(1, -8, -6), **wings(16, 6, 6, -8), 'jaw': (14, 0, 0)}, 60: {**wings(-4)}, ATT: {}}, wag(TAIL, {18: 0, 33: -1, 48: .3, 60: 0}, 8, 0, 1))
for i in range(4):
    p = (((-1) ** i) * .16, -2.15 - .66 * i, 0); f = HIT - 3 + 2 * i
    show(K, f'fx_s{i}', (f, (.7, .1, .7), off(p)), (f + 4, 1.08, off(p)), (f + 7, 1, off(p)), (f + 17, 1, off(p)), (f + 23, (1, .02, 1), off(p)))
show(K, 'fx_ring', (33, .4, off((0, -1.35, .03))), (43, 1.7, off((0, -1.35, .03))), (48, 1.9, off((0, -1.35, -.05))))
mv('attack', ATT, K, fa, hit=HIT)

DEF = 66                                                                                      # it closes like a stone: down, the wings folded round in front
g_ = {'hips': dict(loc=(0, .08, -.24), rot=(5, 0, 0)), 'chest': (4, 0, 0), **bend(3, 0, 8), **wings(40, 12, 14, -34), 'jaw': (-22, 0, 0)}
K = merge({0: {}, 13: g_, 46: {**g_, 'hips': dict(loc=(0, .08, -.25), rot=(5, 0, 0))}, DEF: {}})
for i in range(5):
    a = math.radians((i - 2) * 26); p = (1.95 * sin(a), -.15 - 2.45 * cos(a), 0); q = 9 + 2 * abs(i - 2)
    show(K, f'fx_w{i}', (q, (.6, .05, .6), off(p)), (q + 5, 1.06, off(p)), (q + 8, 1, off(p)), (46, 1, off(p)), (53, (1, .02, 1), off(p)))
mv('defend', DEF, K, guard=(15, 46))

SUM = 70                                                                                      # it breaks out of the ground, opens the wings and roars
dn = {**wings(44, 14, 18, -30), **bend(6, 0, 10), 'jaw': (-22, 0, 0)}
K = merge({0: {'root': dict(loc=(0, 0, -3.0)), **dn}, 14: {'root': dict(loc=(0, 0, -1.7)), **dn}, 26: {'root': dict(loc=(0, 0, .30), rot=(-8, 0, 0)), **wings(-20, -6, -6, 8), **bend(-2)}, 33: {'root': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.16)), **wings(20, 6, 8), **bend(3)},
           46: {'hips': dict(loc=(0, .06, .02), rot=(-7, 0, 0)), 'chest': (-7, 0, 0), **bend(-6, -8, -4), 'jaw': (14, 0, 0), **wings(-14, -6, -6, 6)}, 56: {'hips': dict(loc=(0, .06, .02), rot=(-7, 0, 0)), 'chest': (-6, 0, 0), **bend(-5, -8, -4), 'jaw': (10, 0, 0), **wings(-12, -5, -5, 6)}, SUM: {}})
free = {k: {0: None, 28: None, 33: (0, 0, 0)} for k in FT}
for i in range(5):
    a = 2 * pi * i / 5 + .3; p = (1.25 * cos(a), .3 + 1.5 * sin(a), 0)
    show(K, f'fx_w{i}', (3 + i, (.5, .05, .5), off(p)), (9 + i, .6, off(p)), (32, .6, off(p)), (40, (.7, .02, .7), off(p)))
show(K, 'fx_ring', (33, .4, off((0, .2, .03))), (43, 2.2, off((0, .2, .03))), (48, 2.4, off((0, .2, -.05))))
mv('summon', SUM, K, free)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=50, pitch=-2, zoom=1.16), ao_tint='#3a1030')

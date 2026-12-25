"""Quarrix, Geode Hatchling: a young dragon as broad as it is long, still half a stone. Its back lies open like a cut geode, with agate rings painted round
the hollow and five amber crystals in it; amber runs in the cracks of its hide. Its warrior is Geodrun. Body and head from decks/dragon.py."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = STONE
m = Wyrm('quarrix', 'Quarrix, Geode Hatchling', deck='Dragon', role='small', attribute='EARTH', type='Dragon', level=3, atk=1400, defense=1900, accent='#ffb53e', range='melee', reach=3.4,
         lore='The miners took it for a stone and carried it home, where it slept through two kings and a flood. It has since woken once, and the hill it disliked is now a valley.')
SP = np.array([(0, 1.78, .44), (0, 1.38, .34), (0, .98, .48), (0, .56, .74), (0, .10, .84), (0, -.32, .84), (0, -.62, .92), (0, -.80, 1.00)])
SR = np.array([(.09, .08), (.155, .14), (.24, .22), (.40, .36), (.48, .42), (.45, .41), (.34, .33), (.29, .28)])
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', SP[3], SP[4], 'root'); m.bone('chest', SP[4], SP[5], 'hips'); m.bone('neck', SP[5], SP[7], 'chest')
TAIL = m.chain('tail', SP[3::-1], 'hips')
fr = Frame(A(0, -.92, 1.06), .86, -9)
m.bone('head', SP[7], fr(0, .5, .1), 'neck'); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
HL = (A(.30, .56, .70), A(.56, .26, .50), A(.56, .60, .27), A(.58, .46, .10))
FL_ = (A(.32, -.28, .76), A(.58, -.10, .48), A(.58, -.34, .25), A(.60, -.44, .10))
hind, front_ = leg_bones(m, 'h', HL, 'hips'), leg_bones(m, 'f', FL_, 'chest')
m.mirror_bones()
GC = A(0, .14, 1.10)


def stone(t, c):
    top = sm(t.n[:, 2], .0, .35)
    e = 1 - np.hypot((t.wx) / .40, (t.wy - GC[1]) / .56)                                      # the open hollow on the back
    veins(t, c, E, .66, 11, .023, mask=sm(e, -.10, -.22) * sm(c.aa, 1.9, 1.5) * sm(t.wz, .30, .46) * sm(t.noise(.7, 5, 1), -.35, -.05))
    agate(t, e * .42, E, .030, top * (c.k == 0))
    sign(t, (.62, -.16, .66), (1, -.10, .35), size=.24, col=GOLD1, edge=E['deep'])


ft = dict(r=.105, L=.17, claw_l=.15, spread=30, back=False, cl=(E['deep'], E['k0'], IV1))
beast(m, SP, SR, [TAIL[2], TAIL[1], TAIL[0], 'hips', 'chest', 'neck', 'neck'],
      [dict(name='h', pts=HL, r=[(.24, .28), (.24, .28), (.185, .20), (.155, .17), (.125, .125), (.12, .12)], foot=ft, n=(1, -.2, .3), scales=9),
       dict(name='f', pts=FL_, r=[(.24, .25), (.23, .24), (.180, .18), (.150, .155), (.125, .125), (.12, .12)], foot=ft, n=(1, -.2, .3), scales=9)],
      lambda sk: hide(sk, E, glove=(E['deep'], .62), over=stone, keep=.40), scales=14, tris=10500, voxel=.030, extra=[ball((.20, .22, .20), 14, 10).move(q * .30, -.26, .84) for q in (1, -1)])


def face(t, x, f, z):
    ax = np.abs(x)
    y = np.abs(f - .30 - ax * .7)
    v = sm(y, .030, .016) * sm(ax, .24, .18) * (t.n @ fr.z > 0)
    w = np.maximum(v, sm(ax, .022, .012) * sm(f, .32, .36) * sm(f, .82, .76) * (t.n @ fr.z > 0))
    t.shade(.5, sm(y, .06, .02) * sm(ax, .26, .18) * (t.n @ fr.z > 0), '#3a0418').paint(E['k2'], w).raise_(-.008, w)


head(m, fr, el=E, wide=1.34, high=1.06, snout=1.24, over=face, brow=1.35, tris=4200)
BH = horn((E['deep'], '#7a4a30', IV1, IV2), 4)
for q in (1, -1):
    m.add(curve_horn([fr(q * .25, -.10, .20), fr(q * .42, -.24, .32), fr(q * .52, -.44, .50), fr(q * .50, -.60, .72)], .090 * fr.k, 12, 6).brush(BH), 'head')
    m.add(curve_horn([fr(q * .31, -.10, -.02), fr(q * .46, -.22, -.06), fr(q * .54, -.40, -.08)], .062 * fr.k, 10, 5).brush(BH), 'head')
m.add(curve_horn([fr(0, .74, .13), fr(0, .80, .24), fr(0, .76, .37)], .058 * fr.k, 10, 5).brush(BH), 'head')
for i, (x, y, dx, dy, h, r) in enumerate(((0, .10, .02, .05, .86, .150), (.17, -.13, .34, -.32, .56, .110), (-.18, -.08, -.40, -.18, .60, .115), (.16, .34, .36, .40, .54, .105), (-.15, .38, -.28, .52, .48, .100))):
    m.add(gem_(A(x, y, 1.14 - .3 * abs(x)), A(dx, dy, 1), h, r, E, i), bones=['hips', 'chest'], power=2)
for i, (dx, dz, h) in enumerate(((0, .25, .46), (.75, .15, .32), (-.75, .15, .32))):
    m.add(gem_(SP[0] + A(0, .02, 0), A(dx, 1, dz), h, .085, E, 8 + i), TAIL[-1])

# ---------------------------------------------------------------- stance and movement
FT = {k: {} for k in (*hind, *front_)}
m.stance({'head': (3, 0, 5), 'neck': (0, 0, 5), TAIL[0]: (0, 0, -6), TAIL[1]: (0, 0, -10), TAIL[2]: (-6, 0, -12)})
SOFT = [dict(bones=TAIL, w=.42, gain=.6, amp=2.0, axis=(0, 0, 1), most=24)]
IC = (E['k3'], E['k2'], E['k1'])
for i in range(4):
    fx_shards(m, f'fx_s{i}', IC, 6, .42 + .10 * i, .70 + .28 * i, 30 + i)
fx_ring(m, 'fx_ring', IC, 1.0)
for i in range(5):
    fx_shards(m, f'fx_w{i}', IC, 5, .34, .95 + .22 * (i in (1, 3)) + .40 * (i == 2), 40 + i, lean=.25)
mv = lambda name, L, K, feet=FT, **k: move(m, name, L, K, feet, SOFT, **k)
mv('idle', 90, merge({0: {}, 45: {'hips': dict(loc=(0, 0, -.025)), 'chest': (-1.5, 0, 0), 'neck': (-2, 0, 3), 'jaw': (5, 0, 0)}, 90: {}}, wag(TAIL, {0: 0, 24: 1, 66: -1, 90: 0}, 7, 2, 0)), loop=True, step=3)

ATT, HIT = 72, 35
fa = {hind[0]: {}, hind[1]: {}, front_[0]: {7: (0, 0, 0), 16: (.0, -.10, .62, -32), 26: (0, -.18, .70, -34), 33: (0, -.62, 0), 50: (0, -.62, 0), 60: (0, -.3, .14, 8)}, front_[1]: {8: (0, 0, 0), 17: (.0, -.10, .60, -32), 26: (0, -.18, .68, -34), 33: (0, -.62, 0), 53: (0, -.62, 0), 63: (0, -.3, .14, 8)}}
K = merge({0: {}, 8: {'hips': dict(loc=(0, .06, -.10), rot=(3, 0, 0)), 'neck': (8, 0, -4), 'head': (4, 0, 0)}, 18: {'hips': dict(loc=(0, .20, .10), rot=(-26, 0, 0)), 'chest': (-8, 0, 0), 'neck': (0, 0, -5), 'head': (14, 0, -5), 'jaw': (12, 0, 0)}, 26: {'hips': dict(loc=(0, .20, .13), rot=(-29, 0, 0)), 'chest': (-9, 0, 0), 'neck': (-3, 0, -5), 'head': (14, 0, -5), 'jaw': (26, 0, 0)},
           33: {'hips': dict(loc=(0, -.52, -.14), rot=(9, 0, 0)), 'chest': (6, 0, 0), 'neck': (3, 0, -5), 'head': (-10, 0, -5), 'jaw': (30, 0, 0)}, 47: {'hips': dict(loc=(0, -.50, -.12), rot=(8, 0, 0)), 'chest': (5, 0, 0), 'neck': (2, 0, -5), 'head': (-10, 0, -5), 'jaw': (24, 0, 0)}, 58: {'jaw': (2, 0, 0)}, ATT: {}}, wag(TAIL, {18: 0, 33: -1, 48: .3, 60: 0}, 9, 0, 1))
for i in range(4):                                                                            # crystals that break out of the ground one after the other, up to the rival
    p = (((-1) ** i) * .16, -1.95 - .66 * i, 0); f = HIT - 3 + 2 * i
    show(K, f'fx_s{i}', (f, (.7, .1, .7), off(p)), (f + 4, 1.08, off(p)), (f + 7, 1, off(p)), (f + 17, 1, off(p)), (f + 23, (1, .02, 1), off(p)))
show(K, 'fx_ring', (33, .4, off((0, -1.35, .03))), (43, 1.7, off((0, -1.35, .03))), (48, 1.9, off((0, -1.35, -.05))))
mv('attack', ATT, K, fa, hit=HIT + 2)

DEF = 66
K = merge({0: {}, 13: {'hips': dict(loc=(0, .06, -.30), rot=(8, 0, 0)), 'chest': (7, 0, 0), 'neck': (4, 0, -5), 'head': (3, 0, -5), 'jaw': (0, 0, 0)}, 46: {'hips': dict(loc=(0, .06, -.31), rot=(8, 0, 0)), 'chest': (7, 0, 0), 'neck': (4, 0, -5), 'head': (3, 0, -5)}, DEF: {}})
for i in range(5):
    a = math.radians((i - 2) * 26); p = (1.75 * sin(a), -.05 - 2.25 * cos(a), 0); q = 9 + 2 * abs(i - 2)
    show(K, f'fx_w{i}', (q, (.6, .05, .6), off(p)), (q + 5, 1.06, off(p)), (q + 8, 1, off(p)), (46, 1, off(p)), (53, (1, .02, 1), off(p)))
mv('defend', DEF, K, guard=(15, 46))

SUM = 66                                                                                      # it sits in the ground like a stone, shakes itself free and roars
K = merge({0: {'root': dict(loc=(0, 0, -1.9)), 'neck': (20, 0, -5), 'head': (16, 0, -5)}, 8: {'root': dict(loc=(0, 0, -.95)), 'neck': (20, 0, -5), 'head': (16, 0, -5)}, 16: {'root': dict(loc=(0, 0, -.90), rot=(0, 4, 0)), 'neck': (20, 0, -5)}, 21: {'root': dict(loc=(0, 0, -.86), rot=(0, -4, 0)), 'neck': (20, 0, -5), 'head': (16, 0, -5)},
           28: {'root': dict(loc=(0, 0, .38), rot=(-6, 0, 0)), 'neck': (0, 0, 0), 'head': (0, 0, 0)}, 34: {'root': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.16)), 'neck': (8, 0, 0)}, 44: {'hips': dict(loc=(0, .06, .02), rot=(-7, 0, 0)), 'chest': (-7, 0, 0), 'neck': (-12, 0, -5), 'head': (-10, 0, -5), 'jaw': (34, 0, 0)}, 53: {'hips': dict(loc=(0, .06, .02), rot=(-7, 0, 0)), 'chest': (-6, 0, 0), 'neck': (-11, 0, -5), 'head': (-9, 0, -5), 'jaw': (30, 0, 0)}, SUM: {}},
          {0: {}, SUM: {}})
free = {k: {0: None, 29: None, 34: (0, 0, 0)} for k in FT}
for i in range(5):
    a = 2 * pi * i / 5 + .3; p = (1.15 * cos(a), .1 + 1.2 * sin(a), 0)
    show(K, f'fx_w{i}', (3 + i, (.5, .05, .5), off(p)), (9 + i, .55, off(p)), (30, .55, off(p)), (37, (.7, .02, .7), off(p)))
show(K, 'fx_ring', (33, .4, off((0, .1, .03))), (43, 1.9, off((0, .1, .03))), (48, 2.1, off((0, .1, -.05))))
mv('summon', SUM, K, free)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=46, yaw=36, pitch=10, zoom=1.15), ao_tint='#3a1030')

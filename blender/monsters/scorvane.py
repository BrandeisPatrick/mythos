"""Scorvane, Cliff Drake: a drake whose brow is a cliff. High in front and low behind like a slope; the layers of the rock run level through its whole body,
and behind its head rises one great slab, flat on top, with a horn at each corner. Body and head from decks/dragon.py; the strata are painted."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = CLIFF
m = Wyrm('scorvane', 'Scorvane, Cliff Drake', deck='Dragon', role='small', attribute='EARTH', type='Dragon', level=3, atk=1200, defense=1900, accent='#ffb02e', range='melee', reach=3.3,
         lore='The masons counted it as part of the cliff and built the gatehouse against its brow. It let them finish the roof before it stood up.')
SP = np.array([(0, 2.02, .46), (0, 1.62, .36), (0, 1.12, .50), (0, .66, .80), (0, .18, 1.04), (0, -.30, 1.22), (0, -.62, 1.40), (0, -.80, 1.52)])
SR = np.array([(.17, .15), (.125, .12), (.17, .165), (.29, .30), (.36, .37), (.40, .42), (.30, .31), (.25, .25)])
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', SP[3], SP[4], 'root'); m.bone('chest', SP[4], SP[5], 'hips'); m.bone('neck', SP[5], SP[7], 'chest')
TAIL = m.chain('tail', SP[3::-1], 'hips')
fr = Frame(A(0, -.90, 1.60), .80, -14)
m.bone('head', SP[7], fr(0, .5, .1), 'neck'); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
HL = (A(.25, .68, .78), A(.45, .38, .56), A(.45, .74, .29), A(.47, .58, .09))
FL_ = (A(.30, -.26, 1.14), A(.54, -.04, .74), A(.52, -.32, .38), A(.54, -.44, .10))
hind, front_ = leg_bones(m, 'h', HL, 'hips'), leg_bones(m, 'f', FL_, 'chest')
m.mirror_bones()
LAY = [(-.1, '#4a1420'), (.12, '#5e1a22'), (.13, '#8e2c28'), (.30, '#a23428'), (.31, '#e0a070'), (.36, '#eebf88'), (.37, '#b03a2c'), (.60, '#c4402e'), (.61, '#7a1e26'), (.70, '#8c2428'), (.71, '#c8442f'), (.90, '#d24c34'), (.91, '#eebf88'), (.985, '#f6d3a0'),
       (.995, '#a02c2a'), (1.12, '#b8362c'), (1.13, '#c4402e'), (1.34, '#cc4636'), (1.35, '#8e2428'), (1.42, '#9a2a2a'), (1.43, '#eebf88'), (1.50, '#f6d3a0'), (1.51, '#c4402e'), (1.78, '#d04a34'), (1.79, '#8e2428'), (1.86, '#982a2a'), (1.87, '#c4402e'), (2.6, '#d25038')]


def strata(t, z=None, mask=1., amp=.045):
    """Level layers of sandstone: broad red ones, thin cream ones, each with a small step where the harder rock stands out."""
    z = t.wz if z is None else z
    h = z + t.noise(.75, 3, 2) * amp + .03 * sin(t.wy * 3.1 + 1)
    t.paint(t.ramp(h, LAY), mask)
    for a in (.31, .61, .91, 1.13, 1.43, 1.79):
        t.shade(.55, sm(h, a - .055, a - .004) * sm(h, a + .004, a - .004) * mask, '#3a0a20').light(.30, sm(h, a, a + .008) * sm(h, a + .035, a + .012) * mask, '#ffe6c0')
        t.raise_(.012, sm(h, a - .006, a + .006) * sm(h, a + .10, a + .04) * mask)
    t.light(.16, sm(t.n[:, 2], .35, .95) * mask, '#ffd2a0').shade(.45, sm(t.hollow, .25, .85) * mask, '#4a0a28')
    return h


def rock(sk):
    base = hide(sk, E, belly=(E['k0'], E['k1'], E['k2']), keep=0)

    def fn(t):
        base(t)
        c = sk.where(t)
        up = t.soft((c.belly * pi - c.aa) * c.r - .012, .008)
        # on the trunk the layers run lengthwise: from the flank up to one broad field along the back; the legs stay calm
        lie = np.interp(c.aa, [0, .42, .80, 1.25, 1.7, 2.3], [1.70, 1.60, 1.40, 1.05, .62, .20]) + .10 * cos(c.s * 9) * sm(c.aa, .2, .6)
        strata(t, np.where(c.k == 0, lie, .50 + .10 * sm(t.wz, 0, 1)), np.where(c.belly < 1, up, 1.))
        r, rim, n = tiles(t, c.aa * c.N / (2 * pi), c.v, 3)
        k = t.soft((1 - c.aa / pi) - .45 + (n - .5) * .3, .02) * c.edge
        t.shade(.38, rim * k, '#3a0424').light(.12, sm(r, .55, .95) * k, '#ffd2a0').raise_(.009, r * k)
        toe = sm(t.wz, .20, .10) * (c.k > 0)
        t.paint(E['deep'], toe * .75)
        sign(t, (.44, -.26, 1.18), (1, -.10, .30), size=.27, col=GOLD1, edge=E['deep'])
    return fn


ft = dict(r=.092, L=.17, claw_l=.15, spread=30, back=False, cl=(E['deep'], '#7a4a30', IV1))
beast(m, SP, SR, [TAIL[2], TAIL[1], TAIL[0], 'hips', 'chest', 'neck', 'neck'],
      [dict(name='h', pts=HL, r=[(.21, .25), (.20, .25), (.145, .16), (.125, .14), (.105, .105), (.105, .105)], foot=ft, n=(1, -.2, .3), scales=9),
       dict(name='f', pts=FL_, r=[(.21, .24), (.20, .23), (.150, .155), (.130, .135), (.110, .11), (.11, .11)], foot=ft, n=(1, -.2, .3), scales=9)],
      rock, scales=14, belly=.74, tris=9000, voxel=.030, extra=[ball((.17, .22, .22), 14, 10).move(q * .28, -.24, 1.24) for q in (1, -1)])


def face(t, x, f, z):
    k = sm(z, -.055, -.025)
    strata(t, None, k * .9, .02)
    d = np.minimum(*(np.linalg.norm((t.w - fr(q * .188 * 1.16, .115, .125)), axis=1) / fr.k for q in (1, -1)))
    t.paint(INK, sm(d, .125, .095))


head(m, fr, el=E, wide=1.16, high=1.0, snout=1.22, over=face, brow=1.5, tris=3400, throat=(E['k0'], E['k1'], E['k2']))

# ---------------------------------------------------------------- the cliff: one slab behind the brow, its horns, a boulder on the tail
o = fr(0, -.10, .16); up_ = unit(fr.dir(0, -1.0, .28)); fw = unit(fr.dir(0, .28, 1.0))
OUT = [(-.26, -.10), (-.52, .02), (-.70, .22), (-.72, .42), (-.60, .55), (-.44, .57), (-.38, .74), (-.24, .84), (.0, .86), (.24, .84), (.38, .74), (.44, .57), (.60, .55), (.72, .42), (.70, .22), (.52, .02), (.26, -.10)]
g = plate(OUT, .15, .09, 6, 4, sharp=180)
g.v[:, 1] += .62 * np.abs(g.v[:, 0]) ** 2.1 - .16 * sm(g.v[:, 2], .35, .9)                     # it folds back at the sides and curls up at the rim
g = g.aim(o, up_, fw)


def slab(t):
    h = (t.w - o) @ up_; x = np.abs(t.wx)
    y = np.hypot(x * .92, h + .05)                                                            # the layers run in arcs round the head, like the edge of a mesa
    strata(t, y * 1.55 + .56, 1., .04)
    e = y - np.interp(np.arctan2(x, h + .05), [0, .45, .62, .8, 1.2, 1.6, 2], [.91, .88, .76, .82, .78, .66, .3])
    rim = sm(e, -.10, -.06)
    t.paint(t.ramp(t.n[:, 2], [(-.5, '#c98a5a'), (.6, '#f6d3a0')]), rim * .9).raise_(.008, rim)
    d = decal(t, o + up_ * .46 + fw * .10, fw, up_)                                           # the sign of the family, cut into the rock
    sg = lambda s_, g_: np.clip(d.shape(_FL, size=s_, grow=g_) + d.shape(_HN, size=s_, grow=g_) + d.shape([(-a, b) for a, b in _HN], size=s_, grow=g_), 0, 1)
    t.paint(E['deep'], sg(.36, .024)).paint(GOLD1, sg(.36, 0)).raise_(-.010, sg(.36, .01))


from decks.dragon import _FL, _HN
m.add(g.use('stone').surface('smooth').tile('stone', plain=True).brush(slab), 'head')
BH = horn((E['deep'], '#7a4030', IV1, IV2), 5)
for q in (1, -1):
    m.add(curve_horn([fr(q * .15, -.02, .20), fr(q * .24, -.10, .46), fr(q * .40, -.06, .74), fr(q * .46, .12, .98)], .078, 13, 6).brush(BH), 'head')
    m.add(curve_horn([fr(q * .26, -.12, -.02), fr(q * .42, -.20, -.10), fr(q * .50, -.12, -.20)], .055, 10, 5).brush(BH), 'head')
for q, (dx, dz) in enumerate(((0, .5), (.75, -.1), (-.75, -.1))):
    d = unit(A(dx, .8, dz + .15))
    m.add(curve_horn([SP[0] + d * .08, SP[0] + d * .24, SP[0] + d * .42 + UP * .04], .075, 10, 4).brush(BH), TAIL[-1])

# ---------------------------------------------------------------- stance and movement
FT = {k: {} for k in (*hind, *front_)}
m.stance({'head': (2, 0, 5), 'neck': (0, 0, 5), TAIL[0]: (0, 0, -7), TAIL[1]: (0, 0, -10), TAIL[2]: (-5, 0, -12)})
SOFT = [dict(bones=TAIL, w=.42, gain=.6, amp=2.0, axis=(0, 0, 1), most=24)]
IC = ('#fff0d0', '#eebf88', '#b04a30')
for i in range(3):
    fx_shards(m, f'fx_s{i}', IC, 6, .50 + .12 * i, .75 + .35 * i, 30 + i, sides=5)
fx_ring(m, 'fx_ring', IC, 1.0)
for i in range(4):
    fx_shards(m, f'fx_w{i}', IC, 4, .30, 1.45 if i < 2 else 1.05, 40 + i, lean=.16, sides=5)
mv = lambda name, L, K, feet=FT, **k: move(m, name, L, K, feet, SOFT, **k)
mv('idle', 90, merge({0: {}, 45: {'hips': dict(loc=(0, 0, -.025)), 'chest': (-1.5, 0, 0), 'neck': (-2, 0, 3), 'jaw': (4, 0, 0)}, 90: {}}, wag(TAIL, {0: 0, 24: 1, 66: -1, 90: 0}, 7, 2, 0)), loop=True, step=3)

ATT, HIT = 72, 35                                                                             # it paws, lowers the cliff and rams
low = {'chest': (8, 0, 0), 'neck': (17, 0, -5), 'head': (22, 0, -5)}
fa = {k: {24: (0, 0, 0), 29: (0, -.70, .30, 14 if k in hind else -14), 34: (0, -1.45, 0), 52: (0, -1.45, 0), 58: (0, -.75, .16), 65: (0, 0, 0)} for k in FT}
fa[front_[0]] = {6: (0, 0, 0), 10: (0, .05, .22, -20), 14: (0, .22, 0), 19: (0, 0, 0), **fa[front_[0]]}
K = merge({0: {}, 11: {'hips': dict(loc=(0, .26, -.08), rot=(2, 0, 0)), 'chest': (3, 0, 0), 'neck': (10, 0, -5), 'head': (10, 0, -5)}, 23: {'hips': dict(loc=(0, .40, -.16), rot=(3, 0, 0)), **low}, 28: {'hips': dict(loc=(0, -.40, .10), rot=(-3, 0, 0)), **low},
           33: {'hips': dict(loc=(0, -1.62, -.12), rot=(6, 0, 0)), **low}, 36: {'hips': dict(loc=(0, -1.70, -.16), rot=(7, 0, 0)), 'chest': (2, 0, 0), 'neck': (4, 0, -5), 'head': (6, 0, -5), 'jaw': (10, 0, 0)}, 50: {'hips': dict(loc=(0, -1.55, -.06), rot=(2, 0, 0)), 'chest': (0, 0, 0), 'neck': (-4, 0, -5), 'head': (-4, 0, -5), 'jaw': (22, 0, 0)}, ATT: {}}, wag(TAIL, {24: 0, 33: 1, 46: -.4, 60: 0}, 10, 0, 1))
for i in range(3):
    p = (((-1) ** i) * .22, -3.05 - .62 * i, 0); f = HIT - 1 + 2 * i
    show(K, f'fx_s{i}', (f, (.7, .1, .7), off(p)), (f + 4, 1.08, off(p)), (f + 7, 1, off(p)), (f + 16, 1, off(p)), (f + 22, (1, .02, 1), off(p)))
show(K, 'fx_ring', (HIT - 1, .4, off((0, -3.0, .03))), (HIT + 9, 1.8, off((0, -3.0, .03))), (HIT + 14, 2.0, off((0, -3.0, -.05))))
mv('attack', ATT, K, fa, hit=HIT)

DEF = 66                                                                                      # the cliff comes down like a gate, rock rises on both sides of it
wall = {'hips': dict(loc=(0, .12, -.22), rot=(4, 0, 0)), 'chest': (9, 0, 0), 'neck': (18, 0, -5), 'head': (24, 0, -5)}
K = merge({0: {}, 13: wall, 46: {**wall, 'hips': dict(loc=(0, .12, -.235), rot=(4, 0, 0))}, DEF: {}})
for i in range(4):
    p = ((1 if i % 2 else -1) * (.88 if i < 2 else 1.36), -1.55 + (.0 if i < 2 else .35), 0); q = 10 + i
    show(K, f'fx_w{i}', (q, (.7, .05, .7), off(p)), (q + 5, 1.05, off(p)), (q + 8, 1, off(p)), (46, 1, off(p)), (53, (1, .02, 1), off(p)))
mv('defend', DEF, K, guard=(15, 46))

SUM = 66
sunk = {'chest': (9, 0, 0), 'neck': (16, 0, -5), 'head': (18, 0, -5)}
K = merge({0: {'root': dict(loc=(0, 0, -2.5)), **sunk}, 14: {'root': dict(loc=(0, 0, -1.2)), **sunk}, 24: {'root': dict(loc=(0, 0, -.35)), **sunk}, 32: {'root': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.12)), **sunk}, 44: {'hips': dict(loc=(0, .06, .04), rot=(-6, 0, 0)), 'chest': (-6, 0, 0), 'neck': (-9, 0, -5), 'head': (-8, 0, -5), 'jaw': (34, 0, 0)},
           53: {'hips': dict(loc=(0, .06, .03), rot=(-6, 0, 0)), 'chest': (-5, 0, 0), 'neck': (-8, 0, -5), 'head': (-7, 0, -5), 'jaw': (29, 0, 0)}, SUM: {}})
free = {k: {0: None, 26: None, 32: (0, 0, 0)} for k in FT}
for i in range(4):
    a = 2 * pi * i / 4 + .75; p = (1.05 * cos(a), .1 + 1.35 * sin(a), 0)
    show(K, f'fx_w{i}', (4 + 2 * i, (.7, .05, .7), off(p)), (11 + 2 * i, .55, off(p)), (34, .55, off(p)), (42, (.6, .02, .6), off(p)))
show(K, 'fx_ring', (12, .5, off((0, .1, .03))), (26, 1.9, off((0, .1, .03))), (32, 2.1, off((0, .1, -.05))))
mv('summon', SUM, K, free)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=46, yaw=34, pitch=8, zoom=1.1), ao_tint='#3a1030')

"""Tricoryx, Mire Hydra: one heavy body, three necks. Each neck spreads into a hood like a cobra's, with the sign of the family on its back; the lower half of
the beast is dyed dark by the bog up to one clean waterline. Three heads that never agree, one of them always looks away. Built with decks/dragon.py."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *
from decks.dragon import _FL, _HN

duel()

E = MIRE
m = Wyrm('tricoryx', 'Tricoryx, Mire Hydra', deck='Dragon', role='ace', attribute='DARK', type='Dragon', level=8, atk=3000, defense=2500, accent='#ffd23c', range='ranged',
         lore='One head remembers, one head listens, and the third has never agreed with either. The old road ends at the edge of its marsh, and so does every map that was drawn by a truthful hand.')
SP = np.array([(0, 3.30, .62), (0, 2.75, .44), (0, 2.10, .62), (0, 1.50, 1.00), (0, .92, 1.28), (0, .28, 1.46), (0, -.36, 1.66), (0, -.58, 2.24), (0, -.46, 2.86), (0, -.58, 3.40), (0, -.90, 3.74)])
SR = np.array([(.05, .05), (.12, .11), (.20, .19), (.31, .30), (.50, .46), (.60, .54), (.64, .60), (.35, .33), (.50, .22), (.34, .19), (.185, .185)])
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', SP[4], SP[5], 'root'); m.bone('chest', SP[5], SP[6], 'hips')
NECK = m.chain('neck', SP[6:], 'chest')
TAIL = m.chain('tail', SP[4::-1], 'hips')
NP = np.array([(.26, -.36, 1.66), (.78, -.70, 1.88), (1.22, -.72, 2.32), (1.46, -.78, 2.80), (1.50, -1.12, 3.10)])
NR = [(.34, .32), (.27, .25), (.38, .18), (.29, .17), (.165, .165)]
NN = [(-.2, .5, 1), (-.3, .6, .8), (-.1, 1, .1), (0, 1, .5), (0, .7, 1)]
SIDE = [m.bone(f'side{i + 1}.L', NP[i], NP[i + 1], f'side{i}.L' if i else 'chest') for i in range(4)]
FC = Frame(A(0, -1.00, 3.82), .98, -14)
FS = Frame(A(1.51, -1.22, 3.16), .86, -8, (.22, -1, 0))
FS_R = Frame(A(-1.51, -1.22, 3.16), .86, -8, (-.22, -1, 0))
m.bone('head', SP[10], FC(0, .5, .1), NECK[-1]); m.bone('jaw', FC(0, -.12, -.06), FC(0, .7, -.10), 'head')
m.bone('hd.L', NP[4], FS(0, .5, .1), SIDE[-1]); m.bone('jw.L', FS(0, -.12, -.06), FS(0, .7, -.10), 'hd.L')
HL = (A(.38, .94, 1.20), A(.72, .52, .82), A(.72, 1.00, .42), A(.75, .78, .12))
FL_ = (A(.42, -.24, 1.30), A(.78, .06, .84), A(.76, -.30, .42), A(.79, -.46, .12))
hind, front_ = leg_bones(m, 'h', HL, 'hips'), leg_bones(m, 'f', FL_, 'chest')
m.mirror_bones()


def bog(t, c):
    """The waterline: dark wine below, a line of gold foam; and the signs on the hoods."""
    trunk = (c.k == 0) * (c.s < .66) + (c.k == 1) + (c.k == 2)
    h = t.wz - .80 - .05 * sin(t.wx * 5 + 1) - .06 * sin(t.wy * 3.4) - t.noise(.5, 7, 2) * .05
    low = t.soft(-h, .008) * trunk
    r = sm(t.wz, 0, .85)
    col = t.col.copy()
    t.paint(t.ramp(r, [(0, E['deep']), (1, E['k1'])]), low * .80)
    t.paint(E['k2'], t.band(h, .0, .034, .006) * trunk).raise_(.006, t.band(h, .0, .034, .01) * trunk)
    t.paint(E['k2'], t.band(h, -.085, .018, .005) * trunk * .55)
    y = (c.v * .42) % 1; tr = (c.k == 0) * (c.s < .67) * sm(c.s, .66, .60)                       # a keel of dark scutes with a gold rim, one over the other
    w = (.40 * (1 - y) ** .7 + .07) * sm(c.s, .0, .06); e = (w - c.aa) * c.r
    t.paint(E['k2'], t.soft(e, .006) * tr).paint(t.ramp(y, [(0, E['deep']), (.6, E['k1']), (1, '#a8486a')]), t.soft(e - .028, .006) * tr).raise_(.018, t.soft(e, .006) * tr * y)
    for at_, n_, up_, s_ in ((SP[8] + A(0, .20, .02), A(0, 1, .02), A(0, 0, 1), .56), ((NP[2] + NP[3]) / 2 + A(-.02, .17, .02), A(-.12, 1, .06), A(.4, 0, .9), .46)):
        for q in ((1, -1) if at_[0] > .01 else (1,)):
            f = A(q, 1, 1)
            d = decal(t, at_ * f, n_ * f, up_ * f, .35)
            sg = lambda g_: np.clip(d.shape(_FL, size=s_, grow=g_) + d.shape(_HN, size=s_, grow=g_) + d.shape([(-a, b) for a, b in _HN], size=s_, grow=g_), 0, 1)
            t.paint(E['deep'], sg(.032)).paint(E['k2'], sg(0)).raise_(.008, sg(0))
    sign(t, (.62, -.22, 1.42), (1, -.08, .28), size=.36, col=E['k2'], edge=E['deep'])


ft = dict(r=.128, L=.27, claw_l=.23, spread=28, back=False, cl=(E['deep'], '#7a3a50', IV1))
beast(m, SP, SR, [*TAIL[::-1], 'hips', 'chest', *NECK],
      [dict(name='h', pts=HL, r=[(.32, .38), (.30, .37), (.215, .235), (.185, .205), (.145, .145), (.14, .14)], foot=ft, n=(1, -.2, .3), scales=11),
       dict(name='f', pts=FL_, r=[(.31, .34), (.29, .32), (.215, .22), (.19, .195), (.150, .15), (.145, .145)], foot=ft, n=(1, -.2, .3), scales=11)],
      lambda sk: hide(sk, E, over=bog, belly=('#3a1030', '#a8643c', '#e8b060'), keep=.55), scales=18, belly=.72, tris=14500, voxel=.036, sides=30,
      necks=[dict(bones=SIDE, pts=NP, r=NR, n=NN, scales=14)], extra=[ball((.26, .32, .30), 14, 10).move(q * .38, -.16, 1.44) for q in (1, -1)])

# ---------------------------------------------------------------- three heads of one family: bull horns, ram horns, ram horns
def face(fr_):
    def fn(t, x, f, z):
        ax = np.abs(x)                                                                        # a bar of the mire colour from the brow to the nostrils, two gold strokes on the crown
        w = np.interp(f, [-.3, -.05, .3, .75, .95], [.02, .11, .075, .06, .02])
        k = (t.n @ fr_.z > .05)
        t.paint(t.ramp(f, [(-.3, E['deep']), (.4, E['k1']), (.95, '#a8486a')]), sm(w - ax, -.004, .010) * k)
        t.paint(E['k2'], sm(np.abs(w - ax), .014, .006) * k * sm(f, -.25, -.1) * sm(f, .95, .85))
    return fn


head(m, FC, el=E, wide=1.12, high=1.02, snout=1.05, over=face(FC), tris=3200)
for q, F_, s_ in ((1, FS, '.L'), (-1, FS_R, '.R')):
    head(m, F_, 'hd' + s_, 'jw' + s_, el=E, wide=1.0, high=.98, snout=.95, over=face(F_), tris=2500)
BH = horn((E['deep'], E['k1'], IV0, IV1, IV2), 7)
for q in (1, -1):                                                                             # all horns sweep back, like the bow wave of something fast
    m.add(curve_horn([FC(q * .16, -.12, .18), FC(q * .32, -.42, .46), FC(q * .48, -.92, .66), FC(q * .56, -1.55, .62), FC(q * .54, -2.02, .82)], .110, 14, 6).brush(BH), 'head')
    m.add(curve_horn([FC(q * .23, -.18, .00), FC(q * .46, -.50, .02), FC(q * .62, -.96, .06), FC(q * .66, -1.30, .20)], .070, 10, 5).brush(BH), 'head')
for F_, s_ in ((FS, '.L'), (FS_R, '.R')):
    for q in (1, -1):
        m.add(curve_horn([F_(q * .16, -.12, .18), F_(q * .30, -.48, .38), F_(q * .42, -.96, .42), F_(q * .46, -1.42, .62)], .084, 12, 6).brush(BH), 'hd' + s_)
# plates: a crest down each neck, the shoulders, a row down the back
KW = dict(el=E, cols=('#1c0818', '#401230', '#7a2448', '#b03a50'), bend=16, curl=26, n=10, sides=12)
for i, (k, L, W_) in enumerate(((9, .62, .40), (8, .74, .54), (7, .80, .56))):
    b = [NECK[-1], NECK[-2], NECK[-3]][i]; n = unit(A(0, 1, .35 + .2 * i))
    m.add(scute(SP[k] + n * SR[k][1] * .72, unit(A(0, .75, .75 - .35 * i)), n, L, W_, thick=.05, **KW), b)
for i in (1, 2, 3):
    for q, s_ in ((1, '.L'), (-1, '.R')):
        f = A(q, 1, 1); n = unit(np.array(NN[i], float)) * f
        m.add(scute(NP[i] * f + n * NR[i][1] * .72, unit(n + A(q * .15, .1, .5 - .25 * (3 - i))), n, .60, .40, thick=.045, **KW), f'side{i}' + s_ if i > 1 else 'side1' + s_)
for k, L, b in ((6, .95, 'chest'), (5, 1.0, 'hips'), (4, .86, 'hips'), (3, .62, TAIL[0])):
    m.add(scute(SP[k] + UP * SR[k][1] * .80, A(0, 1, .42), UP, L, .74 * L, thick=.06, **KW), b)
for q, s_ in ((1, '.L'), (-1, '.R')):
    m.add(scute(A(q * .62, -.34, 1.50), A(q * .45, .85, .45), A(q, 0, .35), 1.30, .66, thick=.07, **dict(KW, curl=8, base=.3)), 'chest')
    m.add(scute(A(q * .66, .86, 1.36), A(q * .40, 1, .30), A(q, 0, .4), 1.15, .56, thick=.07, **dict(KW, curl=8, base=.3)), 'hips')

# ---------------------------------------------------------------- stance and movement
FT = {k: {} for k in (*hind, *front_)}
m.stance({'neck1': (-5, 0, 2), 'neck2': (-7, 0, -5), 'neck3': (-3, 0, -6), 'neck4': (5, 0, -4), 'head': (4, 0, -4), 'jaw': (30, 0, 0),
          'side1.L': (7, 0, -6), 'side2.L': (13, 6, -12), 'side3.L': (12, 10, -8), 'side4.L': (2, 8, -8), 'hd.L': (-14, 0, -10), 'jw.L': (20, 0, 0),
          'side1.R': (-4, -6, -4), 'side2.R': (-10, -12, 14), 'side3.R': (4, -14, 16), 'side4.R': (14, -6, 14), 'hd.R': (12, 0, 14), TAIL[0]: (0, 0, 6), TAIL[1]: (0, 0, 10), TAIL[2]: (0, 0, 12), TAIL[3]: (4, 0, 12)})
SOFT = [dict(bones=TAIL, w=.36, gain=.7, amp=2.2, axis=(0, 0, 1), most=28)]
VC = ('#fff2b0', '#f0b83a', '#8e2f62')
JET = [[f'fx_{k}{i}' for i in range(6)] for k in 'clr']
for J in JET:
    for n in J:
        fx_drop(m, n, VC, .72, .14)
fx_ring(m, 'fx_ring', VC, 1.0); fx_ring(m, 'fx_ring2', VC, 1.0)
CR = [f'fx_k{i}' for i in range(9)]
for n in CR:
    fx_drop(m, n, VC, .95, .16)
C_ = lambda x, z=0, h=0, j=0: {'neck1': (x * .5, 0, z * .3), 'neck2': (x, 0, z * .3), 'neck3': (x, 0, z * .2), 'neck4': (x * .6, 0, z * .2), 'head': (h, 0, 0), 'jaw': (j, 0, 0)}
S_ = lambda s, x, y=0, z=0, h=0, j=0: {f'side1.{s}': (x * .5, y * .5, z * .5), f'side2.{s}': (x, y, z * .5), f'side3.{s}': (x, y * .5, 0), f'side4.{s}': (x * .6, 0, 0), f'hd.{s}': (h, 0, 0), f'jw.{s}': (j, 0, 0)}
mv = lambda name, L, K, feet=FT, **k: move(m, name, L, K, feet, SOFT, **k)
mv('idle', 90, merge({0: {}, 90: {}}, {30: S_('L', -3, -2, 5, 2, 4), 62: S_('L', 2, 2, -4)}, {24: S_('R', 3, 2, 6), 56: S_('R', -4, -2, -6, 0, 5)}, {45: {'hips': dict(loc=(0, 0, -.04)), 'chest': (-1.5, 0, 0), **C_(-2.4, 6, 0, 3)}}), loop=True, step=3)

ATT, HIT = 80, 36                                                                             # left, middle, right: one after the other they spit on the same place
T0 = A(0, -6.2, .35)
K = {0: {}, 12: {'hips': dict(loc=(0, .20, -.10), rot=(-4, 0, 0)), 'chest': (-5, 0, 0), **S_('L', -9, -4, 4, -6, 6), **C_(-3), **S_('R', -4)}, 20: {'hips': dict(loc=(0, .26, -.12), rot=(-5, 0, 0)), 'chest': (-6, 0, 0), **S_('L', -11, -5, 5, -8, 10), **C_(-9, 0, -6, 6), **S_('R', -7, 4, -3)},
     25: {'hips': dict(loc=(0, -.05, -.14), rot=(1, 0, 0)), 'chest': (0, 0, 0), **S_('L', 9, 4, -16, -8, 34), **C_(-11, 0, -8, 10), **S_('R', -10, 5, -4, -6, 6)}, 32: {'hips': dict(loc=(0, -.34, -.16), rot=(5, 0, 0)), 'chest': (4, 0, 0), **S_('L', 7, 4, -14, -8, 28), **C_(9, 0, -16, 34), **S_('R', -12, 5, -4, -8, 10)},
     39: {'hips': dict(loc=(0, -.36, -.16), rot=(5, 0, 0)), 'chest': (4, 0, 0), **S_('L', 4, 2, -8, -4, 14), **C_(7, 0, -14, 30), **S_('R', 9, -4, 16, -8, 34)}, 50: {'hips': dict(loc=(0, -.28, -.12), rot=(3, 0, 0)), 'chest': (2, 0, 0), **S_('L', 0), **C_(2, 0, -5, 8), **S_('R', 7, -3, 13, -7, 26)}, 62: {**S_('R', -2), **C_(-2)}, ATT: {}}
K = merge(K)
for J, f, b, fr_ in ((JET[1], 25, 'hd.L', FS), (JET[0], 31, 'head', FC), (JET[2], 38, 'hd.R', FS_R)):
    fly(K, J, f, at_pose(m, K[{25: 25, 31: 32, 38: 39}[f]], b, fr_(0, .98, -.06)), T0, 8, 1.3, .30, 1.15, .28, seed=f)
for i, n in enumerate(CR):                                                                    # a crown of drops where it lands
    a = 2 * pi * i / 9; v = A(cos(a), .85 * sin(a), 0); p = T0 * [1, 1, 0] + v * .55
    rot = (-62, 0, math.degrees(math.atan2(v[0], -v[1])))
    show(K, n, (HIT - 1, .2, off(p), rot), (HIT + 5, 1.0, off(p + v * .55 + UP * .75), rot), (HIT + 12, .95, off(p + v * .85 + UP * .55), (-10, 0, rot[2])), (HIT + 19, .05, off(p + v * 1.05), (30, 0, rot[2])))
show(K, 'fx_ring', (HIT, .5, off(T0 * [1, 1, 0] + UP * .03)), (HIT + 11, 2.3, off(T0 * [1, 1, 0] + UP * .03)), (HIT + 17, 2.5, off(T0 * [1, 1, 0] - UP * .05)))
show(K, 'fx_ring2', (HIT + 9, .5, off(T0 * [1, 1, 0] + UP * .04)), (HIT + 20, 1.9, off(T0 * [1, 1, 0] + UP * .04)), (HIT + 26, 2.1, off(T0 * [1, 1, 0] - UP * .05)))
mv('attack', ATT, K, hit=HIT)

DEF = 68                                                                                      # three hoods close to one wall, a ring of bog water stands up before them
g_ = {'hips': dict(loc=(0, .12, -.32), rot=(3, 0, 0)), 'chest': (3, 0, 0), **C_(3, 0, 6), **S_('L', 4, -9, -9, 4), **S_('R', 4, 9, 9, 4)}
K = merge({0: {}, 13: g_, 48: {**g_, 'hips': dict(loc=(0, .12, -.34), rot=(3, 0, 0))}, DEF: {}})
for i, n in enumerate([*CR, *JET[0], *JET[1]]):
    a = math.radians((i - 10) * 8.2); r = 2.75 + .14 * (i % 2); p = A(r * sin(a), .45 - r * cos(a), 0); f0 = 9 + abs(i - 10) // 2; s = 1.9 if n in CR else 2.3
    h_ = (s * .8, s * 1.7, s * .8)
    show(K, n, (f0, (.5, .1, .5), off(p), (86, 0, 0)), (f0 + 6, h_, off(p + UP * .5), (86, 0, 0)), (30 + i % 3, h_, off(p + UP * .72), (86, 0, 0)), (48, h_, off(p + UP * .5), (86, 0, 0)), (56, .05, off(p), (86, 0, 0)))
show(K, 'fx_ring', (10, 1.4, off((0, .3, .03))), (20, 2.95, off((0, .3, .03))), (48, 2.95, off((0, .3, .03))), (54, 3.1, off((0, .3, -.05))))
mv('defend', DEF, K, guard=(16, 48))

SUM = 75                                                                                      # it rises out of the bog: one hood, two hoods, the whole beast
dn = {**C_(4, 0, 8), **S_('L', 14, 10, 10, 10), **S_('R', 14, -10, -10, 10)}
K = merge({0: {'root': dict(loc=(0, 0, -4.7)), **dn}, 14: {'root': dict(loc=(0, 0, -2.9)), **S_('L', 14, 10, 10, 10), **S_('R', 14, -10, -10, 10), **C_(-4, 0, -4, 16)}, 27: {'root': dict(loc=(0, 0, -1.5)), **S_('L', -4, -2, 0, -4, 18), **S_('R', 10, -8, -8, 8), **C_(0)}, 38: {'root': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.12)), **S_('L', 0), **S_('R', -4, 2, 0, -4, 18), **C_(2)},
           50: {'hips': dict(loc=(0, .08, .04), rot=(-4, 0, 0)), 'chest': (-4, 0, 0), **C_(-6, 0, -8, 32), **S_('L', -6, -5, 6, -8, 30), **S_('R', -6, 5, -6, -8, 30)}, 60: {'hips': dict(loc=(0, .08, .03), rot=(-4, 0, 0)), 'chest': (-3, 0, 0), **C_(-5, 0, -7, 28), **S_('L', -5, -5, 6, -7, 26), **S_('R', -5, 5, -6, -7, 26)}, SUM: {}})
free = {k: {0: None, 32: None, 38: (0, 0, 0)} for k in FT}
show(K, 'fx_ring', (4, .5, off((0, 0, .03))), (18, 2.0, off((0, 0, .03))), (26, 2.2, off((0, 0, -.05))))
show(K, 'fx_ring2', (24, .7, off((0, .3, .03))), (40, 3.0, off((0, .3, .03))), (48, 3.2, off((0, .3, -.05))))
for i, n in enumerate(CR):
    a = 2 * pi * i / 9; v = A(cos(a), sin(a), 0); p = v * 1.5 + A(0, .2, 0); rot = (-62, 0, math.degrees(math.atan2(v[0], -v[1])))
    show(K, n, (26, .2, off(p), rot), (34, 1.1, off(p + v * .5 + UP * .8), rot), (42, 1.0, off(p + v * .8 + UP * .55), (-10, 0, rot[2])), (49, .05, off(p + v * 1.0), (30, 0, rot[2])))
mv('summon', SUM, K, free)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=-5, zoom=1.08), ao_tint='#3a1030')

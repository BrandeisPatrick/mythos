"""Cindermaw, Caldera Wyrm: the great fire dragon, the face of the deck. Broad like a mountain, wings raised in a V with rims of ember; over its back lie a few great
plates of obsidian with fire in the joints; the throat is a furnace whose glow shows between the belly plates. Its rider is Dravenna, their fusion Ashkarion."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = FIRE
m = Wyrm('cindermaw', 'Cindermaw, Caldera Wyrm', attribute='FIRE', type='Dragon', deck='Dragon', role='ace', range='ranged', level=8, atk=2900, defense=2300, accent='#ff6a1f',
         lore='It slept in the throat of a dead volcano until its heartbeat woke the mountain. Every breath it holds is an eruption waiting for a name.')
SP = np.array([(0, 4.55, .95), (0, 3.80, .58), (0, 3.00, .70), (0, 2.28, 1.10), (0, 1.60, 1.44), (0, .85, 1.58), (0, .08, 1.74), (0, -.52, 2.06), (0, -.88, 2.56), (0, -1.02, 3.04), (0, -1.34, 3.40)])
SR = np.array([(.05, .05), (.125, .12), (.21, .20), (.32, .31), (.52, .48), (.60, .55), (.70, .64), (.55, .54), (.40, .40), (.31, .32), (.27, .28)])
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', SP[4], SP[5], 'root'); m.bone('chest', SP[5], SP[6], 'hips')
NECK = m.chain('neck', SP[6:], 'chest')
TAIL = m.chain('tail', SP[4::-1], 'hips')
fr = Frame(A(0, -1.44, 3.50), 1.56, -12)
m.bone('head', SP[10], fr(0, .5, .1), NECK[-1]); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
HL = (A(.44, 1.52, 1.40), A(.88, 1.04, .94), A(.86, 1.62, .46), A(.90, 1.38, .13))
FL_ = (A(.52, .02, 1.56), A(.98, .34, .98), A(.94, -.08, .48), A(.98, -.26, .13))
hind, front_ = leg_bones(m, 'h', HL, 'hips'), leg_bones(m, 'f', FL_, 'chest')
W = dict(shoulder=A(.46, .30, 2.16), elbow=A(1.40, .78, 2.92), wrist=A(2.16, .30, 3.86), tips=[A(4.05, .72, 4.75), A(4.15, 1.62, 3.72), A(3.45, 2.42, 2.78)], trail=A(1.95, 2.55, 1.98), flank=A(.36, 1.85, 1.72), bow=(0, 0, .16))
wing_bones(m, W, 'chest')
m.mirror_bones()


def caldera(t, c):
    """Plates of obsidian on the back, a furnace in the throat."""
    k = (c.k == 0)
    w = 1.16 + t.noise(.55, 8, 1) * .16
    f = sm((w - c.aa) * c.r, -.012, .030) * k * sm(c.s, .015, .05)
    obsidian(t, f, E)
    heat = sm(c.s, .60, .74) * sm(c.s, .97, .88)                                             # the throat: every plate burns at its upper joint
    e = c.belly * pi; inside = t.soft((c.aa - e) * c.r - .015, .01) * k
    y = (c.v * .62 + .10 * cos((c.aa - pi) * 1.6)) % 1
    t.paint(t.ramp(y, [(0, '#fff0a8'), (.16, '#ffb52e'), (.45, '#f2701e'), (1, '#f58a34')]), inside * heat * sm(y, 1.05, .45) * sm(c.s, .990, .975))
    sign(t, (.72, -.14, 1.70), (1, -.06, .26), size=.46, col=GOLD1, edge=E['deep'])


ft = dict(r=.158, L=.33, claw_l=.30, spread=28, back=False, cl=('#1a0e18', '#6a3a34', IV1))
beast(m, SP, SR, [*TAIL[::-1], 'hips', 'chest', *NECK],
      [dict(name='h', pts=HL, r=[(.40, .46), (.38, .45), (.27, .30), (.235, .26), (.180, .18), (.175, .175)], foot=ft, n=(1, -.2, .3), scales=11),
       dict(name='f', pts=FL_, r=[(.38, .42), (.37, .40), (.27, .28), (.24, .245), (.185, .185), (.18, .18)], foot=ft, n=(1, -.2, .3), scales=11)],
      lambda sk: hide(sk, E, glove=(OBS[0], .50), over=caldera, belly=('#8a3a30', '#f0b878', '#ffe2ac'), keep=.62), scales=18, belly=.71, tris=16500, voxel=.044, sides=30,
      extra=[ball((.34, .42, .38), 16, 10).move(q * .48, .10, 1.72) for q in (1, -1)])
wing(m, W, wing_skin(('#6a0f20', C2, '#e2502a'), hem=GOLD1, over=ember_wing(), veins=6), E, r=.088, bone_paint=horn((OBS[1], OBS[1], '#7a2a2a'), .001), scallop=.20, sag=.12)


def face(t, x, f, z):
    """Obsidian from the brow to the nostrils, one burning line on each side of it."""
    ax = np.abs(x); k = (t.n @ fr.z > .02) * sm(t.n @ fr.f, -.75, -.5)
    w = np.interp(f, [-.35, -.10, .20, .50, .80, .98], [.10, .19, .150, .105, .085, .05]) * 1.1
    e = w - ax
    t.paint(t.ramp(t.n @ fr.z, [(.1, OBS[0]), (1, OBS[2])]), sm(e, .0, .010) * k).raise_(.010, sm(e, .0, .012) * k)
    t.paint(t.ramp(np.abs(e), [(0, '#ffe28a'), (.018, '#f2701e')]), sm(np.abs(e), .018, .010) * k * sm(f, -.30, -.15) * sm(f, .93, .84))
    for q in (.05, .26):
        y = np.abs(f - q - ax * .9)
        t.paint('#f2701e', sm(y, .016, .008) * sm(e, .015, .03) * k * sm(ax, .02, .05))


head(m, fr, el=dict(E, k1='#ff7a1a'), wide=1.16, high=1.06, snout=1.14, over=face, brow=1.35, tris=5000)
BH = black_horn()
for q in (1, -1):
    m.add(curve_horn([fr(q * .17, -.10, .20), fr(q * .30, -.36, .42), fr(q * .44, -.78, .52), fr(q * .50, -1.18, .72)], .095 * fr.k, 14, 7).brush(BH), 'head')
    m.add(curve_horn([fr(q * .27, -.16, .05), fr(q * .44, -.38, .10), fr(q * .58, -.68, .10), fr(q * .62, -.94, .22)], .064 * fr.k, 12, 6).brush(BH), 'head')
    m.add(curve_horn([fr(q * .22, -.10, -.14), fr(q * .36, -.30, -.22), fr(q * .44, -.54, -.22)], .046 * fr.k, 10, 5).brush(BH), 'jaw')
d0 = unit(SP[0] - SP[1])                                                                      # the spade at the end of the tail


def spade(t):
    k = np.clip(t.z / 1.0, 0, 1); x = np.abs(t.x)
    t.paint(t.ramp(k, [(0, OBS[1]), (.5, OBS[0]), (1, OBS[1])])).paint('#f58a28', sm(np.abs(x - .30 * np.sin(pi * np.clip(k * .9 + .08, 0, 1))), .030, .016) * sm(k, .97, .85)).paint('#ffb52e', sm(x, .022, .012) * sm(k, .1, .2) * sm(k, .85, .7))


m.add(petal(SP[0] - d0 * .16, d0, UP, 1.00, .72, -10, bud(13, .92, .16, .34), .085, .10, 14, 0, .03).use('bone').surface('smooth').tile('bone', plain=True).brush(spade), TAIL[-1])

# ---------------------------------------------------------------- stance and movement
FT = {k: {} for k in (*hind, *front_)}
base = {'neck1': (0, 0, 4), 'neck2': (2, 0, 5), 'neck3': (3, 0, 5), 'head': (5, 0, 4), 'jaw': (9, 0, 0), **both('warm', 0, -20, -4), **both('whand', 0, -6, 0), **{b: (0, 0, -7) for b in TAIL}}
m.stance({b: v['rot'] if isinstance(v, dict) and set(v) == {'rot'} else v for b, v in base.items()})
SOFT = [dict(bones=TAIL, w=.32, gain=.8, amp=2.2, axis=(0, 0, 1), most=28)]
wings = lambda a, f=0, h=0, s=0: merge({0: both('warm', 0, a, s)}, {0: both('wfore', 0, f, 0)}, {0: both('whand', 0, h, 0)}, {0: {k: v for i in (1, 2, 3) for k, v in both(f'wf{i}b', 0, a * .2, 0).items()}})[0]
neck = lambda x, z=0, hd=0: {**{b: (x * k, 0, z / 4) for b, k in zip(NECK, (.6, 1, 1, 1))}, 'head': (hd, 0, z / 4)}
FC = ('#fff0b0', '#ff9a2a', '#c8301c')
CR = [f'fx_k{i}' for i in range(13)]
for i, n in enumerate(CR):
    fx_flame(m, n, FC, 1.45, .30, seed=i)
fx_ring(m, 'fx_ring', FC, 1.0); fx_ring(m, 'fx_ring2', FC, 1.0)
mv = lambda name, L, K, feet=FT, **k: move(m, name, L, K, feet, SOFT, **k)
mv('idle', 90, merge({0: {}, 45: {'hips': dict(loc=(0, 0, -.05)), 'chest': (-2, 0, 0), 'jaw': (5, 0, 0), **neck(-2, 0, 3), **wings(-6, 4, 4)}, 90: {}}, wag(TAIL, {0: 0, 24: 1, 66: -1, 90: 0}, 4, 2, 0)), loop=True, step=3)


up_ = lambda K, n, p, f0, f1, s, z=0: stand_up(K, n, p, f0, f1, s)
# attack: it rears with its claws high, slams them down, and the floor tears open as far as the enemy, where the rock breaks out under him
ATT, HIT = 78, 38
OB = ('#241420', '#3a2230', '#5a3844')
VE = [f'fx_v{i}' for i in range(5)]                                                         # pieces that lie half over one another: the game moves them apart when the enemy stands farther away, and the crack stays closed
ZIG = np.array([(.10, -1.75, .03), (-.20, -2.30, .03), (.16, -2.90, .03), (-.14, -3.50, .03), (.20, -4.10, .03), (-.18, -4.70, .03), (.14, -5.30, .03), (0, -6.10, .03)])
for i, n in enumerate(VE):
    fx_vein(m, n, ZIG[i:i + 4 if i == 4 else i + 3] + A(0, 0, .004 * i), ('#ffc24a', '#ff7a1e', '#a81c0e'), .20)
SL = [f'fx_b{i}' for i in range(7)]
for i, n in enumerate(SL):
    fx_slab(m, n, FC, OB, 1.25, .95, .26, i)
BIG = [f'fx_t{i}' for i in range(5)]
for i, n in enumerate(BIG):
    fx_slab(m, n, FC, OB, 2.45 - .25 * (i % 3), .98, .34, 10 + i)
FA, FB = front_
rear = lambda k=0.: {'hips': dict(loc=(0, .62 + .06 * k, .16), rot=(-30 - 2 * k, 0, 0)), 'chest': (-13 - 2 * k, 0, 0), **neck(5, 0, 20 + 3 * k), **wings(-13 - 2 * k, -4, -4, 20), 'jaw': (4 + 6 * k, 0, 0), **{b: (8, 0, 0) for b in TAIL[:2]}}
SLAM = {'hips': dict(loc=(0, -.40, -.32), rot=(9, 0, 0)), 'chest': (10, 0, 0), **neck(6, 0, -14), **wings(4, 6, 6, 16), 'jaw': (0, 0, 0)}
ROAR = {'hips': dict(loc=(0, -.62, -.26), rot=(6, 0, 0)), 'chest': (6, 0, 0), **neck(9, 0, -38), **wings(-4, -2, -2, 12), 'jaw': (38, 0, 0)}
BACK = {'hips': dict(loc=(0, -.16, -.04), rot=(-3, 0, 0)), 'chest': (-3, 0, 0), **neck(-1, 0, -8), **wings(-7, -3, -3, 6), 'jaw': (22, 0, 0)}
K = merge({0: {}, 7: {'hips': dict(loc=(0, .06, -.24), rot=(3, 0, 0)), 'chest': (5, 0, 0), **neck(4, 0, 6), **wings(6, 3, 3), 'jaw': (-7, 0, 0)}, 19: rear(), 26: rear(1), 32: SLAM, HIT: ROAR, 43: ROAR, 52: BACK, 64: {'hips': dict(loc=(0, .02, -.08)), 'jaw': (0, 0, 0), **neck(1)}, ATT: {}})
paw = lambda x, d: {6 + d: (0, 0, 0), 19 + d: (x, -.42, 2.05, -38), 26: (x, -.56, 2.30, -46), 29: (x, -.86, 1.30, -26), 32: (x * .5, -.62, 0, 0), 56 + d: (x * .5, -.62, 0, 0), 60 + d: (0, -.30, .22, 10), 65 + d: (0, 0, 0)}
W0 = lambda s: (s, s, s)
for i, n in enumerate(VE):                                                                    # the crack runs: each piece is drawn open where the last one ends
    f = 32 + i; show(K, n, (f, (.5, .04, 1)), (f + 2, 1), (52 + i, 1), (63 + i, (.12, 1, 1)))
SIDE = [(-.62, -2.15, .52, 20), (.60, -2.75, .62, -16), (-.60, -3.35, .66, 14), (.66, -3.95, .74, -22), (-.66, -4.45, .82, 18), (.64, -5.0, .86, -12), (-.62, -5.45, .92, 26)]
for i, (n, (x, y, s, z)) in enumerate(zip(SL, SIDE)):                                         # plates of the floor tilt up on either side of it
    f = 32 + i; q = 1 if x > 0 else -1; T = lambda t, d=0.: (off((x, y, -.06 - d)), (-10, q * t, z + 90 * q))
    show(K, n, (f, W0(.55 * s), *T(4, .8 * s)), (f + 3, W0(s), *T(34)), (f + 5, W0(s), *T(27)), (54 + i, W0(s), *T(29, .10 * s)), (66 + i // 2, W0(s), *T(36, 1.45 * s)))
T0 = A(0, -6.3, 0)
for i, n in enumerate(BIG):                                                                   # and under the enemy it breaks out: five great ones that lean away from the middle
    a = math.radians((90, 18, 162, -54, -126)[i]); d = A(cos(a), sin(a), 0); f = HIT - 2 + (i > 0) + i // 3; r = .66 if i else .52
    yaw = math.degrees(a) + 90; rot = lambda t: (0, 0, yaw) if t == 0 else tuple(math.degrees(e) for e in (Quaternion(Vector(np.cross(UP, d)), math.radians(t)) @ Quaternion((0, 0, 1), math.radians(yaw))).to_euler('XYZ'))
    p = lambda h, o=0.: off(T0 + d * (r + o) + UP * h)
    show(K, n, (f, .8, p(-2.6), rot(2)), (f + 2, 1.0, p(-.5), rot(7)), (f + 4, 1.0, p(.12, .06), rot(11)), (f + 7, 1.0, p(-.04, .07), rot(12)), (55 + i, 1.0, p(-.22, .08), rot(13)), (67 + i, .96, p(-2.7, .08), rot(14)))
for i, n in enumerate(CR[:4]):                                                                # the fire that pushes them up stands between them
    a = 2 * pi * i / 3; stand_up(K, n, T0 + (A(cos(a), sin(a), 0) * .38 if i < 3 else 0), HIT - 1 + i % 2, HIT + 11 + i, 1.15 if i < 3 else 1.75)
mv('attack', ATT, K, {FA: paw(.22, 0), FB: paw(-.22, 1), hind[0]: {}, hind[1]: {}}, hit=HIT, step=1)

DEF = 68
g_ = {'hips': dict(loc=(0, .14, -.40), rot=(4, 0, 0)), 'chest': (5, 0, 0), **neck(3, 0, 6), **wings(52, 14, 16, -36), 'jaw': (-7, 0, 0)}
K = merge({0: {}, 14: g_, 48: {**g_, 'hips': dict(loc=(0, .14, -.42), rot=(4, 0, 0))}, DEF: {}})
for i, n in enumerate(CR):
    a = math.radians((i - 6) * 13); p = (3.4 * sin(a), .55 - 3.4 * cos(a), 0)
    up_(K, n, p, 9 + abs(i - 6), 48, 1.35 + .2 * (i % 2), 0)
show(K, 'fx_ring', (10, 1.6, off((0, .4, .03))), (20, 3.5, off((0, .4, .03))), (48, 3.5, off((0, .4, .03))), (54, 3.7, off((0, .4, -.05))))
mv('defend', DEF, K, guard=(17, 48))

SUM = 75                                                                                      # it climbs out of a ring of fire, shakes the wings open and roars
dn = {**wings(56, 16, 20, -30), **neck(4, 0, 10)}
K = merge({0: {'root': dict(loc=(0, .3, -4.6)), **dn}, 14: {'root': dict(loc=(0, .2, -2.6)), **dn}, 27: {'root': dict(loc=(0, .1, -.9), rot=(-6, 0, 0)), **wings(34, 10, 12, -20), **neck(-3, 0, 0)}, 36: {'root': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.22)), **wings(26, 8, 8), **neck(3)},
           49: {'hips': dict(loc=(0, .10, .05), rot=(-6, 0, 0)), 'chest': (-7, 0, 0), **neck(-7, 0, -14), 'jaw': (30, 0, 0), **wings(-10, -6, -6, 6)}, 60: {'hips': dict(loc=(0, .10, .04), rot=(-6, 0, 0)), 'chest': (-6, 0, 0), **neck(-6, 0, -12), 'jaw': (26, 0, 0), **wings(-8, -5, -5, 6)}, SUM: {}})
free = {k: {0: None, 30: None, 36: (0, 0, 0)} for k in FT}
show(K, 'fx_ring', (3, .6, off((0, .5, .03))), (18, 2.6, off((0, .5, .03))), (26, 2.8, off((0, .5, -.05))))
show(K, 'fx_ring2', (35, .9, off((0, .5, .03))), (47, 3.4, off((0, .5, .03))), (53, 3.6, off((0, .5, -.05))))
for i, n in enumerate(CR):
    a = 2 * pi * i / 13 + .2; up_(K, n, A(2.35 * cos(a), .5 + 2.2 * sin(a), 0), 6 + i, 44 + i % 3, 1.15, 0)
mv('summon', SUM, K, free)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=51, yaw=30, pitch=7, zoom=1.08, shift=(0, -.02)), ao_tint='#3a1020')

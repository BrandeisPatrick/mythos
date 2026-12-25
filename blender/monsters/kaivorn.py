"""Kaivorn, Spear of the Ninth Cloud: the warrior who wears Shenlao. Its antlers and jade brow on the casque, its mane down his back, rolled clouds on the
coat, and a long spear that carries a small storm pearl under the blade."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = dict(STORM, eye='#ffe14d')
m = Knight('kaivorn', 'Kaivorn, Spear of the Ninth Cloud', H=2.6, build='m', deck='Dragon', role='medium', attribute='WIND', type='Warrior', level=5, atk=2200, defense=1700, accent='#ffe14d', range='melee', reach=3.6,
           lore='He climbed eight clouds to ask the dragon for rain. On the ninth it told him that the rain was his, and had been following him up the stairs.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=150, right=150)
armour(m, E, trim=GOLD1, shoulders=.50)
RED_, JAD = (C0, C2, '#f0603a', '#ffc070'), (E['k0'], E['k1'], E['k2'], E['k3'])
F = dragon_helm(m, E, [([(.17, .00, .48), (.27, .16, .80), (.32, .42, 1.14), (.56, .62, 1.44), (.62, .92, 1.62)], .100), ([(.31, .30, .92), (.40, .20, 1.16), (.42, .26, 1.40)], .068), ([(.42, .50, 1.26), (.68, .58, 1.36), (.88, .74, 1.38)], .062)],
                eye='#ffe14d', hornpaint=horn((IV0, IV1, IV2, IV2), 6), long=1.06)
hc = lambda x, y, z: m.HC + A(x, y, z) * U
MANE = m.chain('mane', [hc(0, .36, .22), hc(0, .86, -.30), hc(0, 1.02, -1.05), hc(0, 1.06, -1.90), hc(0, 1.12, -2.80)], 'head')
m.soft.append(dict(bones=MANE, w=.40, gain=.9, amp=2.4, phase=1, most=45))
for a, L, Wd, cs in ((0, 3.3, .62, RED_), (36, 2.7, .50, JAD), (-36, 2.7, .50, JAD), (68, 2.1, .50, RED_), (-68, 2.1, .50, RED_)):
    t_ = math.radians(a)
    o = hc(.40 * sin(t_), .20 + .16 * cos(t_), .26 - .10 * abs(sin(t_)))
    d = unit(A(.62 * sin(t_), .95, .42)); n = unit(A(.55 * sin(t_), .30, 1))
    g = lock_(o, d, n, L * U, Wd * U, cs, 112, 30, .85)
    g.w = ('map', {('head' if b == 'x' else b): w for b, w in chain_w(g, MANE, m).items()}, 0)
    m.add(g)


def clouds(t, v, q):
    """One row of rolled clouds above the hem."""
    a = np.arctan2(t.wx, -(t.wy - P['hips'][1])); u = (a / (2 * pi) * 9) % 1 - .5; w = (v - 1.12)
    x = u * .72; rad = np.hypot(x, w); th = np.arctan2(w, x) / (2 * pi) % 1
    d = np.abs((rad / .115 - th + .5) % 1 - .5) * .115
    ln = sm(d, .034, .020) * sm(rad, .235, .215)
    ln = np.maximum(ln, sm(np.abs(w - .225 + .10 * np.abs(u)), .026, .014))
    t.paint(E['k2'], ln).raise_(.006, ln)


scale_kilt(m, E, length=1.75, flare=.50, gap=.9, over=clouds, trim=GOLD1)
at = m.belt(101.0, .10, .06, E['k0'], trim=GOLD1, thick=.03)
m.jewel(at, .095, '#ffe27a', GOLD1, 0, 1.0, 'hips')

# ---------------------------------------------------------------- the spear
G, AX, PN = m.grip[-1]
FW = unit(np.cross(AX, PN))
bp = lambda a, f, s=0: G + (AX * a + FW * f + PN * s) * U


def sh(t):
    y = (t.z / (.9 * U)) % 1
    t.paint(t.ramp(y, [(0, E['k0']), (.5, E['k1']), (1, E['k0'])])).paint(GOLD1, t.soft(.07 - y, .01)).raise_(.006, y < .07)


m.add(tube([bp(-3.3, 0), bp(-1.2, 0), bp(1.2, 0), bp(3.4, 0)], .068 * U, 12, 5, sharp=180).use('bone').surface('smooth').brush(sh), 'hand.R')


def blade_(t):
    a = (t.w - G) @ AX / U; f = np.abs((t.w - G) @ FW / U); k = sm(a, 3.9, 5.6)
    t.paint(t.ramp(k, [(0, '#c8d8d0'), (.6, '#eef8f0'), (1, '#ffffff')])).shade(.5, sm(f, .022, .010), E['k0']).paint(E['k1'], sm(np.abs(f - .10 * (1 - k)), .022, .010) * sm(a, 5.0, 4.6))


q = np.linspace(0, 1, 13)
m.add(sweep(np.array([bp(3.78 + 1.75 * k, 0) for k in q]), PN, np.maximum((.07 + .20 * np.sin(pi * np.minimum(q * .75 + .10, 1)) ** 1.2) * (1 - q ** 5), .004) * U, .050 * U * (1 - .7 * q), 0, 12).use('metal').surface('smooth').brush(blade_), 'hand.R')
for s in (1, -1):                                                                            # two claws that hold the pearl, a tassel of mane below it
    m.add(tube([bp(3.22, s * .03), bp(3.36, s * .19), bp(3.60, s * .24), bp(3.86, s * .06)], [.050 * U, .056 * U, .046 * U, .012 * U], 10, 4, sharp=180).use('bone').surface('smooth').brush(horn((E['k0'], GOLD1, '#fff0c0'), .001)), 'hand.R')
m.add(ball(.145 * U, 18, 12).move(*bp(3.56, 0)).grad(E['k2'], '#fffbe0', 'z').use('glow:#ffe27a'), 'hand.R')
m.add(curve_horn([bp(-3.25, 0), bp(-3.6, 0), bp(-3.95, 0)], .075 * U, 10, 4).brush(horn((GOLD1, E['k1'], E['k2']), .001)), 'hand.R')

# ---------------------------------------------------------------- posture
SH = P['shoulder'][2] / U


def two(p, at, al, palm, g2=None, pole=(-.9, .6, -.5), pl=(.9, .4, -.7)):
    """Right hand at `at` (heads), spear along `al`; the left hand g2 heads further along it."""
    al = unit(al)
    h = A(*at) * U
    m.hold(p, -1, h, al, palm, pole)
    if g2 is not None:
        m.hold(p, 1, h + al * g2 * U, al, -np.asarray(palm, float), pl)
    return p


def ready(b=0.):
    """A deep lunge across the line between the two seats, the spear held level: from both of them he is seen in his full breadth."""
    p = m.fight(-1, 1.02 - .05 * b, 2.0, 58, 34)
    p['head'] = (-22, 0, -24); p['neck'] = (-14, 0, -14)
    return two(p, (-1.25, -1.55, SH - 2.42 + .04 * b), (-.80, -.58, .06 + .02 * b), (-.45, .55, .7), -1.75, (-.5, .3, -.9), (.9, .5, -.3))


READY = ready(); m.stance(READY)
IC = ('#fffbe0', '#ffe27a', E['k1']); CL = (E['k3'], E['k2'], E['k1'])
fx_bolt(m, 'fx_bolt', IC, 4.6, 2, .07)
fx_ring(m, 'fx_ring', CL, 1.0)
fx_arc(m, 'fx_cut', CL, 2.0, -60, 80, .34)
for i in range(5):
    fx_curl(m, f'fx_c{i}', CL, .50)
m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 74), loop=True, step=3)

ATT, HIT = 64, 30
D1 = two(m.fight(1, .30, 1.0, 58, 4, at=(0, .25)), (-1.15, .95, SH - .75), (.28, -.94, .12), (.9, .25, .2), 1.45)
D2 = two(m.fight(1, .55, 1.0, 66, 2, at=(0, .45)), (-1.20, 1.25, SH - .95), (.26, -.96, .14), (.9, .25, .2), 1.35)
TH = two(m.fight(1, .95, 1.25, 28, 20, at=(0, -1.25)), (-.35, -2.25, SH - 1.45), (.04, -.99, -.10), (.95, .05, .2), .85)
T2 = two(m.fight(1, .90, 1.25, 24, 18, at=(0, -1.20)), (-.30, -2.30, SH - 1.35), (.04, -.99, -.06), (.95, .05, .2), .85)
K = {}
TP = A(0, -4.3, 0)
show(K, 'fx_bolt', (HIT - 2, (1, 1, .08), off(TP + UP * 4.2)), (HIT + 1, 1, off(TP)), (HIT + 10, 1, off(TP)), (HIT + 15, (.05, .05, 1), off(TP)))
show(K, 'fx_ring', (HIT, .4, off(TP + UP * .03)), (HIT + 9, 1.7, off(TP + UP * .03)), (HIT + 14, 1.9, off(TP - UP * .05)))
for i in range(5):
    a = 2 * pi * i / 5 + .5; p_ = TP + A(cos(a), .8 * sin(a), 0) * .9
    show(K, f'fx_c{i}', (HIT + 1, .15, off(p_ + UP * .2), (0, -90, math.degrees(a))), (HIT + 9, 1, off(p_ + UP * .4), (0, 0, math.degrees(a))), (HIT + 17, .9, off(p_ + UP * .55), (0, 40, math.degrees(a))), (HIT + 23, .05, off(p_ + UP * .6), (0, 80, math.degrees(a))))
m.play('attack', ATT, {10: D1, 20: D2, 24: D2, HIT: TH, 42: T2, 52: two(m.fight(1, .30, 1.0, 40, 6, at=(0, -.35)), (-1.0, -.35, SH - 1.2), (.20, -.75, .62), (.95, .1, .1), 1.2)}, K, step=1, hit=HIT)

DEF = 64
def guard(b=0.):
    return two(m.fight(1, .70, 1.0, 36, 12), (-.80, -1.35, SH - 1.75 - .03 * b), (.97, -.05, .26), (0, -1, .1), 1.75, (-.9, .3, -.6))


K = {}
for i in range(5):                                                                           # a wall of cloud, two rows
    x, z = [(-.62, .55), (.62, .55), (0, 1.32), (-1.2, 1.25), (1.2, 1.25)][i]
    p_ = A(x, -1.55 + .2 * abs(x), z); s = 40 * (1 if i % 2 else -1); f0 = 8 + i
    show(K, f'fx_c{i}', (f0, .1, off(p_ - UP * .4), (0, s * 4, 0)), (f0 + 6, 1.18, off(p_)), (46, 1.18, off(p_), (0, -s, 0)), (53, .05, off(p_ + UP * .3), (0, -s * 3, 0)))
m.play('defend', DEF, {11: guard(), 46: guard(1)}, K, guard=(14, 46))

SUM = 66
FALL = two(m.fight(1, .5, .8, 20, 10), (-.95, -.75, SH - .35), (.15, -.35, -.92), (.9, -.2, 0), None)
PLANT = two(m.fight(1, .95, .9, 26, 22), (-.70, -1.55, SH - 2.35), (.05, -.10, 1), (.95, .2, 0), None)
for p in (FALL, PLANT):
    m.hold(p, 1, A(1.25, .10, SH - 1.9 - (.8 if p is PLANT else 0)) * U, (.2, -.9, .3), (-1, .2, 0), (.9, .6, .2))
SPIN = two(m.stand(-1, turn=10, wide=1.4, head=0), (-.95, -.95, SH + .55), (.55, -.10, .82), (.6, -.7, .2), None)
K = {0: {'root': dict(loc=(0, .8, 3.4))}, 8: {'root': dict(loc=(0, .3, 1.6))}, 14: {'root': dict(loc=(0, 0, 0))}}
show(K, 'fx_bolt', (6, (1, 1, .08), off((0, .6, 4.0))), (11, .9, off((0, .6, 0))), (18, .9, off((0, .6, 0))), (24, (.05, .05, .9), off((0, .6, 0))))
show(K, 'fx_ring', (14, .3, off((0, 0, .03))), (24, 1.7, off((0, 0, .03))), (30, 1.9, off((0, 0, -.05))))
for i in range(5):
    a = 2 * pi * i / 5; p_ = A(1.15 * cos(a), .2 + 1.0 * sin(a), .35)
    show(K, f'fx_c{i}', (14 + i, .1, off(p_), (0, 180, math.degrees(a) + 90)), (23 + i, .8, off(p_), (0, 0, math.degrees(a) + 90)), (38, .75, off(p_ + UP * .1), (0, -30, math.degrees(a) + 90)), (46, .05, off(p_ + UP * .25), (0, -90, math.degrees(a) + 90)))
m.play('summon', SUM, {0: FALL, 11: FALL, 15: PLANT, 28: PLANT, 44: SPIN, 50: SPIN, SUM: READY}, K, step=1)

slim(m)
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=31, yaw=48, pitch=5, zoom=1.12), ao_tint='#3a1030')

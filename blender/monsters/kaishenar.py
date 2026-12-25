"""Kaishenar, Coil of the Tenth Cloud: Kaivorn and Shenlao grown into one. Above the belt the armoured warrior with antlers and the long mane; below it no
legs but the coil of the storm dragon, which lies in a great ring, carries him and lifts its tail behind him. The pearl rides on his spear."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = dict(STORM, eye='#ffe14d')
m = Knight('kaishenar', 'Kaishenar, Coil of the Tenth Cloud', H=3.1, build='m', deck='Dragon', role='fusion', attribute='WIND', type='Dragon', level=8, atk=3100, defense=2500, accent='#ffe14d', range='ranged',
           lore='There is no tenth cloud, the old charts are clear about that. There is only something very long that turned round once, looked down, and decided to stay.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=60, right=150)
armour(m, E, trim=GOLD1, shoulders=.58, layers=3, legs=False, off_=.004)
RED_, JAD = (C0, C2, '#f0603a', '#ffc070'), (E['k0'], E['k1'], E['k2'], E['k3'])
dragon_helm(m, E, [([(.17, .00, .48), (.30, .16, .90), (.36, .46, 1.34), (.68, .70, 1.78), (.78, 1.06, 2.06)], .112), ([(.35, .34, 1.06), (.50, .20, 1.40), (.52, .28, 1.72)], .074), ([(.50, .58, 1.52), (.86, .66, 1.66), (1.14, .86, 1.66)], .068)],
            eye='#ffe14d', hornpaint=horn((IV0, IV1, IV2, IV2), 7), long=1.10)
hc = lambda x, y, z: m.HC + A(x, y, z) * U
MANE = m.chain('mane', [hc(0, .36, .22), hc(0, .86, -.30), hc(0, 1.02, -1.05), hc(0, 1.06, -1.90), hc(0, 1.12, -2.80)], 'head')
m.soft.append(dict(bones=MANE, w=.36, gain=.9, amp=2.4, phase=1, most=45))
for a, L, Wd, cs in ((0, 3.6, .70, RED_), (34, 3.1, .56, JAD), (-34, 3.1, .56, JAD), (66, 2.6, .58, RED_), (-66, 2.6, .58, RED_), (100, 1.8, .46, JAD), (-100, 1.8, .46, JAD)):
    t_ = math.radians(a)
    o = hc(.42 * sin(t_), .20 + .16 * cos(t_), .26 - .10 * abs(sin(t_)))
    d = unit(A(.66 * sin(t_), .95, .42)); n = unit(A(.55 * sin(t_), .30, 1))
    g = lock_(o, d, n, L * U, Wd * U, cs, 108, 30, .85)
    g.w = ('map', chain_w(g, MANE, m), 0)
    m.add(g)

# ---------------------------------------------------------------- the coil: from the belt down, once round, the tail rises behind
HZ, HY = P['hips'][2], P['hips'][1]
PT = np.array([(-2.35, 2.55, 2.55), (-2.55, 2.45, 1.75), (-2.20, 2.25, 1.02), (-1.35, 2.15, .52), (-.20, 2.20, .38), (1.00, 1.80, .40), (1.62, .85, .42), (1.35, -.25, .44), (.35, -.85, .46), (-.85, -.62, .48), (-1.36, .28, .50), (-.95, 1.10, .60), (-.10, 1.15, .86), (.16, .62, 1.10), (.05, .16, 1.32), (0, HY, HZ - .12)])
RT = np.array([.03, .10, .17, .24, .30, .35, .38, .40, .41, .41, .40, .39, .37, .345, .315, .27])
NT = np.array([(-.2, .9, .4), (-.4, .8, .3), (-.2, .3, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, .2, 1), (.1, .6, .8), (0, .9, .5), (0, 1, .15)])
COIL = m.chain('coil', PT[::-1][:], 'root')                                                 # coil1 is under the belt, the last one is the tip of the tail
AX_L = Axis(PT, RT, n=NT, res=9).L


def keel(t, c):
    curls(t, c, E['k2'], AX_L, at=1.18, every=1.32, size=.33, width=.044, deep=E['deep'], from_=.12, to=.86)
    y = (c.v * .33) % 1
    w = (.52 * (1 - y) ** .8 + .10) * sm(c.s, .0, .06) * sm(c.s, 1.0, .95)
    e = (w - c.aa) * c.r; k = c.k == 0
    t.shade(.8, t.band(e, .0, .034, .006) * k, INK)
    p_ = t.soft(e - .010, .006) * k
    t.paint(t.ramp(y, [(0, E['k0']), (.35, E['k1']), (1, E['k2'])]), p_).raise_(.018, p_ * y).light(.5, sm(c.aa, .10, .03) * p_)


NAMES = COIL[::-1]
g, ax = serpent(m, PT, RT, NT, NAMES, list(range(16)), lambda sk: hide(sk, E, over=keel), scales=17, sides=26)
d0 = unit(PT[0] - PT[1]); sd = unit(np.cross(d0, A(0, 1, 0)))
for a, L, cs in ((-1, .72, JAD), (1, .72, JAD), (-2, .52, RED_), (2, .52, RED_), (0, 1.05, RED_)):
    m.add(lock_(PT[0] - d0 * .12, unit(d0 + sd * a * .36), np.cross(sd, d0), L, .30, cs, -10, 30), COIL[-1])


def clouds(t, v, q):
    a = np.arctan2(t.wx, -(t.wy - P['hips'][1])); u = (a / (2 * pi) * 9) % 1 - .5; w = (v - .92)
    x = u * .72; rad = np.hypot(x, w); th = np.arctan2(w, x) / (2 * pi) % 1
    d = np.abs((rad / .115 - th + .5) % 1 - .5) * .115
    ln = np.maximum(sm(d, .034, .020) * sm(rad, .235, .215), sm(np.abs(w - .225 + .10 * np.abs(u)), .026, .014))
    t.paint(E['k2'], ln).raise_(.006, ln)


scale_kilt(m, E, length=1.50, flare=.66, gap=0, over=clouds, trim=GOLD1, off=.10, seg=80, pleats=8)
m._sk = []
at = m.belt(101.0, .12, .08, E['k0'], trim=GOLD1, thick=.03)
m.jewel(at, .12, '#ffe27a', GOLD1, 0, 1.0, 'hips')

# ---------------------------------------------------------------- the spear, larger, with a crown of two horns and the pearl of the dragon
G, AX, PN = m.grip[-1]
FW = unit(np.cross(AX, PN))
bp = lambda a, f, s=0: G + (AX * a + FW * f + PN * s) * U


def sh(t):
    y = (t.z / (.9 * U)) % 1
    t.paint(t.ramp(y, [(0, E['k0']), (.5, E['k1']), (1, E['k0'])])).paint(GOLD1, t.soft(.07 - y, .01)).raise_(.006, y < .07)


m.add(tube([bp(-3.0, 0), bp(-1.0, 0), bp(1.2, 0), bp(3.2, 0)], .074 * U, 12, 5, sharp=180).use('bone').surface('smooth').brush(sh), 'hand.R')


def blade_(t):
    a = (t.w - G) @ AX / U; f = np.abs((t.w - G) @ FW / U); k = sm(a, 4.0, 6.2)
    t.paint(t.ramp(k, [(0, '#c8d8d0'), (.6, '#eef8f0'), (1, '#ffffff')])).shade(.5, sm(f, .026, .012), E['k0']).paint(E['k1'], sm(np.abs(f - .13 * (1 - k)), .026, .012) * sm(a, 5.4, 5.0))


q = np.linspace(0, 1, 13)
m.add(sweep(np.array([bp(3.95 + 2.1 * k, 0) for k in q]), PN, np.maximum((.09 + .26 * np.sin(pi * np.minimum(q * .75 + .10, 1)) ** 1.2) * (1 - q ** 5), .004) * U, .060 * U * (1 - .7 * q), 0, 12).use('metal').surface('smooth').brush(blade_), 'hand.R')
for s in (1, -1):
    m.add(tube([bp(3.10, s * .03), bp(3.28, s * .30), bp(3.70, s * .42), bp(4.10, s * .30), bp(4.40, s * .52)], [.060 * U, .075 * U, .066 * U, .046 * U, .008 * U], 11, 5, sharp=180).use('bone').surface('smooth').brush(horn(('#d8861e', GOLD1, '#fff0c0'), .001)), 'hand.R')
m.add(ball(.245 * U, 22, 14).move(*bp(3.62, 0)).grad(E['k2'], '#fffbe0', 'z').use('glow:#ffe27a'), 'hand.R')
m.add(curve_horn([bp(-2.95, 0), bp(-3.35, 0), bp(-3.8, 0)], .085 * U, 10, 4).brush(horn((GOLD1, E['k1'], E['k2']), .001)), 'hand.R')

# ---------------------------------------------------------------- posture: hips ride on the coil, the first bones of the coil follow them
def pose(hips=(0, 0, 0), rot=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), at=(-1.25, -.65, -.95), al=(.05, -.05, 1), palm=(1, .2, 0), left=None, g2=None, pole=(-.9, .6, -.5)):
    p = {'hips': dict(loc=tuple(np.array(hips, float)), rot=rot), 'spine': spine, 'chest': chest, 'neck': neck, 'head': head}
    for q, n in ((1, '.L'), (-1, '.R')):
        m.place(p, 'leg' + n, A(q * .15, HY, .3), (q * .2, -1, 0), 0)
    D = np.array(m._D(p, 'chest') @ Vector(P['shoulder'] * [0, 1, 1])); al = unit(al); h = D + A(*at) * U
    m.hold(p, -1, h, al, palm, pole)
    if g2 is not None:
        m.hold(p, 1, h + al * g2 * U, al, -np.asarray(palm, float), (.9, .4, -.7))
    else:
        l_ = left or ((1.55, -.95, -1.05), (.2, -.4, .9), (-.2, -.9, .3))
        m.hold(p, 1, D + A(*l_[0]) * U, l_[1], l_[2], (.9, .5, -.6))
    p['shout'] = dict(scale=.001)
    return p


READY = pose(spine=(-2, 0, 4), chest=(-2, 0, 8), head=(3, 0, -8))
m.stance(READY)


def ride(L, amp=2.6, loop=False):
    """The coil: its top end stays under the belt wherever the hips go; a slow wave runs down to the tail."""
    top = [Vector(m.bones[b][0]) for b in COIL[:5]]

    def run(a, f):
        e = 1 if loop else math.sin(pi * f / L) ** .5
        for i, b in enumerate(COIL[3:], 3):
            ph = 2 * pi * (f / L if loop else f / 60) - .62 * i
            q = a.P.get(b, [Quaternion(), None, None])[0]
            k = amp * min(1, .25 + i / 9)
            a._set(b, q @ quat((k * .25 * math.sin(ph + 1) * e * (i > 9), 0, k * math.sin(ph) * e * (1 if i > 9 else .35))))
        # the upper bones are laid between the coil and the hips
        H1 = a.at('hips', top[0]) - top[0]
        rt = a.P.get('root', [Quaternion(), Vector((0, 0, 0)), None])
        Rm = a.d('root')
        base = Rm @ top[0]
        dv = a.at('hips', top[0]) - base
        for i, b in enumerate(COIL[:3]):
            w = (1, .55, .2)[i]
            a.put(b, Rm @ top[i] + dv * w, a.d('hips').to_quaternion().slerp(Rm.to_quaternion(), 1 - w) if i < 2 else None)
        a.put(COIL[3], Rm @ Vector(m.bones[COIL[3]][0]))
    return run


IC = ('#fffbe0', '#ffe27a', E['k1']); CL = (E['k3'], E['k2'], E['k1'])
for i, (h, s, w) in enumerate(((5.6, 2, .095), (4.8, 7, .065), (4.8, 9, .065), (4.2, 11, .055))):
    fx_bolt(m, f'fx_bolt{i}', IC, h, s, w)
fx_ring(m, 'fx_ring', CL, 1.0); fx_ring(m, 'fx_ring2', CL, 1.0)
for i in range(8):
    fx_curl(m, f'fx_c{i}', CL, .70)
m.play('idle', 90, {0: READY, 45: pose(hips=(0, 0, .05), spine=(-3, 0, 4), chest=(-4, 0, 8), head=(4, 0, -7), at=(-1.25, -.65, -.92))}, m.blink({}, 30, 74), ride(90, loop=True), loop=True, step=3)

ATT, HIT = 74, 38
UPP = pose(hips=(0, .10, .22), rot=(-8, 0, 0), spine=(-5, 0, -8), chest=(-8, 0, -14), neck=(-2, 0, 8), head=(-4, 0, 10), at=(-.85, -.20, 1.45), al=(.10, .10, 1), palm=(.6, -.8, 0), left=((1.45, -.30, .55), (.2, -.2, 1), (0, -1, .3)))
UP2 = pose(hips=(0, .14, .30), rot=(-10, 0, 0), spine=(-6, 0, -10), chest=(-9, 0, -16), neck=(-3, 0, 9), head=(-5, 0, 12), at=(-.80, -.15, 1.60), al=(.10, .16, 1), palm=(.6, -.8, 0), left=((1.50, -.25, .80), (.2, -.2, 1), (0, -1, .3)))
DWN = pose(hips=(0, -.42, -.16), rot=(14, 0, 0), spine=(9, 0, 6), chest=(12, 0, 14), neck=(-8, 0, -8), head=(-14, 0, -10), at=(-.55, -1.95, -.30), al=(.10, -.96, .24), palm=(.7, .1, -.7), left=((1.60, .30, -.60), (.3, -.6, .5), (0, -.6, -.8)))
DW2 = pose(hips=(0, -.40, -.14), rot=(13, 0, 0), spine=(8, 0, 6), chest=(11, 0, 13), neck=(-8, 0, -8), head=(-13, 0, -9), at=(-.55, -1.92, -.26), al=(.10, -.95, .28), palm=(.7, .1, -.7), left=((1.62, .30, -.55), (.3, -.6, .5), (0, -.6, -.8)))
K = {}
T0 = A(0, -6.2, 0)
for i, (dx, dy, h) in enumerate(((0, 0, 1), (1.45, .55, .95), (-1.45, .45, .95), (.2, -1.1, .95))):
    f = HIT - 2 + 3 * i; p_ = T0 + A(dx, dy, 0)
    show(K, f'fx_bolt{i}', (f, (h, h, .08), off(p_ + UP * 4.8 * h)), (f + 3, h, off(p_)), (f + 12, h, off(p_)), (f + 17, (.05, .05, h), off(p_)))
show(K, 'fx_ring', (HIT, .5, off(T0 + UP * .03)), (HIT + 11, 2.6, off(T0 + UP * .03)), (HIT + 16, 2.8, off(T0 - UP * .05)))
for i in range(8):
    a = 2 * pi * i / 8 + .3; v = A(cos(a), .8 * sin(a), 0); p_ = T0 + v * 1.5
    show(K, f'fx_c{i}', (HIT + 1, .15, off(p_ + UP * .2), (0, -90, math.degrees(a))), (HIT + 10, 1, off(p_ + v * .4 + UP * .45), (0, 0, math.degrees(a))), (HIT + 20, .9, off(p_ + v * .6 + UP * .6), (0, 40, math.degrees(a))), (HIT + 26, .05, off(p_ + v * .6 + UP * .7), (0, 80, math.degrees(a))))
m.play('attack', ATT, {15: UPP, 28: UP2, HIT - 2: DWN, 52: DW2}, K, ride(ATT, 4), step=1, hit=HIT)

DEF = 68
G_ = pose(hips=(0, .16, -.26), rot=(6, 0, 0), spine=(6, 0, 0), chest=(6, 0, 0), neck=(-4, 0, 0), head=(-6, 0, 0), at=(-.95, -1.20, -.75), al=(.97, -.05, .24), palm=(0, -1, .1), g2=1.9)
K = {}
for i in range(8):
    x, z = [(-1.0, .72), (0, .70), (1.0, .72), (-1.75, 1.45), (-.62, 1.72), (.62, 1.72), (1.75, 1.45), (0, 2.72)][i]
    p_ = A(x, -2.05 + .28 * abs(x), z); s = 40 * (1 if i % 2 else -1); f0 = 8 + i
    show(K, f'fx_c{i}', (f0, .1, off(p_ - UP * .4), (0, s * 4, 0)), (f0 + 6, 1.15, off(p_)), (48, 1.15, off(p_), (0, -s, 0)), (55, .05, off(p_ + UP * .3), (0, -s * 3, 0)))
m.play('defend', DEF, {13: G_, 48: G_}, K, ride(DEF, 2.4), guard=(15, 48))

SUM = 74
FLY = pose(rot=(10, 0, 0), spine=(6, 0, 0), chest=(4, 0, 0), at=(-1.1, -.3, -.6), al=(.1, .5, .85))
SHOW = pose(hips=(0, .05, .16), rot=(-6, 0, 0), spine=(-5, 0, -4), chest=(-8, 0, -8), head=(4, 0, 8), at=(-1.15, -.30, 1.15), al=(-.12, -.05, 1), left=((1.70, -.35, .10), (.3, -.3, .9), (.2, -.9, .3)))
LAND = pose(hips=(0, .02, -.22), rot=(5, 0, 0), spine=(8, 0, 0), chest=(9, 0, 0), head=(-4, 0, 0), at=(-1.2, -.7, -.9))
K = {0: {'root': dict(loc=(0, 2.6, 5.2), rot=(22, 0, 40))}, 14: {'root': dict(loc=(.4, 1.2, 2.8), rot=(14, 0, 18))}, 27: {'root': dict(loc=(0, 0, 0), rot=(0, 0, 0))}}
show(K, 'fx_ring', (27, .6, off((0, .6, .03))), (39, 3.0, off((0, .6, .03))), (45, 3.2, off((0, .6, -.05))))
show(K, 'fx_bolt1', (44, (1, 1, .08), off((-1.9, .4, 4.4))), (47, 1, off((-1.9, .4, 0))), (55, 1, off((-1.9, .4, 0))), (60, (.05, .05, 1), off((-1.9, .4, 0))))
show(K, 'fx_bolt2', (46, (1, 1, .08), off((1.9, .5, 4.4))), (49, 1, off((1.9, .5, 0))), (57, 1, off((1.9, .5, 0))), (62, (.05, .05, 1), off((1.9, .5, 0))))
for i in range(8):
    a = 2 * pi * i / 8; p_ = A(2.3 * cos(a), .7 + 2.1 * sin(a), .5)
    show(K, f'fx_c{i}', (27 + i, .1, off(p_), (0, 180, math.degrees(a) + 90)), (36 + i, .85, off(p_), (0, 0, math.degrees(a) + 90)), (54, .8, off(p_ + UP * .1), (0, -30, math.degrees(a) + 90)), (62, .05, off(p_ + UP * .3), (0, -90, math.degrees(a) + 90)))
m.play('summon', SUM, {0: FLY, 20: FLY, 30: LAND, 46: SHOW, 58: SHOW, SUM: READY}, K, ride(SUM, 5), step=1)

slim(m)
if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=62, yaw=28, pitch=8, zoom=1.08, shift=(0, -.04)), ao_tint='#3a1030')

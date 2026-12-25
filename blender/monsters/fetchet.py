"""Fetchet, Who Buries Himself. A servant: a pup of clean bones with black velvet ears, a ruff, and its own thigh bone across its jaws."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Token('fetchet', 'Fetchet, Who Buries Himself', deck='Undead', role='token', attribute='EARTH', type='Beast', level=3, atk=1000, defense=600, accent=TEAL,
          range='melee', reach=3.4, lore='Throw the bone and it brings it back. Do not ask it whose bone it is. It still limps a little when it runs.')
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .30, .60), (0, .06, .62), 'root'); m.bone('chest', (0, .06, .62), (0, -.24, .68), 'hips')
m.bone('neck', (0, -.24, .68), (0, -.38, .86), 'chest'); m.bone('head', (0, -.38, .86), (0, -.62, .92), 'neck'); m.bone('jaw', (0, -.40, .82), (0, -.72, .74), 'head')
m.bone('stick', (0, -.70, .80), (0, -.70, .95), 'head')
m.bone('ear.L', (.15, -.36, 1.08), (.30, -.33, .84), 'head')
TA = [(0, .36, .66), (0, .50, .82), (0, .54, 1.02), (0, .46, 1.20)]
tail = m.chain('tail', TA, 'hips')
LEGS = {'fore': [(.135, -.19, .56), (.155, -.10, .33), (.165, -.20, .07)], 'hind': [(.125, .27, .56), (.155, .14, .33), (.165, .30, .07)]}
for n, ((a, b, c), par) in {'fore': (LEGS['fore'], 'chest'), 'hind': (LEGS['hind'], 'hips')}.items():
    m.bone(f'{n}1.L', a, b, par); m.bone(f'{n}2.L', b, c, f'{n}1.L'); m.bone(f'{n}3.L', c, A(*c) + A(0, -.10, -.04), f'{n}2.L')
m.mirror_bones()
for n in ('fore', 'hind'):
    for q, k in ((1, 'L'), (-1, 'R')):
        c = A(*LEGS[n][2]) * [q, 1, 1]
        m.leg(f'{n}.{k}', (f'{n}1.{k}', f'{n}2.{k}', f'{n}3.{k}'), c * [1, 1, 0], c, (0, 1 if n == 'fore' else -1, .1))
m.soft += [dict(bones=['ear.L'], w=.55, gain=1., amp=1, most=45), dict(bones=['ear.R'], w=.55, gain=1., amp=1, most=45), dict(bones=tail, w=.75, gain=.5, amp=6, cycles=3, lag=.5, axis=(0, 1, 0), most=25)]
iv = lambda t: bone(t, t.wz, .05, 1.15)


# the trunk: one barrel, its ribs painted with light between them
def trunk(t):
    iv(t)
    s = t.wy + .34 * (t.wz - .62) * -1.
    area = smoothstep(t.wy, -.30, -.26) * smoothstep(t.wy, .165, .13) * smoothstep(np.abs(t.wx) + .5 * (.70 - t.wz), .035, .06)
    k = (s + .5) / .082
    gap = t.soft(.0205 - np.abs(k - np.floor(k) - .5) * .082) * area
    t.shade(.45, t.soft(.032 - np.abs(k - np.floor(k) - .5) * .082, .008) * area, PLUM)
    t.paint(INK0, gap).paint(TEAL1, gap * smoothstep(t.wz, .75, .50) * .9).paint(TEAL2, gap * smoothstep(t.wz, .60, .47) * .8).raise_(-.010, gap)
    sign(t, -t.wx, (.275 - t.wy) * .8 + (t.wz - .70) * .6, .165, area=(t.n[:, 2] > .15) * (t.wy > .15), frame=INK2)
    v = (t.wy < .16) * (np.abs(t.wx) < .034) * (t.wz > .66)
    j = t.wy / .062
    t.shade(.5, v * t.soft(.007 - np.abs(j - np.floor(j) - .5) * .062), PLUM)


body = fuse([ball((.170, .235, .175), 28, 18).move(0, -.09, .625), tube([(0, -.20, .72), (0, .02, .755), (0, .20, .70), (0, .33, .64)], [.045, .042, .040, .045], 12, 4), ball((.125, .115, .095), 20, 12).move(0, .285, .615),
             tube([(0, .10, .66), (0, .24, .64)], [.085, .06], 12, 3)], .022, 5, 2000)
m.add(dens(body.paint('#ffffff').use('bone').brush(trunk), 1.3), bones=['hips', 'chest'], power=4)
for n, (a, b, c) in LEGS.items():
    m.add(longbone(a, b, .033, 1.5, 8, 2).brush(iv), f'{n}1.L', mirror=True)
    m.add(longbone(b, c, .024, 1.5, 8, 2).brush(iv), f'{n}2.L', mirror=True)
    c = A(*c)
    paw = [ball((.052, .062, .040), 12, 8).move(*(c * [1, 1, 0] + A(0, -.01, .045)))]
    for x in (-.034, 0, .034):
        paw.append(ball((.022, .040, .026), 8, 6).move(*(c * [1, 1, 0] + A(x, -.075 + abs(x) * .5, .027))))
    m.add(many([p.paint('#ffffff').use('bone') for p in paw]).brush(lambda t: (iv(t), t.light(.3, 1., BONE2))), f'{n}3.L', mirror=True)
tl = tube(TA, [.034, .032, .028, .014], 8, 5, sharp=180).paint('#ffffff').use('bone')
m.add(tl.brush(lambda t: (iv(t), t.shade(.55, t.stripes(t.z, .085, .20), PLUM), t.paint(TEAL1, t.soft(t.z - .55) * .0))), bones=tail, power=5)
m.add(tube([(0, -.22, .70), (0, -.30, .77), (0, -.37, .86)], [.052, .046, .048], 10, 3, sharp=180).use('bone').brush(lambda t: (iv(t), t.shade(.5, t.stripes(t.z, .055, .25), PLUM))), bones=['chest', 'neck', 'head'], power=4)
m.add(dens(ruff(.070, .255, .070, 13, 5, .0, .03).brush(ruff_(TEAL1)), 1.3).rot(38, 0, 0).move(0, -.292, .765), 'neck')

# the head: long muzzle, high round brow, sockets, half closed eyes
HC = A(0, -.46, .955)
E_ = (.98, .16)


def dog():
    a, e = np.linspace(-pi, pi, 40, endpoint=False), np.linspace(-1.5, 1.5, 21)
    out = []
    for el in e:
        x, y, z = sin(a) * cos(el), -cos(a) * cos(el), np.full(40, sin(el))
        P = np.stack([x * .178, y * np.where(y > 0, .185, .17), z * np.where(z > 0, .170, .135)], 1)
        ax = np.abs(np.arctan2(x, -y))
        d = np.hypot((ax - E_[0]) / .34, (el - E_[1]) / .40)
        P *= (1 - .25 * (1 - smoothstep(d, .5, 1.15)))[:, None] * (1 + .05 * np.exp(-((d - 1.25) / .2) ** 2))[:, None]
        mz = np.exp(-(ax / .62) ** 4) * np.exp(-((el + .28) / .42) ** 2)
        P[:, 1] -= .235 * mz; P[:, 0] *= 1 - .12 * mz; P[:, 2] -= .020 * mz
        out.append(P)
    return rings(out, True).paint('#ffffff').use('bone')


def dog_(t):
    q = np.stack([t.x / .178, t.y / .18, t.z / .16], 1)
    n = q / np.linalg.norm(q, axis=1, keepdims=True)
    ax, el = np.abs(np.arctan2(n[:, 0], -n[:, 1])), np.arcsin(np.clip(n[:, 2], -1, 1))
    t.paint(t.ramp(t.z, [(-.14, BONE1), (.0, BONE2), (.12, BONE3)])).shade(.5, t.hollow, PLUM)
    front_ = smoothstep(-t.y, .20, .26)
    d = np.hypot((ax - E_[0]) / .34, (el - E_[1]) / .40) + 3 * front_
    t.shade(.5, np.exp(-np.maximum(d - .9, 0) ** 2 / .06), PLUM).paint(INK0, t.soft((1 - d) * .06)).paint(TEAL0, np.exp(-(d / .55) ** 2) * .8)
    nose = np.hypot(np.abs(t.x) / .050, (t.z + .010) / .034)
    t.paint(INK0, t.soft((1 - nose) * .03) * (t.y < -.31))
    k = t.y / .036
    low = t.soft(-t.z - .078) * (t.y < -.16)
    t.paint(BONE3, low).paint(INK1, low * t.soft(.0042 - np.abs(k - np.floor(k) - .5) * .036)).paint(PLUM, t.soft(.005 - np.abs(t.z + .078)) * (t.y < -.14) * .8)
    t.shade(.4, t.soft(.005 - np.abs(t.x + .006 * np.sin(t.y * 60))) * (t.z > .05), PLUM)


m.add(dens(dog().brush(dog_), 1.6).move(*HC), 'head')
jw = tube([(0, -.36, .83), (0, -.52, .795), (0, -.72, .785)], [(.075, .024), (.082, .024), (.050, .018)], 12, 4, sharp=180).use('bone')
m.add(jw.brush(lambda t: (iv(t), t.paint(INK1, t.soft(.0045 - np.abs(t.wy / .036 - np.floor(t.wy / .036) - .5) * .036) * (t.n[:, 2] > -.2) * (t.wy < -.5)))), 'jaw')
for q in (1, -1):
    d = A(q * math.sin(E_[0]), -math.cos(E_[0]), .17)
    for e in eye(HC + d * A(.178, .17, .17) * .86, unit(A(q * .85, -.72, .15)), .058, .36, -4 * q):
        m.add(e, 'head')
ear = petal(A(.115, -.40, 1.085), unit(A(.75, .05, .30)), unit(A(-.1, -.1, 1)), .33, .155, 105, bud(10, .30, .5, .60), .020, .2, 12)


def velvet(t):
    cloth(t, .75, 1.15).light(.30, smoothstep(t.n[:, 2], .2, .9), INK4)
    t.paint(TEAL1, t.y > .05).shade(.3, t.hollow, VIOLET)


m.add(ear.paint('#ffffff').use('cloth').brush(velvet), bones=['head', 'ear.L'], power=4, mirror=True)
# the thigh bone in its jaws: the great shape of the outline
sb = longbone((-.40, -.68, .795), (.40, -.68, .835), .040, 1.7, 12, 3)
m.add(dens(sb.brush(lambda t: (t.paint(t.ramp(t.wz, [(.74, BONE1), (.80, BONE3)])), t.paint(TEAL, np.maximum(t.band(t.wx, .205, .034), t.band(t.wx, -.205, .034))), t.shade(.5, t.hollow, PLUM))), 1.2), 'stick')

effects(m, hit=(0, -3.2, .7), ward=(0, -1.05, 0), W=.90, H=1.30, big=.68, ribs=0, clods=6, pit=(.72, 1.25), wisps=1)

m.stance({'head': (3, 0, 0)})
R0 = (0, 0, 0, 0)
L = 90
m.move('idle', L, {0: {}, 26: {'head': (0, 0, 0)}, 31: {'head': (-2, 20, 6)}, 58: {'head': (-2, 20, 6)}, 64: {'head': (0, 0, 0)}, 45: {'chest': dict(loc=(0, 0, .010)), 'hips': dict(loc=(0, 0, -.008))}, L: {}}, loop=True)
legs = lambda f0, f1: {**{k: track(f0) for k in ('fore.L', 'fore.R')}, **{k: track(f1) for k in ('hind.L', 'hind.R')}}
H, L = 28, 66
fr = {0: R0, 11: R0, 15: (0, -.45, .34, -30), 22: (0, -1.8, .55, -40), H: (0, -2.10, .16, 10), 32: (0, -2.05, 0, 0), 41: (0, -2.05, 0, 0), 48: (0, -1.1, .30, -20), 57: R0, L: R0}
hr = {0: R0, 14: R0, 18: (0, -.7, .34, 40), 24: (0, -1.8, .46, 40), H: (0, -2.05, .16, 20), 32: (0, -2.05, 0, 0), 41: (0, -2.05, 0, 0), 48: (0, -1.0, .30, 30), 57: R0, L: R0}
K = {0: {}, 10: {'hips': dict(loc=(0, .10, -.06), rot=(-5, 0, 0)), 'chest': (10, 0, 0), 'head': (-10, 0, 0)}, 15: {'hips': dict(loc=(0, -.40, .30), rot=(-20, 0, 0)), 'chest': (0, 0, 0), 'head': (4, 0, -20)}, 22: {'hips': dict(loc=(0, -1.72, .58), rot=(0, 0, 0)), 'head': (0, 0, -46), 'neck': (0, 0, -20)},
     H: {'hips': dict(loc=(0, -2.10, .12), rot=(12, 0, 0)), 'head': (10, 0, 48), 'neck': (0, 0, 24)}, 33: {'hips': dict(loc=(0, -2.05, -.10), rot=(4, 0, 0)), 'head': (8, 0, 40), 'neck': (0, 0, 16)}, 41: {'hips': dict(loc=(0, -2.05, 0), rot=(0, 0, 0)), 'head': (0, 0, 0), 'neck': (0, 0, 0)},
     48: {'hips': dict(loc=(0, -1.05, .30), rot=(-6, 0, 0))}, 58: {'hips': dict(loc=(0, 0, -.05)), 'chest': (4, 0, 0)}, L: {}}
ring_(m, K, H, (0, -3.2, 0), .85, 14)
crumbs(m, K, H, (0, -3.1, .06), .6, .45)
m.move('attack', L, K, legs(fr, hr), hit=H)
G0, G1 = 12, 42
LOW = {'hips': dict(loc=(0, .06, -.10), rot=(0, 0, 0)), 'chest': (22, 0, 0), 'neck': (22, 0, 0), 'head': (4, 0, 0)}
K = {0: {}, G0: LOW, 26: LOW, 29: {**LOW, 'hips': dict(loc=(0, .13, -.12), rot=(0, 0, 0)), 'head': (10, 0, 0)}, 36: LOW, G1: LOW, 50: {'head': (-6, 0, 0)}, 58: {}}
window_(m, K, G0, G1, 26)
m.move('defend', 58, K, guard=(G0, G1))
S = 64
rise = {0: (0, 0, -1.6, 0), 7: (0, 0, -1.55, 0)}
fr = {**rise, 17: (0, -.05, .30, -40), 23: R0, S: R0}
hr = {**rise, 20: (0, 0, .28, 30), 28: R0, S: R0}
K = {0: {'hips': dict(loc=(0, 0, -1.6), rot=(-14, 0, 0))}, 7: {'hips': dict(loc=(0, 0, -1.55), rot=(-14, 0, 0))}, 18: {'hips': dict(loc=(0, 0, .34), rot=(-16, 0, 0)), 'chest': (-4, 0, 0)}, 25: {'hips': dict(loc=(0, 0, .02), rot=(6, 0, 0)), 'chest': (0, 0, 0)}, 29: {'hips': dict(loc=(0, 0, -.06), rot=(0, 0, 0))}, 33: {'hips': dict(loc=(0, 0, 0), rot=(0, 0, 0))}, S: {}}
for i, f in enumerate(range(35, 54, 2)):                                   # it shakes the earth out of its ribs, from the nose to the tail
    w = lambda c: 1 if abs(f - c) < 5 else .35 if abs(f - c) < 8 else 0
    s = (-1) ** i
    K.setdefault(f, {}).update({'head': (0, 26 * s * w(39), 8 * s * w(39)), 'chest': (0, 15 * s * w(43), 0), 'hips': dict(loc=(0, 0, 0), rot=(0, 12 * s * w(47), 0))})
K.setdefault(56, {}).update({'head': (0, 0, 0), 'chest': (0, 0, 0), 'hips': dict(loc=(0, 0, 0), rot=(0, 0, 0))})
open_grave(m, K, 1, 32)
crumbs(m, K, 12, (0, 0, .05), .7, .5)
m.move('summon', S, K, legs(fr, hr))
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=45, yaw=28, pitch=8, zoom=1.05), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)

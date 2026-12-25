"""Ribbin, Bird of the Empty Cage. A servant: a rib cage that keeps a small light, with a bird's skull, two wings of black paper and very thin legs."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Token('ribbin', 'Ribbin, Bird of the Empty Cage', deck='Undead', role='token', attribute='WIND', type='Zombie', level=2, atk=700, defense=400, accent=TEAL,
          range='melee', reach=3.3, lore='It was once kept in a cage. Now it is one, and it is rather strict about what it lets out.')
C = A(0, .04, .60)
AX = unit(A(0, .42, -1))                                                    # the spine leans: neck in front and above, tail behind
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', C + A(0, .12, -.10), C + A(0, -.05, .20), 'root')
m.bone('neck', C + A(0, -.10, .24), C + A(0, -.22, .38), 'body')
m.bone('head', C + A(0, -.22, .38), C + A(0, -.30, .56), 'neck')
m.bone('jaw', C + A(0, -.28, .40), C + A(0, -.55, .36), 'head')
m.bone('heart', C + A(0, .02, -.02), C + A(0, .02, .16), 'body')
m.bone('tail', C + A(0, .17, -.16), C + A(0, .55, -.10), 'body')
W0, W1, W2 = C + A(.15, .0, .17), C + A(.45, .04, .40), C + A(.74, .18, .74)
m.bone('wing1.L', W0, W1, 'body'); m.bone('wing2.L', W1, W2, 'wing1.L')
m.bone('thigh.L', (.10, .10, .44), (.12, -.02, .24), 'body'); m.bone('shin.L', (.12, -.02, .24), (.13, .04, .035), 'thigh.L'); m.bone('foot.L', (.13, .04, .035), (.13, -.10, .02), 'shin.L')
m.mirror_bones()
for q in 'LR':
    m.leg('leg.' + q, (f'thigh.{q}', f'shin.{q}', f'foot.{q}'), (.13 if q == 'L' else -.13, .04, 0), (.13 if q == 'L' else -.13, .04, .035), (0, -1, .1))
m.soft += [dict(bones=['tail'], w=.5, gain=.7, amp=2, most=24), dict(bones=['wing2.L'], w=.7, gain=.35, amp=0, most=20), dict(bones=['wing2.R'], w=.7, gain=.35, amp=0, most=20)]
iv = lambda t: bone(t, t.wz, .3, 1.0)

# the cage: six ribs, spine and breast bone, all one part
S0, S1 = C + A(0, -.10, .26), C + A(0, .19, -.20)
parts = [tube([S0 + A(0, .06, .02), C + A(0, .17, .06), S1], [.030, .034, .026], 8, 4, sharp=180)]
sx = unit(S1 - S0); front = unit(np.cross(sx, A(1, 0, 0))); front = front * (-1 if front[1] > 0 else 1)
for i, k in enumerate(np.linspace(.08, .92, 6)):
    c = S0 + (S1 - S0) * k + front * .02
    R = .245 * math.sin(pi * (.20 + .66 * k)) ** .8
    a = np.linspace(0, 2 * pi, 22, endpoint=False)
    P = c + np.outer(R * 1.0 * sin(a), A(1, 0, 0)) + np.outer(R * 1.02 * cos(a), front) + np.outer(.05 * cos(a), sx)
    g = cord(P, P - c, .020, 1.0, True, sides=6)
    parts.append(Geo(g.v, g.f, sharp=180))
b0, b1 = [S0 + (S1 - S0) * k + front * (.02 + .245 * math.sin(pi * (.20 + .66 * k)) ** .8 * 1.02) + sx * .05 for k in (.04, .95)]
parts.append(tube([b0, (b0 + b1) / 2 + front * .035, b1], [.022, .036, .012], 8, 3, sharp=180))
m.add(many([p.paint('#ffffff').use('bone') for p in parts]).brush(iv), 'body')
g = ball((.105, .100, .13), 16, 10).move(*(C + A(0, .02, .02))); m.add(g.paint(TEAL).use('glow:' + TEAL), 'heart')
g = ball((.062, .062, .08), 12, 8).move(*(C + A(0, -.055, .01))); m.add(g.paint(TEAL3).use('glow:' + TEAL3), 'heart')

# neck and skull: a bird's, all eye and beak
m.add(tube([C + A(0, -.08, .23), C + A(0, -.16, .32), C + A(0, -.215, .42)], [.034, .030, .034], 8, 3, sharp=180).use('bone').brush(lambda t: (iv(t), t.shade(.5, t.stripes(t.z, .045, .25), PLUM))), bones=['neck', 'head'], power=4)
HC = C + A(0, -.27, .52)
E_ = (.86, .10)


def bird():
    a, e = np.linspace(-pi, pi, 38, endpoint=False), np.linspace(-1.5, 1.5, 21)
    out = []
    for el in e:
        x, y, z = sin(a) * cos(el), -cos(a) * cos(el), np.full(38, sin(el))
        P = np.stack([x * .148, y * np.where(y > 0, .175, .15), z * .150], 1)
        ax = np.abs(np.arctan2(x, -y))
        d = np.hypot((ax - E_[0]) / .42, (el - E_[1]) / .46)
        P *= (1 - .26 * (1 - smoothstep(d, .5, 1.15)))[:, None] * (1 + .05 * np.exp(-((d - 1.25) / .2) ** 2))[:, None]
        bk = np.exp(-(ax / .42) ** 2) * np.exp(-((el + .22) / .36) ** 2)
        P[:, 1] -= .31 * bk ** 1.5; P[:, 2] -= .055 * bk ** 2; P[:, 0] *= 1 - .45 * bk
        out.append(P)
    return rings(out, True).paint('#ffffff').use('bone')


def bird_(t):
    q = np.stack([t.x / .148, t.y / .155, t.z / .15], 1)
    n = q / np.linalg.norm(q, axis=1, keepdims=True)
    ax, el = np.abs(np.arctan2(n[:, 0], -n[:, 1])), np.arcsin(np.clip(n[:, 2], -1, 1))
    t.paint(t.ramp(t.z, [(-.15, BONE1), (.0, BONE2), (.12, BONE3)])).shade(.5, t.hollow, PLUM)
    sign(t, -t.x, t.z - .01, .155, area=(t.y > 0) * 1., frame=INK2)
    bk = smoothstep(-t.y, .17, .25)
    t.paint(t.ramp(-t.y, [(.17, INK2), (.45, INK0)]), bk)
    d = np.hypot((ax - E_[0]) / .42, (el - E_[1]) / .46) + 3 * bk
    t.shade(.5, np.exp(-np.maximum(d - .9, 0) ** 2 / .06), PLUM).paint(INK0, t.soft((1 - d) * .06)).paint(TEAL0, np.exp(-(d / .55) ** 2) * .8)
    t.paint(TEAL2, t.soft(.010 - np.hypot(np.abs(t.x) - .030, (t.y + .235) * .6)) * (t.z > -.06))


m.add(dens(bird().brush(bird_), 1.5).move(*HC), 'head')
m.add(tube([HC + A(0, -.10, -.075), HC + A(0, -.24, -.092), HC + A(0, -.36, -.115)], [(.055, .022), (.036, .018), (.004, .004)], 10, 3, sharp=180).use('bone').brush(lambda t: t.paint(INK1)), 'jaw')
for q in (1, -1):
    d = A(q * math.sin(.86), -math.cos(.86), .10)
    for e in eye(HC + d * A(.148, .15, .15) * .86, unit(A(q * .9, -.62, .16)), .052, .34, 0):
        m.add(e, 'head')
m.add(dens(ruff(.055, .185, .050, 12, 6, .0, .02).brush(ruff_(TEAL1)), 1.3).rot(26, 0, 0).move(*(C + A(0, -.115, .285))), 'neck')

# wings like a V: seen from above they are two black fans with white quills
arm_ = spline([W0, W1, W2], 8)
N0 = unit(np.cross(W2 - W0, A(0, 1, 0))); N0 = N0 if N0[2] > 0 else -N0
F = []
for i, k in enumerate(np.linspace(.12, 1, 8)):
    p = arm_[int(k * (len(arm_) - 1))]
    out = unit(unit(W2 - W0) * (.25 + 1.25 * k ** 1.5) + A(0, 1, 0) * (1.25 - .85 * k))
    f = petal(p - out * .02 + N0 * .004 * i, out, N0, .34 + .26 * math.sin(pi * (.18 + .55 * k)), .150, -14, bud(8, .35, .55, .62), .012, .10, 8)
    F.append(f)
wg = many(F); wg.p0 = np.vstack([f.p0 + [0, 0, 3 * i] for i, f in enumerate(F)])


def quill(t):
    i = np.floor((t.z + .4) / 3)
    v = t.z - 3 * i
    t.paint(t.ramp(v, [(0, INK1), (.25, INK2), (.42, INK3)]))
    t.paint(TEAL, t.band(v, .30, .030) * .9)
    t.paint(BONE3, np.maximum(t.soft(v - .375), t.soft(.0070 - np.abs(t.x)) * (v > .02)))
    t.shade(.4, t.soft(np.abs(t.x) - .062), VIOLET).shade(.3, t.hollow, VIOLET)


m.add(dens(wg.paint('#ffffff').use('cloth').brush(quill), 1.1), bones=['wing1.L', 'wing2.L'], power=5, mirror=True)
m.add(longbone(W0, W1, .021, 1.5, 8, 2).brush(iv), 'wing1.L', mirror=True)
m.add(tube([W1, (W1 + W2) / 2, W2], [.024, .018, .010], 8, 2, sharp=180).paint('#ffffff').use('bone').brush(iv), 'wing2.L', mirror=True)
T = []
for i in (-1, 0, 1):
    T.append(petal(C + A(.02 * i, .17, -.16), unit(A(.34 * i, 1, .32)), UP, .42 - .05 * abs(i), .13, 10, bud(9, .35, .5, .7), .012, .1, 10))
tg = many(T); tg.p0 = np.vstack([f.p0 + [0, 0, 3 * i] for i, f in enumerate(T)])
m.add(tg.paint('#ffffff').use('cloth').brush(quill), 'tail')
# legs side by side
m.add(longbone((.10, .10, .44), (.12, -.02, .24), .018, 1.4, 7, 2).brush(iv), 'thigh.L', mirror=True)
m.add(longbone((.12, -.02, .24), (.13, .04, .035), .013, 1.4, 7, 2).brush(iv), 'shin.L', mirror=True)
toe = [tube([(.13, .04, .028), (.13 + x * .5, .04 + y * .5, .040), (.13 + x, .04 + y, .010)], [.018, .015, .003], 6, 2, sharp=180) for x, y in ((0, -.17), (.085, -.13), (-.085, -.13), (0, .10))]
m.add(many(toe).paint('#ffffff').use('bone').brush(lambda t: t.paint(INK1)), 'foot.L', mirror=True)

effects(m, hit=(0, -3.1, .7), ward=(0, -.80, 0), W=.82, H=1.25, big=.62, ribs=0, clods=5, pit=(.72, .72), wisps=1)


def flap(*k):
    """(frame, angle): how far both wings are lowered."""
    return {f: {**both('wing1', 0, a, 0), **both('wing2', 0, a * .7, 0)} for f, a in k}


def beat(L, n):
    return {int(f): {'heart': dict(scale=1 + .10 * math.sin(2 * pi * n * f / L))} for f in np.linspace(0, L, n * 4 + 1)}


m.stance({'head': (4, 0, 0)})
L = 84
m.move('idle', L, merge(beat(L, 3), flap((0, 0), (42, 5), (L, 0)), {0: {}, 20: {'head': (0, 0, 0)}, 23: {'head': (0, 28, 12)}, 44: {'head': (0, 28, 12)}, 47: {'head': (0, -20, -14)}, 66: {'head': (0, -20, -14)}, 70: {'head': (0, 0, 0)}, 30: {'body': dict(loc=(0, 0, -.012))}, L: {}}), loop=True)
fly = lambda pts: {q: (lambda T: (lambda f: T(f)))(track(pts)) for q in ('leg.L', 'leg.R')}
H = 29
st = {0: (0, 0, 0, 0), 11: (0, 0, 0, 0), 15: (0, -.3, .42, 30), 22: (0, -1.6, .80, 40), H: (0, -2.25, .42, 20), 34: (0, -2.35, 0, 0), 40: (0, -2.35, 0, 0), 48: (0, -1.2, .45, 30), 57: (0, 0, 0, 0), 64: (0, 0, 0, 0)}
K = merge(beat(64, 3), flap((0, 0), (9, 48), (14, -14), (18, 60), (22, -10), (H, 62), (34, 10), (41, -8), (46, 58), (50, -8), (55, 40), (64, 0)), {
    0: {}, 10: {'body': dict(loc=(0, .05, -.09), rot=(8, 0, 0)), 'neck': (-14, 0, 0)}, 16: {'body': dict(loc=(0, -.45, .48), rot=(-14, 0, 0)), 'neck': (0, 0, 0)}, 22: {'body': dict(loc=(0, -1.65, .92), rot=(6, 0, 0)), 'neck': (-26, 0, 0), 'head': (-22, 0, 0), 'jaw': (22, 0, 0)},
    H: {'body': dict(loc=(0, -2.35, .30), rot=(40, 0, 0)), 'neck': (22, 0, 0), 'head': (8, 0, 0), 'jaw': (0, 0, 0)}, 35: {'body': dict(loc=(0, -2.35, -.06), rot=(4, 0, 0)), 'neck': (0, 0, 0), 'head': (0, 0, 0)}, 41: {'body': dict(loc=(0, -2.35, -.05), rot=(0, 0, 0))}, 48: {'body': dict(loc=(0, -1.2, .55), rot=(-10, 0, 0))}, 57: {'body': dict(loc=(0, 0, -.06), rot=(4, 0, 0))}, 64: {}})
ring_(m, K, H, (0, -3.1, 0), .85, 14)
whisper(m, K, H, (0, -3.0, .3), .7, 20)
m.move('attack', 64, K, fly(st), hit=H)
G0, G1 = 12, 42
CL = {'body': dict(loc=(0, .03, -.10), rot=(6, 0, 0)), 'neck': (26, 0, 0), 'head': (18, 0, 0), **both('wing1', 12, 34, -72), **both('wing2', 0, 26, -34)}
K = merge(beat(58, 2), {0: {}, G0: CL, 26: CL, 29: merge({0: CL}, {0: {'body': dict(loc=(0, .10, -.12), rot=(0, 0, 0))}})[0], 36: CL, G1: CL, 50: both('wing1', 0, -8, 0), 58: {}})
window_(m, K, G0, G1, 26)
m.move('defend', 58, K, guard=(G0, G1))
S = 63
st = {0: (0, 0, -1.7, 0), 8: (0, 0, -1.65, 0), 23: (0, -.04, .34, 40), 31: (0, 0, 0, 0), S: (0, 0, 0, 0)}
K = merge(beat(S, 3), flap((0, 66), (12, 66), (18, -10), (23, 58), (27, -4), (31, 40), (35, 0)), {0: {'body': dict(loc=(0, 0, -1.7))}, 8: {'body': dict(loc=(0, 0, -1.65))}, 23: {'body': dict(loc=(0, 0, .42), rot=(-16, 0, 0))}, 32: {'body': dict(loc=(0, 0, -.09), rot=(8, 0, 0))}, 36: {'body': dict(loc=(0, 0, 0))}, S: {}})
for i, (f, r) in enumerate(((38, 16), (40, 17), (42, 15), (44, 12), (46, 9), (48, 5))):
    K = merge(K, {f: {'body': dict(rot=(0, r * (-1) ** i * .7, r * (-1) ** i)), 'head': (0, -r * (-1) ** i, 0), **both('wing1', 0, 10 + 8 * (-1) ** i, 0)}})
K = merge(K, {53: {'body': dict(rot=(0, 0, 0)), 'head': (0, 0, 0), **both('wing1', 0, 0, 0)}})
open_grave(m, K, 1, 33, size=.95)
crumbs(m, K, 14, (0, 0, .05), .62, .55)
m.move('summon', S, K, fly(st))
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=22, yaw=30, pitch=6, zoom=1.05), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)

"""Taperling, Night Light of the Reading Room. A servant: a skull with a candle on its head, a school ruff and two small feet in buttoned shoes."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Token('taperling', 'Taperling, Night Light of the Reading Room', deck='Undead', role='small', attribute='DARK', type='Zombie', level=1, atk=300, defense=600, accent=TEAL,
          range='melee', reach=3.0, lore='It was asked to keep the light on for five minutes. That was in 1794. It has not complained, but it has begun to sigh.')
R = .34
C = A(0, -.01, .60)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, 0, .20), (0, 0, .40), 'root')
m.bone('skull', C + A(0, .06, -.22), C + A(0, .06, .3), 'body')
m.bone('jaw', C + A(0, .16, -.16), C + A(0, -.20, -.30), 'skull')
m.bone('flame', C + A(0, .02, R + .25), C + A(0, .02, R + .48), 'skull')
m.bone('leg.L', (.15, .02, .25), (.17, .0, .10), 'body'); m.bone('foot.L', (.17, .0, .10), (.17, -.16, .04), 'root')
m.mirror_bones()

E = (.47, .06)
paint = skull_(R, eyes=E, wide=.37, high=.40, dark='#6d5a63', deep='#54464f')


def face(t):
    paint(t)
    e = np.arcsin(np.clip(t.z / (R * .98), -1, 1)); sign(t, -t.x, (e - .30) * R, .30, area=(t.y > 0) * 1., frame=INK2, ground=INK0)       # the sign, high on the back of the head: the player sees it from the table


m.add(dens(skull(R, 60, 30, eyes=E, wide=.37, high=.40, long=.06, el=(-.84, 1.52)).brush(face), 1.5).move(*C), 'skull')
m.add(dens(skull(R * .985, 44, 9, long=.06, eyes=E, el=(-1.5, -.89)).brush(paint), 1.4).move(*C), 'jaw')
for q in (1, -1):
    d = unit(A(q * math.sin(.46), -math.cos(.46), .05))
    # heavy lids of wax over both eyes; only a thin crescent of light is left below them
    c = C + d * R * .80
    b = ball((.100, .070, .094), 22, 14).paint('#ffffff').use('bone')

    def lid(t):
        t.paint(t.ramp(t.z, [(-.06, BONE1), (.0, BONE3)])).shade(.35, t.soft(.006 - np.abs(t.z + .004 + .9 * t.x ** 2)), PLUM)
        t.paint(INK2, t.soft(-.024 + .8 * t.x ** 2 - t.z)).paint(TEAL2, t.soft(-.034 + .8 * t.x ** 2 - t.z) * t.soft(t.z + .078))
    m.add(dens(b.brush(lid), 1.8).rot(-6, 0, 24 * q).move(*c), 'skull')
# the candle, its wax as a white cap of hair
cap_a = np.linspace(0, 2 * pi, 56, endpoint=False)
drop = np.interp((cap_a / (2 * pi) * 7) % 1, [0, .22, .5, .78, 1], [0, .55, 1, .55, 0]) * np.array([.95, .55, 1.15, .12, .95, .60, 1.2])[(cap_a / (2 * pi) * 7).astype(int) % 7]
rows = []
for k, o in ((0, .30), (.3, .055), (.62, .042), (.86, .050), (1., .030), (1., -.03)):
    el = 1.42 - k * (.40 + .66 * drop)
    r = R + o * R
    rows.append(np.stack([r * sin(cap_a) * cos(el), -r * np.where(cos(cap_a) > 0, 1., 1.10) * cos(cap_a) * cos(el), r * .98 * sin(el)], 1))
g = rings(rows, True).paint('#ffffff').use('bone')
m.add(g.brush(lambda t: t.paint(t.ramp(t.z, [(.05, BONE2), (.25, BONE3), (.36, TEAL3)])).shade(.5, t.hollow, PLUM)).move(*C), 'skull')
m.add(candle(.25, .105, 5, 3).brush(wax(.25)).move(C[0], C[1] + .02, C[2] + R * .93), 'skull')
m.add(rod([(0, 0, 0), (.004, 0, .05)], .010, 6, 2).move(C[0], C[1] + .02, C[2] + R + .215).paint(INK0).use('cloth'), 'skull')
for g in flame(.27, .088):
    m.add(g.move(C[0], C[1] + .02, C[2] + R + .245), 'flame')
# ruff, legs, shoes
m.add(dens(ruff(.12, .33, .080, 13, 6, -.02, -.02).brush(ruff_(TEAL1)), 1.2).move(0, .0, .235), 'body')
m.add(ball((.14, .13, .09), 18, 10).move(0, .01, .235).paint(INK1).use('cloth').brush(lambda t: t.paint(INK1)), 'body')
m.add(tube([(.13, .02, .25), (.165, .01, .16), (.17, .0, .07)], [.050, .044, .046], 12, 3).paint('#ffffff').use('cloth').brush(
    lambda t: t.paint(BONE2).paint(INK1, t.stripes(t.wz, .062, .5))), bones=['leg.L', 'foot.L'], power=3, mirror=True)


def shoe(t):
    t.paint(t.ramp(t.wz, [(0, BONE1), (.10, BONE3)])).paint(INK2, np.maximum(t.soft(.022 - t.wz), t.soft(-.125 - t.wy)))      # white boots with a dark cap, buttoned at the side
    t.paint(TEAL1, t.soft(.014 - np.hypot(t.wy + .02, t.wz - .075)) * (np.abs(t.n[:, 0]) > .3)).shade(.4, t.hollow, PLUM)


s = ball((.082, .150, .085), 22, 12)
s.v[:, 2] = np.where(s.v[:, 2] < 0, s.v[:, 2] * .35, s.v[:, 2] * (1 - .30 * smoothstep(-s.v[:, 1], .02, .15)))
s.v[:, 0] *= 1 + .16 * smoothstep(-s.v[:, 1], 0, .1)
m.add(s.move(.17, -.045, .030).paint('#ffffff').use('skin').brush(shoe), 'foot.L', mirror=True)

effects(m, hit=(0, -3.0, .5), ward=(0, -.62, 0), W=.78, H=1.12, big=.62, ribs=0, clods=5, pit=(.72, .72), wisps=1)
m.budget = 15000


def feet(keys):
    """{frame: (l, r)}: how high each foot stands; both follow the root."""
    K = {}
    for f, (l, r, *p) in keys.items():
        K[f] = {'foot.L': dict(loc=(0, 0, l), rot=(p[0] if p else 0, 0, 0)), 'foot.R': dict(loc=(0, 0, r), rot=(p[0] if p else 0, 0, 0))}
    return K


def glim(L, base=1., n=4):
    """The flame is never quite still."""
    return {int(f): {'flame': dict(scale=(1 + .04 * math.sin(2 * pi * n * f / L + 1), base * (1 + .07 * math.sin(2 * pi * n * f / L)), 1), rot=(4 * math.sin(2 * pi * n * f / L * .5), 0, 0))} for f in np.linspace(0, L, n * 4 + 1)}


m.stance({'skull': (-20, 0, 0), 'foot.L': (0, 0, 14), 'foot.R': (0, 0, -14)})
L = 90
m.move('idle', L, merge(glim(L, 1, 4), {0: {}, 26: {'body': dict(loc=(0, 0, -.012)), 'skull': (2, 0, 0)}, 40: {'skull': (0, 0, 0)}, 46: {'skull': (0, 13, 0)}, 66: {'skull': (0, 13, 0)}, 71: {'skull': (0, 0, 0)}, 90: {}},
                        feet({0: (0, 0), 48: (0, 0), 51: (0, .03, 0), 54: (0, 0), 57: (0, .03, 0), 60: (0, 0), 90: (0, 0)})), loop=True, step=2)
H = 27
# It ducks, leaps and tips over in the air: head first, the burning candle in front like a lance. The flame flares up on the enemy, it pokes twice more, turns back onto its feet and hops home.
FL = lambda w, h: {'flame': dict(scale=(w, h, w), rot=(0, 0, 0))}
dive = lambda y, z, r: {'root': dict(loc=(0, y, z), rot=(r, 0, 0))}
K = merge({0: FL(1, 1), 8: FL(.9, .8), 12: FL(.8, .65), 17: FL(1.3, 1.5), 22: FL(1.5, 1.9), 25: FL(1.5, 1.7), H: FL(1.5, 1.4), 29: FL(3.4, 3.1), 32: FL(1.9, 1.7), 34: FL(3.0, 2.7), 37: FL(1.8, 1.7), 39: FL(3.2, 3.0), 43: FL(1.6, 1.8), 48: FL(1, 1.2), 55: FL(1.05, .9), 62: FL(1, 1)}, {
    0: dive(0, 0, 0), 8: {'body': dict(loc=(0, .06, -.07)), 'skull': (6, 0, 0)}, 12: {**dive(0, 0, 0), 'body': dict(loc=(0, .08, -.10)), 'skull': (12, 0, 0)},
    15: {**dive(-.30, .42, 4), 'body': dict(loc=(0, 0, .03)), 'skull': (0, 0, 0)}, 18: dive(-.72, .92, 38), 21: dive(-1.08, 1.12, 78), 24: dive(-1.38, 1.08, 98), H: {**dive(-1.95, .92, 104), 'skull': (8, 0, 0)},
    29: dive(-2.40, .86, 106), 32: {**dive(-1.95, .96, 96), 'skull': (-4, 0, 0)}, 34: {**dive(-2.50, .80, 108), 'skull': (8, 0, 0)}, 37: {**dive(-2.05, .90, 94), 'skull': (-4, 0, 0)}, 39: {**dive(-2.60, .74, 110), 'skull': (10, 0, 0)},
    42: dive(-2.25, .84, 84), 45: {**dive(-1.90, .62, 34), 'skull': (0, 0, 0)}, 48: {**dive(-1.62, 0, 0), 'body': dict(loc=(0, 0, 0))}, 50: {**dive(-1.62, 0, 0), 'body': dict(loc=(0, 0, -.07))}, 55: {**dive(-.75, .32, -4), 'body': dict(loc=(0, 0, .02))},
    59: {**dive(0, 0, 0), 'body': dict(loc=(0, 0, -.05)), 'skull': (5, 0, 0)}, 62: {'body': dict(loc=(0, 0, 0)), 'skull': (0, 0, 0)}},
    feet({0: (0, 0), 12: (0, 0), 15: (-.05, -.05, 40), 21: (.03, -.03, 20), 24: (-.03, .03, 30), 29: (.05, -.03, 10), 34: (-.03, .05, 10), 39: (.05, -.03, 10), 45: (0, 0, 20), 48: (0, 0, 0), 50: (0, 0), 55: (.02, .02, 25), 59: (0, 0), 62: (0, 0)}))
m.move('attack', 62, K, step=1, hit=H)
G0, G1 = 12, 42
K = merge(glim(56, 1, 3), {G0: {'body': dict(loc=(0, .02, -.135)), 'skull': (12, 0, 0), 'jaw': (-3, 0, 0)}, 25: {'body': dict(loc=(0, .02, -.135)), 'skull': (12, 0, 0)}, 28: {'root': dict(loc=(0, .07, 0)), 'skull': (6, 7, 0), 'jaw': (12, 0, 0)},
                           30: {'jaw': (0, 0, 0)}, 32: {'jaw': (9, 0, 0), 'skull': (9, -6, 0)}, 34: {'jaw': (0, 0, 0)}, 37: {'skull': (12, 3, 0)}, G1: {'body': dict(loc=(0, .02, -.135)), 'skull': (12, 0, 0), 'root': dict(loc=(0, .05, 0))}, 50: {'root': dict(loc=(0, 0, 0)), 'body': dict(loc=(0, 0, .015)), 'skull': (-3, 0, 0)}, 56: {}},
          feet({0: (0, 0), 6: (0, 0), G0: (0, 0), 56: (0, 0)}))
window_(m, K, G0, G1, 26)
m.move('defend', 56, K, guard=(G0, G1))
# summon: a small flame alone on the card; it grows, and the candle turns itself up out of the ground under it, hops onto its feet and yawns
S = 62
FL = lambda w, h: {'flame': dict(scale=(w, h, w), rot=(0, 0, 0))}
UP_ = {0: 0, 1: -1.08, 15: -1.06, 19: -1.0, 34: -.10, 38: .26, 41: .30, 46: 0, S: 0}
TW = {0: 0, 17: -540, 37: 0, S: 0}
tab = lambda t, f: float(pchip(sorted(t), [float(t[k]) for k in sorted(t)], float(f)))
K = merge({f: {'root': dict(loc=(0, 0, tab(UP_, f)), rot=(0, 0, tab(TW, f) if f else 0))} for f in range(S + 1)},
          {0: FL(.3, .2), 4: FL(.5, .5), 9: FL(1.4, 1.5), 13: FL(1.7, 2.3), 17: FL(1.5, 1.9), 21: FL(1.5, 2.0), 25: FL(1.2, 1.5), 30: FL(1.3, 1.7), 37: FL(.9, .7), 42: FL(1., 1.7), 47: FL(1.4, .6), 51: FL(.9, 1.3), 56: FL(1.05, .95), S: FL(1, 1)},
          {0: {'skull': (20, 0, 0)}, 30: {'skull': (20, 0, 0)}, 34: {'body': dict(loc=(0, 0, 0)), 'skull': (14, 0, 0), 'jaw': (0, 0, 0)}, 38: {'body': dict(loc=(0, 0, .02)), 'skull': (-8, 0, 0)}, 46: {'body': dict(loc=(0, 0, -.02)), 'skull': (6, 0, 0)}, 48: {'body': dict(loc=(0, 0, -.095)), 'skull': (14, 0, 0)}, 52: {'body': dict(loc=(0, 0, .01)), 'skull': (-12, 0, 0), 'jaw': (20, 0, 0)}, 57: {'body': dict(loc=(0, 0, 0)), 'skull': (-8, 0, 0), 'jaw': (14, 0, 0)}, S: {}},
          feet({0: (-.04, -.04, 40), 34: (-.05, -.05, 45), 41: (-.05, -.05, 40), 46: (0, 0, 0), S: (0, 0)}))
crumbs(m, K, 17, (0, 0, .05), .5, .4)
m.move('summon', S, K, step=1)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=6, zoom=1.08), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)

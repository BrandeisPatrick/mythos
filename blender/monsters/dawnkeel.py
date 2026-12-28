"""Dawnkeel, Flagship of the Dawn Yard: a needle. Half of the ship is its nose; behind it a lit cockpit, two deep intakes, knife wings swept back and three engines.
Nothing on it looks at you: it points. In the attack the whole ship is one gun: light runs along the spine into the needle, and the ray throws it back."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('dawnkeel', 'Dawnkeel, Flagship of the Dawn Yard', centre=(0, .2, 1.55), level=8, atk=3000, defense=2700,
        lore='The yard laid one keel for every morning, and this was the last. Where it hangs above the horizon the night shift goes home, and nobody asks who won.')

# the needle: a six-sided body, flat above, keen at the sides
sec = lambda w1, zt, w2, zm, w3, zb: [(w1, zt), (w2, zm), (w3, zb)]
h = keel([(-3.45, sec(.006, 1.455, .014, 1.44, .006, 1.425)), (-2.5, sec(.035, 1.56, .105, 1.445, .035, 1.35)), (-1.45, sec(.085, 1.70, .225, 1.46, .085, 1.25)), (-.55, sec(.15, 1.84, .36, 1.48, .17, 1.12)),
          (.45, sec(.19, 1.93, .44, 1.52, .27, 1.04)), (1.45, sec(.18, 1.90, .42, 1.56, .28, 1.08)), (2.05, sec(.13, 1.80, .32, 1.57, .22, 1.24))])


def body(t):
    v, y = t.x, t.y
    up, ax = t.n[:, 2] > .05, np.abs(t.wx)
    iv = t.soft(-y - 1.62 + ax * 1.2) * t.soft(y + 2.62 - ax) * up + t.soft(.055 - ax) * t.soft(y - .35) * t.soft(1.55 - y) * up
    lit = dots(t, y, t.wz - 1.44 - .02 * y, .085, .011) * t.soft(y + 1.1) * t.soft(1.7 - y) * (np.abs(t.n[:, 0]) > .3)
    steel(t, y, v, NAVY, iv, t.soft(y - 1.2) + t.soft(-y - 2.95), .34, .95, 2, bevels(t), soot=np.clip((y - 1.75) * 2.5, 0, 1) * .8, lights=lit)
    t.paint(AMBER, t.soft(.010 - np.abs(y + 2.70 - ax * .5)) * up)


m.put(h, art=body)

# cockpit: the core of light, a long faceted canopy with dark frames
c = keel([(-1.52, [(.012, 1.715), (.06, 1.70), (.03, 1.60)]), (-1.05, [(.055, 1.865), (.135, 1.79), (.10, 1.66)]), (-.50, [(.075, 1.985), (.165, 1.885), (.13, 1.74)]), (.18, [(.045, 1.985), (.115, 1.93), (.09, 1.80)])], a=.007, b=.015, soft=.012)


def glass(t):
    y = t.wy
    k = np.clip((y + 1.5) / 1.6, 0, 1)
    t.paint(t.ramp(k, [(0, '#ffe9c0'), (.35, '#ffd48e'), (.75, '#eda650'), (1, '#9a5a26')]))
    fr = np.maximum.reduce([t.soft(.014 - np.abs(y - q)) for q in (-1.18, -.78, -.36, .0)] + [t.soft(.010 - t.x) * (y > -1.25), bevels(t) ** 2])
    t.paint('#0a0e16', fr)


m.put(c.use(WARM), art=glass)

# intakes: two square ducts on the shoulders, black inside, a cold light far down
D = lambda w, zt, zb, o: [(w * .72, zt), (w, zt - .07), (w, zb + .07), (w * .72, zb)]
for q in (1, -1):
    d = keel([(-.62, D(.17, 1.80, 1.34, 0)), (-.05, D(.215, 1.87, 1.24, 0)), (1.25, D(.225, 1.86, 1.22, 0)), (1.98, D(.19, 1.80, 1.32, 0))], cx=q * .60, cap='stern')
    I = keel([(-.62, D(.17, 1.80, 1.34, 0)), (-.57, D(.135, 1.765, 1.375, 0)), (-.12, D(.115, 1.74, 1.40, 0))], cx=q * .60, cap='stern')
    I.f = [f[::-1] for f in I.f]

    def duct(t, q=q):
        y, v = t.y, t.x
        up = t.n[:, 2] > .05
        iv = t.soft(.05 - np.abs(y - .62 - .4 * np.abs(np.abs(t.wx) - .6))) * up + t.soft(.022 - np.abs(y - .78 - .4 * np.abs(np.abs(t.wx) - .6))) * up
        steel(t, y, v, NAVY, iv, t.soft(y - 1.0), .33, .85, 7 + q, bevels(t), soot=np.clip((y - 1.6) * 2.4, 0, 1) * .8,
              lights=dots(t, y, t.wz - 1.55, .11, .011, .3, 4) * (np.abs(t.n[:, 0]) > .8) * t.soft(y - .1) * t.soft(1.1 - y))
    m.put(d, art=duct)

    def throat(t):
        k = np.clip((t.wy + .62) / .5, 0, 1)
        t.paint(t.ramp(k, [(0, '#7a8798'), (.12, '#2a323e'), (.5, '#0c1220'), (1, '#1f4a94')]))
        t.shade(.6, t.soft(.006 - np.abs((t.wy / .11) % 1 - .5) * .11), '#05070c')
    m.put(I, art=throat)
    m.add(keel([(-.20, D(.075, 1.67, 1.47, 0)), (-.10, D(.075, 1.67, 1.47, 0))], cx=q * .60).use(HOT).paint(ICE), 'ship')

# wings: a long strake, then a knife that sweeps back and down; a second pair short and raised
def zw(x, y): return 1.50 - .20 * np.maximum(x - .80, 0) + .0 * y


wing_ = slab([(.36, -1.35), (.78, -.40), (1.18, .15), (2.42, 1.72), (2.52, 2.52), (2.30, 2.36), (1.42, 1.62), (.78, 1.72), (.36, 1.55)], zw, lambda x, y: np.interp(x, (.4, 1.2, 2.5), (.15, .10, .030)), .10)


def knife(t):
    x, y = np.abs(t.wx), t.wy
    f = np.interp(x, (.36, .78, 1.18, 2.42), (-1.35, -.40, .15, 1.72))
    up = t.z > 0
    s_ = y - .92 * x
    iv = (t.soft(.17 - np.abs(s_ + .28)) * t.soft(x - 1.12) + t.soft(.035 - np.abs(s_ + .52)) * t.soft(x - 1.05)) * up
    steel(t, s_, x, NAVY, iv, t.soft(y - f - 1.0), .34, .80, 11, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, soot=np.clip((y - 1.3 - .35 * x) * 1.4, 0, .6))
    for q, w in ((.42, .010), (.50, .006)):                                 # the flap line at the back
        t.shade(.8, t.soft(w - np.abs(y - (1.08 + .52 * x) + q * .5)) * t.soft(x - .85) * up, '#05070c')
    t.paint(AMBER, t.soft(.030 - np.hypot(x - 2.42, y - 1.86)) + t.soft(.022 - np.hypot(x - 2.36, y - 2.22)))
    t.paint('#7a1f22', t.soft(.016 - np.abs(s_ + .06)) * t.soft(x - 1.12) * up)
    if up.any():
        X, Y, see = t.wx, t.wy, (t.n[:, 2] > .5) * 1.
        number(t, X - 1.02 * np.sign(X), Y - .82, .20, '08', '#e2dccd', on=see * t.soft(.2 - np.abs(np.abs(X) - 1.02)) * .9, bold=.24)


m.put(wing_, mirror=True, art=knife)


def fin(t):
    steel(t, t.y, t.x, NAVY, t.soft(t.x - .62) * t.soft(.80 - t.x), t.soft(.10 - t.x), .34, .60, 21, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8)
    t.paint(AMBER, t.soft(.018 - np.hypot(t.x - .90, t.y - .92)))


for q in (1, -1):
    g = slab([(0, -.42), (.30, -.12), (.95, .74), (1.0, 1.10), (.62, .92), (0, .78)], thick=lambda x, y: np.interp(x, (0, 1), (.085, .030)), edge=.07)
    m.put(upright(g, (q * .66, .95, 1.80), 24, q), art=fin)
    g = slab([(0, -.30), (.42, .30), (.44, .62), (0, .40)], thick=lambda x, y: .05, edge=.06)
    m.put(upright(g, (q * .50, .95, 1.26), 140, q), art=fin)

# guns: two long barrels under the strakes, two short ones at the nose root; sensor needle
MUZ = m.barrel((.86, .05, 1.36), .075, 1.62, mirror=True, rings=3)
m.barrel((.255, -.95, 1.33), .030, .80, mirror=True, rings=2, glow=False)

# spine: a reactor louvre behind the cockpit and small gear, joined to one part each
sp = keel([(.10, [(.05, 1.96), (.09, 1.93), (.10, 1.88)]), (.35, [(.075, 2.06), (.115, 2.02), (.13, 1.90)]), (1.25, [(.07, 2.03), (.11, 1.99), (.13, 1.86)]), (1.60, [(.03, 1.92), (.07, 1.90), (.09, 1.82)])], a=.006, b=.013)
m.put(sp, art=lambda t: (steel(t, t.y, t.x, GUN, None, None, .20, .50, 31, bevels(t)), t.paint(ICE, t.soft(.013 - np.abs((t.y / .085) % 1 - .5) * .085) * t.soft(.055 - np.abs(t.wx)) * (t.n[:, 2] > .5) * t.soft(t.y - .45) * t.soft(1.18 - t.y))))

m.drive((0, 2.02, 1.53), .225, .42)
m.drive((.60, 1.95, 1.56), .185, .38, mirror=True)

# light
TIP = A(0, -3.15, 1.47)                                                     # the ship is the gun, its needle the muzzle
m.beam('ray', TIP, (0, -6.9, 1.4), .21, parent='root', c=('#f4faff', '#9fd0ff', '#3f7fe0'))
for g, col, al in zip(m.parts[-3:], ('#2456dc', '#7fbcff', '#f8fcff'), (.62, .85, 1.)):      # deep outside, bright inside: it has to stand out from a pale floor
    k = np.clip(-(g.v[:, 1] - TIP[1]) / 3.7, 0, 1); g.paint(col); g.col[:, 3] = al * smoothstep(k, 0, .04)
bolt(m, 'run', .19, 1.1, parent='ship')
m.halo('hit', (0, -6.9, 1.5), .95, c=ICE, disc=.32)
m.bubble((2.75, 3.25, 1.35), (0, -.35, 1.60))

m.stance({'ship': dict(rot=(-4, 0, 0))})
m.idle(130, 4, .05)
H, L = 35, 88                                                               # heavy and calm: it rises, light runs from the engines to the needle, one great ray, and the ray pushes it back
POSE = through_({0: (0, 0, 0), 8: (-3, .10, .12), 17: (-8, .40, .50), 26: (-7, .58, .56), 31: (.5, .55, .52), 33: (1, .50, .50), 36: (-4, .90, .52), 41: (-6, 1.20, .56), 46: (-6, 1.28, .58), 58: (-1, .55, .44), 72: (1, .06, .12), L: (0, 0, 0)}, range(L + 1))
K = {f: {'ship': dict(rot=(p, 0, 0), loc=(0, y, z))} for f, (p, y, z) in enumerate(POSE) if 0 < f < L}
send(K, 'run', {12: (0, 1.9, 1.98), 18: (0, 1.0, 2.12), 23: (0, -.35, 2.08), 27: (0, -1.5, 1.82), 32: (0, -2.9, 1.56)}, {12: 0, 14: .8, 24: 1.15, 32: 1.3})
S_ = through_({32: (.3, .05), 33: (.7, .35), 34: (1, .8), H: (1.05, 1), 38: (1., 1), 42: (.92, 1), 46: (.8, 1), 49: (.02, 1)}, range(32, 50))
for f, (w, l) in zip(range(32, 50), S_):                                    # the ray stays between needle and target while the ship gives way
    a = where(m, TIP, K[f]['ship']); d = A(0, -6.9, 1.4) - a
    K[f]['fx_ray'] = dict(loc=tuple(a - TIP), rot=tuple(A(*look_(d)) - A(*look_(A(0, -6.9, 1.4) - TIP))), scale=(w, l * np.linalg.norm(d) / np.linalg.norm(A(0, -6.9, 1.4) - TIP), w))
K[31]['fx_ray'], K[50]['fx_ray'] = {**K[32]['fx_ray'], 'scale': HID}, {**K[49]['fx_ray'], 'scale': HID}
m.fly('attack', L, K, jet={8: 1.7, 16: 2.2, 28: 1.0, 36: .8, 42: 2.0, 52: 2.6, 62: 1.4}, fxk={'hit': {33: 0, 37: 1, 46: 1.15, 53: 0}}, hit=H)
m.guard(64, extra={'mid': {'ship': dict(rot=(4, 34, 0), loc=(0, .15, .05))}, 'full': {'ship': dict(rot=(3, 38, 0), loc=(0, .18, .05))}})
# summon: first the fire of its engines, then the ship above it: it comes down standing on its tail, brakes hard, hangs, and lays itself down on the air
enter(m, 68, {0: (.3, 7.2, -86), 7: (.3, 6.2, -86), 15: (.28, 4.1, -86), 22: (.25, 2.55, -85), 27: (.22, 1.95, -84), 31: (.18, 1.85, -80), 36: (.05, 1.70, -62), 42: (-.10, 1.05, -27), 47: (-.08, .36, -3), 51: (-.02, .02, 6), 55: (0, -.08, 5), 61: (0, .02, -1)},
      jet={0: 2.6, 12: 2.4, 22: 3.0, 28: 2.6, 34: 1.6, 42: .7, 50: 1.8, 58: 1.1})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=12, yaw=22, pitch=-6, zoom=1.28, fov=44, shift=(-.07, 0)))

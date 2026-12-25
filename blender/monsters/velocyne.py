"""Velocyne, Interceptor of the Dawn Yard: two sickles that reach forward past the nose, a short sharp hull between them, two engines close together.
In the attack the sickles close like tongs and fire from their points."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('velocyne', 'Velocyne, Interceptor of the Dawn Yard', centre=(0, .15, 1.15), level=4, atk=1800, defense=1100, attribute='WIND',
        lore='The yard was asked for something fast and drew the wings the wrong way round on purpose. It arrives before the order to send it.')
Z = 1.15
h = keel([(-1.35, [(.008, Z - .02), (.016, Z - .03), (.006, Z - .045)]), (-.70, [(.05, Z + .06), (.125, Z - .02), (.05, Z - .10)]), (.05, [(.13, Z + .17), (.29, Z + .02), (.15, Z - .15)]),
          (.70, [(.15, Z + .18), (.34, Z + .03), (.18, Z - .15)]), (1.15, [(.12, Z + .13), (.27, Z + .03), (.15, Z - .09)])], a=.009, b=.019)


def body(t):
    y, ax, up = t.y, np.abs(t.wx), t.n[:, 2] > .05
    iv = t.soft(-y - .52 + ax * 1.2) * t.soft(y + 1.05 - ax) + (t.soft(.05 - np.abs(y - .62 + ax * .6)) + t.soft(.013 - np.abs(y - .52 + ax * .6))) * up
    steel(t, y, t.x, NAVY, iv, t.soft(y - .82) + t.soft(-y - 1.18), .22, .60, 5, bevels(t), line=.005, soot=np.clip((y - .9) * 3, 0, 1) * .7,
          lights=dots(t, y, t.wz - Z - .055, .080, .011, .3) * (np.abs(t.n[:, 0]) > .3) * t.soft(y + .05) * t.soft(.50 - y))
    s_ = t.soft(.075 - ax) * (t.n[:, 2] > .9) * t.soft(y - .42) * t.soft(.95 - y)
    t.paint('#0a1424', s_); t.paint(ICE, s_ * t.soft(.055 - ax) * t.soft(.014 - np.abs((y / .09) % 1 - .5) * .09))


m.put(h, art=body)
g, art = canopy([(-.72, [(.010, Z + .075), (.045, Z + .06), (.03, Z + .01)]), (-.36, [(.045, Z + .215), (.110, Z + .155), (.085, Z + .05)]), (.05, [(.055, Z + .285), (.125, Z + .215), (.10, Z + .10)]), (.42, [(.030, Z + .235), (.08, Z + .20), (.07, Z + .13)])], (-.42, -.14, .14, .32), a=.007, b=.014)
m.put(g, art=art)

# the sickles
m.bone('wing.L', (.22, .50, Z), (.80, .50, Z), 'ship')
m.bone('wing.R', (-.22, .50, Z), (-.80, .50, Z), 'ship')
P = way3([(.12, .52, Z), (.55, .66, Z + .02), (.98, .50, Z + .01), (1.23, -.05, Z - .02), (1.27, -.75, Z - .05), (1.13, -1.45, Z - .07), (.93, -2.02, Z - .08)], 48)
W = lambda k: np.interp(k, (0, .18, .42, .7, 1), (.62, .50, .46, .32, .015))
H = lambda k: np.interp(k, (0, .18, .42, .7, 1), (.19, .16, .15, .10, .012))
sk = rail(P, lambda k: [(-W(k) * .50, 0), (-W(k) * .10, H(k) / 2), (W(k) * .22, H(k) / 2), (W(k) * .5, 0), (W(k) * .22, -H(k) / 2), (-W(k) * .10, -H(k) / 2)], a=.007, b=.015)
LEN = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


def sickle(t):
    l, up = t.y, t.n[:, 2] > .1
    k = l / LEN
    iv = t.soft(.17 - np.abs(l - LEN * .60)) + t.soft(.018 - np.abs(l - LEN * .60 - .24))
    steel(t, l, t.x, NAVY, iv, t.soft(l - LEN * .90), .30, .55, 11, bevels(t), line=.006,
          lights=dots(t, l, t.x - .30, .11, .012, .3, 4) * up * t.soft(l - .55) * t.soft(1.05 - l))
    t.paint('#7a1f22', t.soft(.010 - np.abs(l - LEN * .60 + .24)))


m.put(sk, 'wing.L', mirror=True, art=sickle)
i0 = int(len(P) * .42)                                                      # the edge of light on the inside of the sickle
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
K = np.linspace(0, 1, len(P))
L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / LEN
S = np.cross((0, 0, 1), T)
for sg in (1, -1):
    e = P + S * (sg * W(L_) * .5)[:, None]
    if np.abs(e[i0:, 0]).mean() < np.abs(P[i0:, 0]).mean():
        inner = e
m.add(rail(inner[i0:-4], lambda k: knife_(.035 * (1 - .5 * k), .035 * (1 - .5 * k)), a=.002, b=.004).use(HOT).paint('#b4dcff'), 'wing.L', mirror=True)

for q in (1, -1):
    f = slab([(0, -.26), (.46, .34), (.50, .58), (0, .36)], thick=lambda x, y: np.interp(x, (0, .5), (.055, .02)), edge=.045)
    m.put(upright(f, (q * .20, .78, Z + .12), 38, q), art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(t.x - .36), None, .3, .4, 19, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005))
G = m.barrel((.17, -.20, Z - .12), .036, .86, mirror=True, rings=2, glow=False)
m.drive((.155, 1.10, Z + .02), .135, .28, mirror=True)

for i, q in enumerate((1, -1)):
    tip = P[-1] * A(q, 1, 1)
    b = 'wing.' + 'LR'[i]
    m.beam(f'beam{i}', tip + A(0, -.03, 0), (q * .15, -6.4, 1.4), .085, parent=b, c=('#f4faff', '#9fd0ff', '#3f7fe0'))
    m.halo(f'ring{i}', tip + A(0, -.06, 0), .19, parent=b, c=ICE, w=.13)
m.halo('hit', (0, -6.4, 1.4), .7, c=ICE, disc=.35)
m.bubble((1.65, 1.95, .95), (0, -.40, 1.15))

m.stance({'ship': dict(rot=(-4, 0, 0))})
flap = lambda a, z=0: both('wing', 0, a, z)
m.idle(96, 6, .05, {24: flap(-2), 48: flap(2), 72: flap(-1.5)})
m.fly('attack', 66, {
    10: {'ship': dict(rot=(-8, 46, -30), loc=(.30, .40, .22)), **flap(-6, 6)}, 20: {'ship': dict(rot=(8, -28, 12), loc=(-.12, -.05, .06)), **flap(4, -2)}, 27: {'ship': dict(rot=(4, 0, 0), loc=(0, -.22, .02)), **flap(2, -8)},
    32: {'ship': dict(rot=(-2, 0, 0), loc=(0, .06, .04)), **flap(-4, -5)}, 42: {'ship': dict(rot=(0, 0, 0), loc=(0, .02, .02)), **flap(0, -6)}, 53: {'ship': dict(rot=(-2, 5, 0), loc=(0, .06, .02)), **flap(-2, 0)},
}, jet={8: 2., 20: 1.9, 30: 1.5, 46: .9}, fxk={**{f'ring{i}': {16: 0, 28: 1.2, 40: 0} for i in (0, 1)}, **{f'beam{i}': {26: 0, 31: (.9, 1, .9), 40: (.8, 1, .8), 46: (.02, 1, .02), 47: 0} for i in (0, 1)}, 'hit': {29: 0, 35: 1, 43: 1.2, 51: 0}}, hit=31)
m.guard(56, extra={'mid': {**flap(0, -10), 'ship': dict(rot=(6, -20, 0), loc=(0, .15, .03))}, 'full': {**flap(3, -14), 'ship': dict(rot=(6, -26, 0), loc=(0, .17, .04))}})
m.arrive(52, extra={0: flap(-10, 14), 28: flap(-8, 8), 38: flap(4, -2)})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=8, yaw=24, pitch=6, zoom=1.3, fov=44))

"""Bombarque, Bomber of the Dawn Yard: one wide wing with a sawn edge behind, and three small suns in long canisters, each in an open bay. In the attack it climbs,
tips over and lets them sail down."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('bombarque', 'Bombarque, Bomber of the Dawn Yard', centre=(0, .1, 1.25), level=4, atk=1900, defense=1000, attribute='FIRE',
        lore='It carries three small suns and is gentle with every one of them, right up to the end. The crews say it hums on the way home.')
Z = 1.25
KX = (0, .28, .62, .98, 1.36, 2.06, 2.16)
FY = lambda x: np.interp(x, KX, (-1.12, -.96, -.62, -.30, .02, .62, .74))   # leading edge
BY = lambda x: np.interp(x, KX, (.98, .74, .92, .62, .86, .98, .80))         # the sawn edge behind
HH = lambda x: np.interp(x, KX, (.36, .34, .27, .20, .14, .055, .02))
DZ = lambda x: Z + .10 * (x / 2.1) ** 2
xs = np.unique(np.concatenate([np.linspace(-2.16, 2.16, 49), [s * k for k in KX for s in (1, -1)]]))


def sec(k):
    x = abs(-2.16 + 4.32 * k)
    f, b, h_ = FY(x), BY(x), HH(x) / 2
    c = b - f
    return [(f, 0), (f + min(.34, .22 * c + .02), h_), (b - min(.30, .24 * c + .02), h_ * .9), (b, .0), (b - min(.30, .24 * c + .02), -h_ * .9), (f + min(.34, .22 * c + .02), -h_)]


w = rail(np.stack([xs, 0 * xs, Z + 0 * xs], 1), sec, a=.010, b=.022)
w.v[:, 2] += .10 * (w.v[:, 0] / 2.1) ** 2
SUNS = [(0, -.10, .150, .84), (.60, .14, .120, .70), (-.60, .14, .120, .70)]    # x, y, radius, length


def wing(t):
    ax, y, up = np.abs(t.wx), t.wy, t.n[:, 2]
    s_ = y - .84 * ax
    top = np.abs(up) > .6
    iv = (t.soft(.15 - np.abs(ax - 1.52)) + t.soft(.020 - np.abs(ax - 1.31))) + t.soft(.055 - np.abs(s_ + .80)) * (ax < 1.25) * top
    steel(t, y, ax, NAVY, iv, t.soft(y - (BY(ax) - .17)) + t.soft(ax - 2.02), .31, .62, 5, bevels(t), line=.006, soot=np.clip((y - .60) * 1.5, 0, .6) * (ax < 1.1),
          lights=dots(t, ax, s_ + .97, .12, .012, .25) * (ax > .30) * (ax < 1.25) * (up > .1))
    t.paint('#7a1f22', t.soft(.010 - np.abs(ax - 1.75)))
    for x, yy, r, l in SUNS:                                                # the bays: a steel frame, hot paint round it
        d = -rbox(t.wx - x, y - yy, 2 * r + .10, l + .12, .05)
        t.paint(t.ramp(up, GUN), t.soft(.055 - d) * top)
        t.shade(.6, t.soft(.006 - np.abs(((y - yy) / .14) % 1 - .5) * .14) * t.soft(.05 - d) * top, '#05070c')
        t.paint('#05070c', t.soft(-d) * top)
        t.paint('#ffb861', np.clip(1 - np.abs(d) / .09, 0, 1) ** 2 * .45 * top)
    t.paint(AMBER, t.soft(.020 - np.hypot(ax - 2.02, y - .78)) * (up > 0))


m.put(w, art=wing)
for x, yy, r, l in SUNS:
    zz = DZ(abs(x)) + HH(abs(x)) / 2 - .02 + (.02 if x == 0 else 0)
    k = r / 3
    g = lathe([(0, -l / 2), (r * .55, -l / 2 + .01), (r * .9, -l / 2 + k), (r, -l / 2 + 2 * k), (r, l / 2 - 2 * k), (r * .9, l / 2 - k), (r * .55, l / 2 - .01), (0, l / 2)], 20, 1, 180)
    m.put(g.use(WARM).aim((x, yy, zz), (0, -1, 0), (0, 0, 1)), art=lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#c8681e'), (0, '#f0983c'), (.6, '#ffd08a'), (1, '#fff4de')])))
    for c in (-.36, 0, .36):
        m.hoop(r * .97, .030, r * .16, (x, yy + c * l, zz), (0, 1, 0))
    for c in (-.5, .5):                                                     # the end caps
        m.put(block((r * 1.7, .07, r * 1.7), .8, .02).move(x, yy + c * l, zz), art=lambda t: t.paint(t.ramp(t.n[:, 2], GUN)))

# the spine: a low hull before and behind the middle well, small windows, no more than that
f = keel([(-1.42, [(.012, Z + .02), (.03, Z), (.012, Z - .02)]), (-.92, [(.07, Z + .17), (.15, Z + .05), (.08, Z - .15)]), (-.64, [(.11, Z + .25), (.21, Z + .10), (.11, Z - .20)]), (-.56, [(.09, Z + .22), (.18, Z + .10), (.09, Z - .18)])], a=.008, b=.018)
m.put(f, art=lambda t: (steel(t, t.y, t.x, NAVY, t.soft(-t.y - .88 + np.abs(t.wx)) * t.soft(t.y + 1.22), t.soft(-t.y - 1.24), .22, .5, 7, bevels(t), line=.005), t.paint(AMBER, dots(t, t.y, t.wz - Z - .15, .070, .011, .1) * (np.abs(t.n[:, 0]) > .3) * t.soft(t.y + .84))))
b = keel([(.36, [(.09, Z + .22), (.18, Z + .10), (.10, Z - .17)]), (.44, [(.12, Z + .26), (.22, Z + .10), (.12, Z - .20)]), (.85, [(.10, Z + .22), (.20, Z + .09), (.10, Z - .17)]), (1.18, [(.06, Z + .13), (.12, Z + .05), (.06, Z - .09)])], a=.008, b=.018)
m.put(b, art=lambda t: (steel(t, t.y, t.x, NAVY, t.soft(.05 - np.abs(t.y - .60)), t.soft(t.y - .72), .22, .5, 8, bevels(t), line=.005, soot=np.clip((t.y - .8) * 2, 0, .7))))
for q in (1, -1):                                                           # small blades that hold the tips
    g = slab([(-.20, -.12), (.30, .24), (.32, .44), (-.16, .32)], thick=lambda x, y: .035, edge=.03)
    m.put(upright(g, (q * 2.06, .50, Z + .09), 12, q), art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(t.x - .19), None, .3, .4, 19, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005))
MB = m.barrel((.115, -.80, Z - .13), .030, .62, mirror=True, rings=1, glow=False)
m.drive((.34, .70, Z + .02), .115, .26, mirror=True)
m.drive((.94, .56, Z + .04), .090, .22, mirror=True)

for i, (x, yy, r, l) in enumerate(SUNS):
    c = A(x, yy, DZ(abs(x)) - .10)
    m.bone(f'fx_bomb{i}', c, c + A(0, -.2, 0), 'root')
    m.add(ball(.13, 16, 10).move(*c).use(WARM).paint('#fff0cc'), f'fx_bomb{i}')
    for R_, al in ((.20, .40), (.29, .18)):
        g = ball(R_, 16, 10).move(*c).use('fx').paint('#ffc070'); g.col[:, 3] = al
        m.add(g, f'fx_bomb{i}')
END = [(0, -5.7), (.95, -6.0), (-.95, -6.3)]
for i, (x, y) in enumerate(END):
    m.halo(f'hit{i}', (x, y, .75), .72, d=(0, 0, 1), c='#ffcf90', disc=.4)
    m.halo(f'wave{i}', (x, y, .66), 1.05, d=(0, 0, 1), c='#ffa050', w=.05, a=.6)
m.bubble((2.35, 1.55, .95), (0, .02, 1.28))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(110, 4.5, .06)
K = {12: {'ship': dict(rot=(-22, 30, -20), loc=(.10, .50, .42))}, 22: {'ship': dict(rot=(18, -8, 4), loc=(0, -.10, .55))}, 30: {'ship': dict(rot=(14, 0, 0), loc=(0, -.45, .48))},
     40: {'ship': dict(rot=(-6, 0, 0), loc=(0, -.30, .55))}, 54: {'ship': dict(rot=(-8, -10, 4), loc=(0, .16, .20))}}
for i, (f0, (x, y)) in enumerate(zip((19, 23, 27), END)):
    s0 = SUNS[i]
    dx, dy = x - s0[0], y - s0[1]
    for fr, v in {f0: dict(loc=(0, -.2, .25), scale=HID), f0 + 3: dict(loc=(0, -.5, .10), scale=1.), f0 + 9: dict(loc=(dx * .5, dy * .56, -.35), scale=1.1), f0 + 15: dict(loc=(dx, dy, -.55), scale=1.25), f0 + 18: dict(loc=(dx, dy, -.57), scale=HID)}.items():
        K.setdefault(fr, {})[f'fx_bomb{i}'] = v
m.fly('attack', 74, K, jet={9: 2., 22: .7, 34: 1.6, 54: .9},
      fxk={**{f'hit{i}': {33 + 4 * i: 0, 38 + 4 * i: 1, 46 + 4 * i: 1.2, 54 + 4 * i: 0} for i in range(3)}, **{f'wave{i}': {35 + 4 * i: 0, 43 + 4 * i: 1, 51 + 4 * i: 1.2, 58 + 4 * i: 0} for i in range(3)}}, hit=35)
m.guard(58, extra={'mid': {'ship': dict(rot=(-16, 6, 0), loc=(0, .15, .05))}, 'full': {'ship': dict(rot=(-22, 6, 0), loc=(0, .17, .06))}})
m.arrive(56)

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=6, yaw=30, pitch=30, zoom=1.12, fov=44, shift=(.06, 0)))

"""Tridorne, Battle Axe of the Dawn Yard: the whole bow is one curved blade and its edge burns. It does not fire at you, it comes down on you."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('tridorne', 'Tridorne, Battle Axe of the Dawn Yard', centre=(0, 0, 1.5), level=7, atk=2800, defense=2400, attribute='THUNDER',
        lore='The yard was asked for three warships and had steel for one. So it put an edge on that one.')
Z = 1.5
h = keel([(-1.95, [(.16, Z + .12), (.34, Z), (.16, Z - .12)]), (-.95, [(.11, Z + .21), (.23, Z + .01), (.11, Z - .19)]), (.35, [(.13, Z + .25), (.27, Z + .01), (.13, Z - .22)]), (1.75, [(.26, Z + .38), (.58, Z + .02), (.26, Z - .32)]), (2.55, [(.20, Z + .29), (.44, Z + .02), (.20, Z - .25)])], a=.011, b=.023)

def spine(t):
    y, ax = t.y, np.abs(t.wx)
    iv = t.soft(.12 - np.abs(y - .30)) + t.soft(.02 - np.abs(y - .10)) + t.soft(.10 - np.abs(y - 1.62))
    steel(t, y, t.x, NAVY, iv, t.soft(y - 1.95), .30, .80, 3, bevels(t), lights=(dots(t, y, t.wz - Z - .08, .09, .013, .25) + dots(t, y, t.wz - Z - .17, .09, .011, .5, 5)) * (np.abs(t.n[:, 0]) > .3) * t.soft(y - .55) * t.soft(1.45 - y))
    s_ = t.soft(.055 - ax) * (t.n[:, 2] > .85) * t.soft(.0 - y) * t.soft(y + 1.8)
    t.paint('#0a1424', s_); t.paint(ICE, s_ * t.soft(.022 - ax))
m.put(h, art=spine)
# the blade: rail across, its edge an arc that swings back to two horns
X0 = 2.15
xs = np.linspace(-X0, X0, 61)
u = lambda x: np.abs(x) / X0
FY = lambda x: -2.95 + 1.45 * u(x) ** 2.1                               # the edge
BY = lambda x: np.interp(u(x), (0, .12, .30, .55, .80, 1), (-1.05, -1.25, -1.72, -1.66, -1.52, -1.492))
HH = lambda x: np.interp(u(x), (0, .15, .5, 1), (.34, .27, .15, .012))
bl = rail(np.stack([xs, 0 * xs, Z + 0 * xs], 1), lambda k: (lambda x: (lambda f, b, h_: [(f, 0), (f + (b - f) * .42, h_), (b - (b - f) * .16, h_), (b, 0), (b - (b - f) * .16, -h_), (f + (b - f) * .42, -h_)])(FY(x), BY(x), HH(x) / 2))(-X0 + 2 * X0 * k), a=.007, b=.015)

def blade(t):
    ax, y = np.abs(t.wx), t.wy
    e = y - FY(t.wx)
    steel(t, e, ax, NAVY, t.soft(.10 - np.abs(e - .40)) * t.soft(1.75 - ax), None, .34, .7, 7, bevels(t))
    t.paint(t.ramp(np.abs(t.n[:, 2]), GUN), t.soft(.26 - e) * .9)
    t.paint('#0a101c', t.soft(.014 - np.abs(e - .27))); t.paint('#7a1f22', t.soft(.011 - np.abs(e - .545)) * t.soft(1.7 - ax))
    t.paint(ICE, np.clip(1 - e / .30, 0, 1) ** 1.6 * .9)
    t.paint(AMBER, dots(t, ax, e - .66, .12, .013, .2) * (t.n[:, 2] > .1) * t.soft(1.2 - ax) * t.soft(ax - .35))
m.put(bl, art=blade)
E = np.stack([xs, FY(xs) - .004, Z + 0 * xs], 1)
m.add(rail(E, lambda k: knife_(.10 * (1 - abs(2 * k - 1) ** 3) + .02, .05 * (1 - abs(2 * k - 1) ** 3) + .012), a=.002, b=.004).use(HOT).paint('#e4f4ff'), 'ship')
for w, al in ((.17, .18), (.32, .07)):
    g = tube(E[::3], w / 2, 8, 1).use('fx').paint(ICE); g.col[:, 3] = al
    m.add(g, 'ship')
m.core((0, -1.18, Z + .20), .23, d=(0, -.75, .66))
br = keel([(1.10, [(.06, Z + .50), (.10, Z + .46), (.16, Z + .28)]), (1.28, [(.08, Z + .66), (.13, Z + .60), (.22, Z + .30)]), (1.72, [(.07, Z + .64), (.12, Z + .58), (.22, Z + .32)]), (1.95, [(.04, Z + .50), (.07, Z + .47), (.16, Z + .32)])], a=.007, b=.015)
m.put(br, art=lambda t: (steel(t, t.y, t.x, GUN, t.soft(t.wz - Z - .59), None, .2, .5, 17, bevels(t) * .5), t.paint(AMBER, np.clip(sum(dots(t, np.where(np.abs(t.n[:, 1]) > .45, t.wx, t.wy), t.wz - Z - z, .055, .010, .35, i) for i, z in enumerate((.40, .47, .54))) * (np.abs(t.n[:, 2]) < .8), 0, 1))))
for q in (1, -1):
    f = slab([(0, -.55), (.62, .15), (1.15, 1.05), (1.20, 1.42), (.70, 1.10), (0, .72)], thick=lambda x, y: np.interp(x, (0, 1.2), (.10, .025)), edge=.07)
    m.put(upright(f, (q * .34, 1.75, Z + .10), 62, q), art=lambda t: steel(t, t.y - t.x, t.x, NAVY, t.soft(t.x - .60) - t.soft(.03 - np.abs(t.x - .72)), None, .3, .5, 19, worn(t)))
m.drive((.22, 2.48, Z + .02), .20, .40, mirror=True)
m.drive((0, 2.50, Z + .20), .11, .28)

# the cut: the light of the edge leaves the blade and flies on as one great crescent
CUT = A(0, -3.0, 1.15)
m.bone('fx_cut', CUT, CUT + A(0, -.3, 0), 'root')
arc = np.stack([E[::2, 0] * 1.05, E[::2, 1] - .10, 0 * E[::2, 0] + CUT[2]], 1)
taper = 1 - np.abs(np.linspace(-1, 1, len(arc))) ** 2.5
for r_, c, al in ((.05, '#ffffff', .95), (.13, '#9fd0ff', .45), (.26, '#3f7fe0', .20)):
    g = tube(arc, [(max(.012, r_ * q), max(.012, r_ * q * 2.2)) for q in taper], 8, 1).use('fx').paint(c); g.col[:, 3] = al
    m.add(g, 'fx_cut')
m.halo('hit', (0, -7.2, 1.4), 1.15, c=ICE, disc=.35)
m.halo('hit2', (0, -7.1, 1.4), 1.8, c=ICE, w=.05, a=.6)
m.halo('core', (0, -1.18, Z + .20), .42, d=(0, -.6, .8), parent='ship', c='#a8d4ff', w=.10, disc=.4, a=.5)
m.bubble((2.75, 2.5, 2.75), (0, .15, 2.35))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(140, 3, .05)
K = {12: {'ship': dict(rot=(-14, 18, -16), loc=(.12, .45, .20))}, 27: {'ship': dict(rot=(-62, 0, 0), loc=(0, .75, .85))}, 31: {'ship': dict(rot=(-58, 0, 0), loc=(0, .60, .90))},
     36: {'ship': dict(rot=(20, 0, 0), loc=(0, -.95, .55))}, 41: {'ship': dict(rot=(14, 0, 0), loc=(0, -.80, .45))}, 58: {'ship': dict(rot=(2, 4, 0), loc=(0, -.25, .15))}, 74: {'ship': dict(rot=(-2, -2, 0), loc=(0, .04, .04))}}
for f, v in {34: dict(loc=(0, -.6, .1), scale=HID), 36: dict(loc=(0, -1.1, 0), scale=.9), 43: dict(loc=(0, -3.6, .1), scale=1.12), 47: dict(loc=(0, -4.6, .15), scale=HID)}.items():
    K.setdefault(f, {})['fx_cut'] = v
m.fly('attack', 90, K, jet={8: 1.8, 26: .4, 35: 2.3, 50: 1.2}, fxk={'core': {12: 0, 29: 1.25, 37: .8, 50: 0}, 'hit': {39: 0, 45: 1, 55: 1.2, 66: 0}, 'hit2': {43: 0, 56: 1.1, 70: 0}}, hit=41)
m.guard(66, extra={'mid': {'ship': dict(rot=(44, 0, 0), loc=(0, .55, .85))}, 'full': {'ship': dict(rot=(56, 0, 0), loc=(0, .65, 1.10))}})
m.arrive(66)

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=8, yaw=36, pitch=22, zoom=1.06, fov=44, shift=(-.035, .03)))

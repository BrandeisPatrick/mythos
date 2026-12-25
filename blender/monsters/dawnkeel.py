"""Dawnkeel, Flagship of the Dawn Yard: the sign of the yard built as a ship. A broad hull with a deep keel, a bow gun and a broadside, three decks of lit windows,
and behind them the rising sun itself: a heavy arch that grows out of the hull, five rays, an engine at the end of each. In the attack the five fires hand
their light forward to the bow gun: one calm lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *
from math import cos, sin, radians

lines(1.7)
m = Ship('dawnkeel', 'Dawnkeel, Flagship of the Dawn Yard', centre=(0, .1, 1.45), level=8, atk=3000, defense=2700,
         lore='The yard laid one keel for every morning, and this was the last. Where it hangs above the horizon the night shift goes home, and nobody asks who won.')

h = hull([(-1.80, .44, 1.22, .26, .42), (-1.15, .78, 1.24, .38, .62), (-.2, .98, 1.32, .42, .74), (.75, .94, 1.46, .40, .62), (1.55, .62, 1.66, .30, .36)], nose=.22, tail=.10, n=2.7, m=1.6, N=58, K=34, B=16, lip=.08)


def deck(t):
    on = (t.x > 0) * 1.
    for q in (-.62, -.22, .18, .58):                                      # the ports of the broadside
        d = rbox(t.y - q, t.x - .375, .24, .15, .04)
        roof(t, t.soft(d) * on)
    windows(t, t.y, t.x - .235, .026, .066, seed=9, on=on * t.soft(t.y + 1.0) * t.soft(.90 - t.y))


m.put(h, art=livery(win=(-1.20, 1.15, .155, .026, .066), frames=(-.92, .92), belt=.075, extra=deck, spine=(-1.6, 1.1, .20, .46), coatfn=chevron(1.42, .9, (.14,), .05)))
m.eye((0, -1.62, 1.36), .27, pitch=24, lid=11, low=17, mood=17, hood=.75, stern=True)
for q in (-.62, -.22, .18, .58):
    p, n = h.at(q, .86)
    m.gun(p - A(.06, 0, .0), .95, d=(.94, -.30, .10), mirror=True)

# the bow gun: the keel itself runs out into it
bg = tube([(0, -.70, .86), (0, -1.45, .80), (0, -1.90, .84)], [(.34, .26), (.27, .25), (.17, .17)], 26, 6).use('bone').surface('smooth').paint(PEARL)


def mount(t):
    roof(t, np.ones(len(t.p), np.float32))
    coat(t, t.soft(.05 - np.abs(t.wy + 1.72)))
    t.light(.25, t.band(t.wy, -1.60, .04))


m.put(bg, art=mount)
bl = [(.10, 0), (.135, .02), (.135, .20), (.105, .24), (.098, .52), (.135, .56), (.135, .70), (.095, .71), (.075, .56), (0, .55)]


def barrel(t):
    t.paint(t.ramp(t.z, [(0, '#5a6078'), (.36, '#b9bcca'), (.50, '#e6c078'), (.58, '#d8783a'), (.68, '#5a4a9c')]))
    seam(t, t.band(t.z, .22, .03))


m.put(lathe(bl, 24, 1, 50).use('metal').surface('smooth').paint(STEEL).aim((0, -1.88, .84), (0, -1, .05), (0, 0, 1)), art=barrel)

# three upper decks, dark roofs, one row of small windows each
c1 = hull([(-.88, .34, 1.70, .26, .22), (-.35, .56, 1.73, .33, .28), (.50, .58, 1.82, .33, .28), (1.15, .38, 1.95, .24, .22)], nose=.28, tail=.14, n=2.5, m=1.6, N=40, K=24, B=8, lip=.06)
c2 = hull([(-.50, .24, 2.10, .21, .16), (-.10, .39, 2.13, .27, .18), (.50, .39, 2.21, .27, .18), (.98, .24, 2.31, .18, .16)], nose=.3, tail=.16, n=2.4, m=1.6, N=34, K=22, B=8, lip=.05)
c3 = hull([(-.14, .14, 2.46, .15, .12), (.14, .23, 2.49, .20, .13), (.52, .22, 2.55, .19, .13), (.80, .12, 2.62, .11, .1)], nose=.32, tail=.2, n=2.2, m=1.7, N=28, K=20, B=8, lip=.04)
m.put(c1, art=livery(win=(-.62, 1.0, .115, .026, .066), belt=.055, spine=(-.74, 1.1, .24, .34), mark=(-.60, .36)))
m.put(c2, art=livery(win=(-.30, .84, .100, .026, .066), belt=.05, spine=(-.42, .92, .15, .20)))
m.put(c3, art=livery(win=(-.02, .70, .085, .024, .066), belt=.045, num=('08', 0, .28, .20, PEARL_HI), spine=(-.02, .60, .20, .20)))

# the sun: a heavy arch out of the shoulders of the hull, five broad rays, an engine at the end of each
RX, RZ, C, TL = 1.16, 1.02, A(0, .98, 1.62), -24
arch = hoop((RX, RZ), [.95, .80, .74, .80, .74, .80, .95], .30, C, tilt=TL, seg=52, K=11, a0=-24, a1=204, tip=.04)
RM, CH = (RX + RZ) / 2, (.95, .80, .74, .80, .74, .80, .95)
RAYS = [-4, 43, 90, 137, 184]


def archart(t):
    pearl(t, .1)
    a = np.degrees(t.x / RM)
    e = t.y + np.interp(a, np.linspace(-114, 114, 7), CH) / 2               # from the front edge
    coat(t, t.soft(.20 - e))
    t.light(.4, t.band(e, .13, .05, .02))
    seam(t, t.band(e, .20, .024))
    windows(t, t.x, e - .28, .026, .070, seed=4, on=t.soft((88 - np.abs(a)) / 60) * (t.z > 0))
    roof(t, t.soft(np.minimum(e - .40, .62 - e)) * (t.z > 0) * t.soft((92 - np.abs(a)) * .02))


m.put(arch, art=archart)
# the one light of the flagship: the front rim of the sun is lit all along
rim = hoop((RX + .02, RZ + .02), .075, .10, C + A(0, -.40, .16), tilt=TL, seg=48, K=5, a0=4, a1=176, tip=.06)
rim.surf = None
q_ = np.abs(np.arctan2(rim.v[:, 0] - C[0], rim.v[:, 2] - C[2])) / 1.6
rim.col[:, :3] = mix('#fff0c0', '#ff9a34', np.clip(q_, 0, 1))
m.add(rim.use(GLOW), 'ship')
k = radians(TL)
tilt = lambda p: A(p[0], p[1] * cos(k) - p[2] * sin(k), p[1] * sin(k) + p[2] * cos(k)) + C
for i, q in enumerate(RAYS):
    u = lambda r: tilt(A(cos(radians(q)) * (RX + r), .10, sin(radians(q)) * (RZ + r)))
    side = unit(tilt(A(-sin(radians(q)), 0, cos(radians(q)))) - C)
    big = i == 2
    L = .60 if big else .52
    # broad where it leaves the arch, narrower at the engine: a ray, flat towards the viewer
    ray = wing([u(-.10), u(L * .5), u(L)], [(.27, .27), (.21, .21), (.15, .15)], [.20, .15, .12], along=side, up=(0, -1, .3), tip=0, N=12, K=11)

    def rayart(t):
        pearl(t, .3)
        coat(t, t.soft(.72 * np.interp(t.x, (0, .7), (.27, .15)) - np.abs(t.y)))
        t.light(.35, t.soft(.02 - np.abs(t.y)))
    m.put(ray, art=rayart)
    m.engine(u(L) + A(0, .10, 0), .235 if big else .205, .66, d=(0, .99, .10), nose=True)
m.engine((0, 1.60, 1.66), .25, .50, plume=.8)

# effects
TIP = (0, -2.60, .88)
m.beam('lance', TIP, (0, -7.0, 1.55), .26)
m.halo('g0', (0, -2.72, .89), .40, w=.12, disc=.25)
m.halo('g1', (0, -3.0, .92), .72, w=.07, a=.7)
m.halo('hit', (0, -6.9, 1.55), 1.0, c='#ffcf90', disc=.35)
m.halo('hit2', (0, -6.8, 1.55), 1.5, c='#ffb060', w=.05, a=.6)
m.halo('sun', tuple(C + A(0, -.55, .10)), 1.25, d=(0, -1, .42), parent='ship', c='#ffc878', w=.05, a=.75, disc=.10)
m.bubble((2.25, 2.85, 2.0), (0, -.10, 1.80))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(130, 2.2, .05)
m.fly('attack', 88, {
    16: {'ship': dict(rot=(-9, 30, -24), loc=(.18, .45, .20))},
    30: {'ship': dict(rot=(2, -13, 7), loc=(0, .24, .10))},
    39: {'ship': dict(rot=(4, 0, 0), loc=(0, .10, .05))},
    45: {'ship': dict(rot=(2, 0, 0), loc=(0, .30, .06))},
    61: {'ship': dict(rot=(1, 2, 0), loc=(0, .22, .04))},
    76: {'ship': dict(rot=(0, 0, 0), loc=(0, .06, 0))},
}, jet={16: .5, 28: 1.7, 40: .7, 46: 1.5, 62: 1.}, lid={16: 10, 32: 8, 43: -6, 62: -2, 74: 0}, look={16: (0, 12), 32: (0, 0)},
    fxk={'sun': {14: 0, 28: 1, 34: 1.04, 42: 0}, 'g0': {28: 0, 40: 1.15, 58: .9, 66: 0}, 'g1': {32: 0, 44: 1.1, 56: .8, 64: 0},
         'lance': {37: 0, 43: (.75, 1, .75), 50: (1, 1, 1), 57: (.9, 1, .9), 65: (.02, 1, .02), 66: 0}, 'hit': {41: 0, 48: 1, 58: 1.1, 68: 0}, 'hit2': {44: 0, 54: 1, 66: 1.15, 73: 0}}, hit=43)
m.guard(66)
m.arrive(66)

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='idle', frame=0, yaw=30, pitch=18, zoom=1.2))

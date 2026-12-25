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
    for q in (-.52, .30):   # the ports of the broadside
        d = rbox(t.y - q, t.x - .375, .40, .20, .05)
        roof(t, t.soft(d) * on)
    windows(t, t.y, t.x - .235, .026, .066, seed=9, on=on * t.soft(t.y + 1.0) * t.soft(.90 - t.y))


m.put(h, art=livery(win=(-1.20, 1.15, .155, .026, .066), frames=(-.92, .92), belt=.075, extra=deck, spine=(-1.6, 1.1, .20, .46), coatfn=chevron(1.42, .9, (.14,), .05)))
m.helm((0, -1.50, 1.44), .92, .60, .54, slope=30, line=3, gap=12, droop=.20, hood=.80,
       horns=[([(.34, -.15, .62), (.66, .38, 1.12), (.88, 1.05, 1.52), (.94, 1.90, 1.86)], .20, .08), ([(.56, -.08, .30), (1.02, .40, .62), (1.34, .98, .92), (1.52, 1.70, 1.22)], .19, .08),
              ([(.66, -.02, -.12), (1.14, .36, -.02), (1.48, .85, .14), (1.70, 1.42, .40)], .16, .07)],
       crest=([(0, -.30, .90), (0, .20, 1.30), (0, .85, 1.62)], .17, .07))

# the shoulders: two great plates that sweep back from the bow; they carry the width of the ship
sh = wing([(.48, -.72, 1.42), (1.12, -.50, 1.66), (1.66, .14, 1.98), (1.98, 1.10, 2.30)], [(.30, .40), (.46, .50), (.34, .40), (.05, .06)], [.20, .22, .15, .04], along=(-.45, .85, 0), tip=.06, root=.14, N=36, K=14)


def shoulder(t):
    pearl(t)
    e = t.x
    roof(t, t.soft(np.minimum(np.minimum(e - .30, 1.55 - e), .13 - np.abs(t.y - .02))) * (t.n[:, 2] > .15))
    coat(t, t.soft(-t.y - .30 + .05 * e + .10 * np.maximum(e - 1.0, 0) * 2))
    coat(t, t.soft(e - 1.95))
    t.light(.4, t.band(t.y, -.33 + .05 * e, .035) * (e < 1.2))


m.put(sh, mirror=True, art=shoulder)
for q in (-.52, .30):
    p, n = h.at(q, .86)
    d = unit(A(.94, -.30, .10))
    m.gun(p - d * .36, 1.75, d=d, mirror=True)

# the bow gun: the keel itself runs out into it
bg = tube([(0, -.70, .86), (0, -1.45, .80), (0, -1.90, .84)], [(.34, .26), (.27, .25), (.17, .17)], 26, 6).use('bone').surface('smooth').paint(PEARL)


def mount(t):
    roof(t, np.ones(len(t.p), np.float32))
    coat(t, t.soft(.05 - np.abs(t.wy + 1.72)))
    t.light(.25, t.band(t.wy, -1.60, .04))


m.put(bg, art=mount)
bl = [(.12, 0), (.165, .02), (.165, .24), (.125, .29), (.112, .78), (.165, .84), (.165, 1.02), (.115, 1.03), (.09, .86), (0, .85)]


def barrel(t):
    t.paint(t.ramp(t.z, [(0, '#5a6078'), (.5, '#b9bcca'), (.72, '#e6c078'), (.86, '#d8783a'), (1.0, '#5a4a9c')]))
    seam(t, t.band(t.z, .22, .03))


m.put(lathe(bl, 24, 1, 50).use('metal').surface('smooth').paint(STEEL).aim((0, -1.88, .84), (0, -1, .05), (0, 0, 1)), art=barrel)

# three upper decks, dark roofs, one row of small windows each
c1 = hull([(-.88, .34, 1.70, .26, .22), (-.35, .56, 1.73, .33, .28), (.50, .58, 1.82, .33, .28), (1.15, .38, 1.95, .24, .22)], nose=.28, tail=.14, n=2.5, m=1.6, N=40, K=24, B=8, lip=.06)
c2 = hull([(-.50, .24, 2.10, .21, .16), (-.10, .39, 2.13, .27, .18), (.50, .39, 2.21, .27, .18), (.98, .24, 2.31, .18, .16)], nose=.3, tail=.16, n=2.4, m=1.6, N=34, K=22, B=8, lip=.05)
m.put(c1, art=livery(win=(-.62, 1.0, .115, .026, .066), belt=.055, spine=(-.74, 1.1, .24, .34), mark=(-.60, .36)))
m.put(c2, art=livery(win=(-.30, .84, .100, .026, .066), belt=.05, spine=(-.42, .92, .20, .24), num=('08', 0, -.18, .22, PEARL_HI)))
SUN = A(0, .46, 2.76)
m.bone('fx_sunball', SUN, SUN + A(0, 0, .3), 'ship'); m.lit.append('fx_sunball')     # the one gem of the flagship: the morning he carries
g = ball(.27, 30, 18)
g.col[:, :3] = mix('#ff9a30', '#fff6d8', smoothstep(-g.v[:, 1] * .5 + g.v[:, 2] * .8 + .10, 0, .27))
m.add(g.move(*SUN).use(GLOW), 'fx_sunball')
for r, a_ in ((.34, .30), (.42, .14)):
    m.add(ball(r, 24, 14).move(*SUN).use('fx').paint('#ffb050', alpha=a_), 'fx_sunball')
for q in (1, -1):                                                       # it rests in two claws of the upper deck
    for y0, y1 in ((.12, .24), (.80, .68)):
        c = wing([(q * .20, y0, 2.36), (q * .37, y0 * .8 + .09, 2.60), (q * .33, (y0 + y1) / 2, 2.92)], [(.10, .10), (.075, .075), (.012, .012)], [.075, .06, .02], tip=.08, N=14, K=8)
        m.put(c, art=lambda t: (pearl(t), coat(t, t.soft(t.x - .40))))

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
    tip = 1.32 if big else 1.12
    # broad where it leaves the arch, narrower at the engine: a ray, flat towards the viewer
    back = A(0, .55, 0)
    ray = wing([u(-.10), u(L * .6), u(tip * .8) + back * .45, u(tip) + back], [(.30, .30), (.27, .27), (.13, .13), (.015, .015)], [.22, .16, .10, .03], along=side, up=(0, -1, .3), tip=.05, N=22, K=10)

    def rayart(t):
        pearl(t, .3)
        coat(t, t.soft(.66 * np.interp(t.x, (0, .5, 1.05, 1.5), (.30, .27, .12, .0)) - np.abs(t.y)))
        coat(t, t.soft(t.x - 1.02))
        t.light(.35, t.soft(.02 - np.abs(t.y)))
    m.put(ray, art=rayart)
    m.engine(u(L * .55) + A(0, .34, .02), .235 if big else .205, .60, d=(0, .99, .10))
m.engine((0, 1.60, 1.66), .25, .50, plume=.8)

# effects
TIP = (0, -2.92, .90)
m.beam('lance', TIP, (0, -7.0, 1.55), .26)
m.halo('g0', (0, -3.02, .91), .42, w=.12, disc=.25)
m.halo('g1', (0, -3.3, .94), .75, w=.07, a=.7)
m.halo('hit', (0, -6.9, 1.55), 1.0, c='#ffcf90', disc=.35)
m.halo('hit2', (0, -6.8, 1.55), 1.5, c='#ffb060', w=.05, a=.6)
m.halo('sun', tuple(C + A(0, -.55, .10)), 1.25, d=(0, -1, .42), parent='ship', c='#ffc878', w=.05, a=.75, disc=.10)
m.bubble((2.45, 3.1, 2.25), (0, -.15, 1.95))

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
    m.finish(ao=.4, card=dict(clip='attack', frame=15, yaw=0, pitch=9, zoom=1.36, fov=42, shift=(-.11, -.03)))

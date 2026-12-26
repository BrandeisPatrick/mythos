"""Gobrilith, Catapult of the Dark Slope: the goblin shark. A flat shovel of a snout, skin so thin that the blood shows rosy through it, and jaws that leave the face to fetch their prey."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#3352b8', '#141c5a', '#8aa2ea')

ROSE, PALE = '#f59aa8', '#ffe3e4'
hull = Hull([(-1.72, 1.20, .10, .022, .020, 2.6), (-1.45, 1.175, .165, .042, .032, 2.5), (-1.18, 1.14, .195, .080, .055, 2.3), (-.96, 1.11, .20, .135, .10, 2.1), (-.70, 1.08, .235, .19, .17, 2),
             (-.32, 1.06, .285, .245, .24, 2.05), (.08, 1.06, .275, .235, .24, 2), (.5, 1.07, .205, .19, .17, 2), (.95, 1.09, .125, .125, .10, 2), (1.45, 1.12, .06, .07, .055, 2)], nose=.20)
m = Shark('gobrilith', 'Gobrilith, Catapult of the Dark Slope', hull, [-.56, -.24, .08, .42, .76, 1.08, 1.45], jaw=dict(y0=-1.12, y1=-.74, w=.165, fade=.6), fore=(-1.12,),
          type='Goblin Shark', level=4, atk=1600, defense=1500, accent='#ff6a3a', range='melee', reach=3.6,
          lore='Fishermen measured how near one may come to it. The figure has been corrected twice, both times by their widows.')
m.style = dict(yaw=5, tail=11, curve=41, droop=-2.5, lag=.6, gape=17, fins=dict(pec1=1.2, pec2=1.6))


LIGHTS = [(-.12, -.62, .026), (.13, -.50, .017), (.20, -.72, .012), (-.20, .08, .020), (-.05, .30, .012), (.17, .22, .028), (.10, .52, .015), (-.12, .62, .022), (.03, .82, .012), (.07, 1.02, .018), (-.05, 1.16, .010)]


def deep(t, back):
    """The back is the deep sea: nearly black at the ridge, and in it a few lights of its own, each with a soft halo. The snout is the lantern it hunts by."""
    y, seen = t.y, smoothstep(t.n[:, 2], .1, .35) * back
    t.shade(.80, smoothstep(t.x, .38, .80) * back * smoothstep(y, -1.12, -.80), '#0a1040')
    for lx, ly, r in LIGHTS:
        d = np.hypot(t.wx - lx, y - ly)
        t.light(.55, np.exp(-(d / (r * 2.6)) ** 2) * seen, '#4fd0ff')
        t.paint('#dffaff', t.soft(r - d) * seen).raise_(.004, t.soft(r - d) * seen)
    g = smoothstep(-y, 1.10, 1.66)
    t.paint(t.ramp(g, [(0, ROSE), (.45, '#ffb27a'), (1, '#ffe39a')]), smoothstep(-y, 1.02, 1.30))
    for c in (1.26, 1.42, 1.56):
        t.light(.45, np.exp(-((-y - c + .9 * t.wx ** 2) / .014) ** 2) * (t.x > 0), '#fff6d8')


def blood(t, back):
    """The rosy glow of the thin skin: on the snout, around the jaws and the gills, and in broad branches along the flank."""
    y, v = t.y, t.x
    g = np.maximum(smoothstep(-y, 1.02, 1.36) * (1 - .55 * smoothstep(v, .5, .95)), .8 * np.exp(-((y + .50) / .20) ** 2) * smoothstep(-v, -.45, .15))
    t.paint(ROSE, g * .92 * back)
    deep(t, back)
    q = np.zeros(len(y), np.float32)
    for i in range(5):              # vessels: they leave the side line and lean back
        c = -.18 + i * .27
        u = np.clip((v + .10) / .62, 0, 1)
        d = np.abs(y - c - .20 * u - .025 * np.sin(u * 7 + i)) - .014 * (1 - .7 * u)
        q = np.maximum(q, t.soft(-d, .006) * (v > -.10) * (v < .52))
    t.paint('#e8788e', q * .75 * back).raise_(.003, q * back)
    p, k = t.spots(.075, .008, 4, on='w', vary=.6)
    t.shade(.55, p * (k > .3) * smoothstep(-y, 1.0, 1.15), '#8a2348')


skin = coat(line=lambda y: -.10 + .05 * np.sin(y * 5), wobble=.07, every=.2, belly=PALE, pattern=blood, gill=dict(y=-.50, step=.046, low=-.46, high=.30, width=.017),
            mark=dict(at=(0, -.22), size=.28), seam=(-.2, 1.35, .20), eyes=(*hull.at(-.90, .42)[0], .034), nose=(-1.06, -.35, .04))
m.body(skin, fine=.028, coarse=.052, cols=56, up=.07, down=.05, head=-.45, inset=.032, chin=.06)
m.gums(.015, colour='#e8607a')
m.teeth((15, 14), (.085, .080), wide=.34, thick=.30, lean=.35, hook=.45)
m.eye(-.90, .42, .036, brow=20, sink=.70)

pec = m.finbones('pec', [(.23, -.14, .98), (.48, .02, .90), (.68, .16, .86)], 'chest')
rosy = lambda t, e: t.paint(ROSE, smoothstep(t.x + .25 * t.y, .62, 1.0) * .8)
paddle = dict(top='#3f62c8', dark='#22348c', rays=1, pattern=rosy)
m.fin('pec', [(.18, -.22, 1.00), (.40, -.14, .94), (.62, .00, .89), (.73, .15, .87)], [(.18, .14, 1.0), (.34, .24, .95), (.52, .29, .90), (.67, .28, .87)], .06, finish_fin(under=PALE, tip=CORAL, tip_at=.86, **paddle), pec, mirror=True)
d1 = m.finbones('dors', [(0, .16, 1.27), (0, .30, 1.44)], 'chest', '')
m.fin('dors', [(0, -.02, 1.27), (0, .12, 1.43), (0, .27, 1.53)], [(0, .34, 1.24), (0, .34, 1.36), (0, .38, 1.50)], .055, finish_fin(tip=CORAL, tip_at=.74, **paddle), d1)
m.fin('dors2', [(0, .66, 1.22), (0, .77, 1.34), (0, .89, 1.42)], [(0, .95, 1.18), (0, .93, 1.27), (0, .97, 1.40)], .045, finish_fin(tip=CORAL, tip_at=.74, **paddle))
m.fin('pelv', [(.09, .46, .95), (.24, .56, .87), (.31, .68, .83)], [(.07, .74, .98), (.19, .74, .89), (.29, .77, .83)], .04, finish_fin(under=PALE, **paddle), mirror=True)
fl = [m.bone('flukeU', (0, 1.38, 1.14), (0, 1.86, 1.34), m.tail[-1]), m.bone('flukeL', (0, 1.38, 1.08), (0, 1.55, .98), m.tail[-1])]
m.fin('fluke', [(0, 1.50, .90), (0, 1.36, .98), (0, 1.22, 1.08), (0, 1.40, 1.22), (0, 1.74, 1.38), (0, 2.14, 1.50)], [(0, 1.58, .90), (0, 1.60, .99), (0, 1.66, 1.06), (0, 1.80, 1.13), (0, 2.00, 1.24), (0, 2.20, 1.43)],
      .07, finish_fin(both_ends=True, tip=CORAL, tip_at=.86, **paddle), fl, both_ends=True, spread=.38)
m.style['soft'] = [('flukeU', 4.2, 13), ('flukeL', 4.0, 6)]
m.style['hold'] = {'head': (-4, 0, 0), 'snout1': (-3, 0, 0)}

pool(m, .85)
m.bone('fx_bite', (0, -2.85, 1.3), (0, -2.85, 1.6), 'root')
for q in (1, -1):
    m.add(crescent(.48, .74, 25, 155, seg=28).scale(1, 1, q).rot(14 * q, 0, 0).move(0, -2.85, 1.3), 'fx_bite')
m.bone('fx_ring', (0, -2.4, 1.1), (0, -2.4, 1.4), 'root')
m.add(hoop(.42, .10, .10, waves=5, amp=.02, seg=44).rot(90, 0, 0).move(0, -2.4, 1.24), 'fx_ring')
m.bone('fx_splash', (0, -2.95, 1.3), (0, -2.95, 1.6), 'root')
m.add(drops(12, .6, (.018, .042), 5, shape=lambda r: (lambda a: A(math.cos(a) * r.uniform(.3, .8), r.uniform(-.4, .1), math.sin(a) * r.uniform(.3, .8)))(r.uniform(0, 6.28))).move(0, -2.95, 1.3), 'fx_splash')

m.stance({})
Z = (0, 0, 0)
m.swim('idle', 78, cycles=1, loop=True)
H = 26          # it lies level and still like a thing on the sea floor; then both jaws leave the face, bite, and are drawn in again with what they hold
OUT = [(0, 0), (11, -.03), (17, -.06), (19, -.04), (20, .10), (21, .36), (22, .64), (23, .88), (24, 1.08), (25, 1.22), (H, 1.30), (H + 2, 1.30), (H + 5, 1.14), (H + 9, .72), (H + 14, .26), (H + 18, .04), (H + 22, 0), (64, 0)]
FAT = [(f, (1 + .10 * k, 1 + .55 * k, 1 + .75 * k)) for f, k in ((0, 0), (19, 0), (21, .4), (24, 1), (H + 4, 1), (H + 10, .6), (H + 16, .1), (H + 21, 0), (64, 0))]        # deeper and longer, hardly wider: from above it must not look like a plank
shake = lambda a: [(H + 13, 0), (H + 16, a), (H + 19, -a), (H + 22, a * .7), (H + 25, -a * .4), (H + 28, 0)]
nod = lambda *k: [(f, (x, 0, 0)) for f, x in k]
yaw_ = lambda pre, a: pre + [(f, (0, 0, x)) for f, x in shake(a)] + [(64, Z)]
fly = lambda d: [(f, (0, -k, d * k)) for f, k in OUT]
m.swim('attack', 64, {
    'body': dict(loc=[(0, Z), (10, (0, .25, -.12)), (20, (0, -.50, -.06)), (22, (0, -.62, -.04)), (23, (0, -.60, -.04)), (H, (0, -.42, -.03)), (H + 3, (0, -.44, -.02)), (H + 9, (0, -.30, .0)), (H + 14, (0, -.16, .02)), (54, (0, -.05, .03)), (64, Z)],
                 rot=[(0, Z), (10, (6, 0, 0)), (20, (2, 0, 0)), (23, (3, 0, 0)), (H, (-2, 0, 0)), (H + 4, (-1, 0, 0)), (H + 14, (2, 0, 0)), (64, Z)]),
    'head': dict(rot=yaw_(nod((0, 0), (10, 9), (18, 5), (20, 6), (H, 1), (H + 4, 0), (H + 10, 0)), 13)), 'neck': dict(rot=yaw_(nod((0, 0), (10, 5), (18, 3), (20, 4), (H, 0), (H + 10, 0)), 8)),
    'snout1': dict(rot=nod((0, 0), (18, 0), (20, 2), (23, -22), (H + 5, -20), (H + 12, -6), (H + 18, 0), (64, 0))),          # the snout tips up and makes room
    'jaw': dict(rot=nod((0, 0), (10, -14), (18, -14), (20, 8), (21, 34), (23, 58), (24, 60), (25, 54), (H, 34), (H + 1, 6), (H + 2, -3), (H + 4, -5), (H + 12, -5), (H + 18, -8), (H + 24, 0), (64, 0)), loc=fly(-.10), scale=FAT),
    'gum': dict(rot=nod((0, 0), (19, 0), (21, -20), (23, -36), (25, -36), (H, -24), (H + 1, 0), (H + 2, 9), (H + 12, 4), (H + 20, 0), (64, 0)), loc=fly(-.10), scale=FAT),
    **{b: dict(rot=[(0, Z), (10, (0, 0, 7 if i < 3 else -7)), (15, (0, 0, -5 if i < 3 else 6)), (20, (0, 0, 2)), (23, Z), (H, (3, 0, 0)), (H + 6, (-2, 0, 0)), (H + 16, (0, 0, 5)), (H + 20, (0, 0, -5)), (H + 26, Z), (64, Z)]) for i, b in enumerate(m.tail)},
    'pec1.L': dict(rot=[(0, Z), (10, (0, -8, 0)), (21, (0, -4, 0)), (H, (0, 26, 22)), (H + 6, (0, 22, 16)), (H + 18, Z), (64, Z)]), 'pec1.R': dict(rot=[(0, Z), (10, (0, 8, 0)), (21, (0, 4, 0)), (H, (0, -26, -22)), (H + 6, (0, -22, -16)), (H + 18, Z), (64, Z)]),        # it brakes with both fins
    'fx_bite': dict(scale=[(0, 0), (64, 0)]), 'fx_ring': dict(scale=[(0, 0), (64, 0)]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 4, .8), (H + 10, 1.1), (H + 14, 0), (64, 0)], loc=[(0, Z), (H, Z), (H + 14, (0, .1, -.4)), (64, (0, .1, -.4))]),
}, cycles=2, gain=[(0, 1), (10, .5), (21, .1), (H, .1), (44, .6), (64, 1)], extra=range(65), step=1, hit=H, rear=[(0, 1), (9, .30), (16, .06), (20, 0), (H + 12, 0), (H + 22, .5), (60, 1), (64, 1)])
guard(m, 56, turn=32, roll=10, R=1.1, at=(0, -.5, 1.05))
rise(m, 62, z=2.2, back=.4)

if __name__ == '__main__':
    m.done(clip='attack', frame=23, yaw=48, pitch=12, water=False)

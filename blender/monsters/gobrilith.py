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
m.style = dict(sweep=.10, waves=.92, nose=.18, gape=17, fins=dict(pec1=1.2, pec2=1.6))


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
m.cruise(None, 32, amp=1.1, jaw=-12)
# rest: it drifts. It sinks, nose down, the fins hanging; down there the jaws shoot out a little way and snap back; then one single stroke lifts it, nose up, and it hangs still again
nip = lambda d: [(f, (0, -k, d * k)) for f, k in ((0, 0), (40, 0), (43, -.03), (47, .30), (50, .32), (55, .06), (59, 0), (138, 0))]
m.rest(138, [(0, 0), (58, .01), (64, .07), (80, .68), (98, 1), (138, 1)], [(0, .10), (56, .12), (66, .8), (84, .8), (102, .16), (138, .10)],
       body=[(0, 0, .02, .12, 0, 0, 0), (22, 0, .0, .0, 12, 0, 0), (42, 0, -.04, -.30, 19, 3, 0), (58, 0, .0, -.34, 18, 2, 0), (74, 0, -.10, -.10, -4, 0, 0), (92, 0, -.12, .26, -14, 0, 0), (112, 0, -.03, .24, -6, 0, 0), (138, 0, .02, .12, 0, 0, 0)],
       fins=[(0, 6, 0), (30, 24, -6), (58, 24, -6), (74, -4, 12), (94, 4, 0), (138, 6, 0)],
       jaw=dict(rot=[(0, (-6, 0, 0)), (40, (-6, 0, 0)), (46, (30, 0, 0)), (49, (14, 0, 0)), (52, (-14, 0, 0)), (60, (-10, 0, 0)), (74, (-6, 0, 0)), (138, (-6, 0, 0))], loc=nip(-.10)), gum=dict(loc=nip(-.10)))
H = 26          # it drifts up and bends itself like a bow; one lash of the tail throws the whole body at him, and out of the lunge the jaws are flung further still, bite, and slide home with a jerk that throws it back
OUT = [(f, .66 * k) for f, k in ((0, 0), (11, -.03), (17, -.06), (19, -.04), (20, .10), (21, .36), (22, .64), (23, .88), (24, 1.08), (25, 1.22), (H, 1.30), (H + 2, 1.30), (H + 5, 1.20), (H + 8, .92), (H + 10, .58), (H + 12, .20), (H + 13, .02), (H + 14, -.05), (H + 17, 0), (64, 0))]
FAT = [(f, (1 + .10 * k, 1 + .22 * k, 1 + .60 * k)) for f, k in ((0, 0), (19, 0), (21, .4), (24, 1), (H + 7, 1), (H + 10, .7), (H + 13, .1), (H + 15, 0), (64, 0))]        # deeper and longer, hardly wider: from above it must not look like a plank
nod = lambda *k: [(f, (x, 0, 0)) for f, x in k]
back = lambda a: nod((0, 0), (9, a * .3), (19, a * .2), (H, a * .1), (H + 11, a * .2), (H + 13, -a * .3), (H + 16, -a * .7), (H + 20, a * .15), (H + 24, 0), (H + 28, 0), (64, 0))
fly = lambda d: [(f, (0, -k, d * k)) for f, k in OUT]
m.swim('attack', 64, [m.bend((0, 0), (9, 34), (16, 74), (18, 74), (23, -44), (H + 1, -16), (H + 5, 0), (H + 11, 8), (H + 16, 46), (H + 23, -12), (H + 30, 0), (64, 0), lag=.8, front=.6), {
    'body': dict(loc=[(0, Z), (9, (0, .25, -.10)), (17, (0, .48, -.12)), (19, (0, .35, -.11)), (22, (0, -.60, -.06)), (H, (0, -1.25, -.02)), (H + 5, (0, -1.34, -.02)), (H + 10, (0, -1.28, -.02)), (H + 13, (0, -.95, .02)), (H + 18, (0, -.55, .06)), (H + 24, (0, -.48, .02)), (60, (0, -.04, .0)), (64, Z)],
                 rot=[(0, Z), (9, (4, 0, 0)), (19, (3, 0, 0)), (22, (5, 0, 0)), (H, (-1, 0, 0)), (H + 11, (3, 0, 0)), (H + 13, (-5, 0, 0)), (H + 17, (-13, 0, 0)), (H + 22, (3, 0, 0)), (H + 27, (-1, 0, 0)), (64, Z)]),
    'head': dict(rot=back(18)), 'neck': dict(rot=back(12)),
    'snout1': dict(rot=nod((0, 0), (18, 0), (20, 2), (23, -22), (H + 8, -20), (H + 12, -8), (H + 14, 4), (H + 18, 0), (64, 0))),          # the snout tips up and makes room
    'jaw': dict(rot=nod((0, 0), (10, -14), (18, -14), (20, 8), (21, 34), (23, 58), (24, 60), (25, 54), (H, 34), (H + 1, 6), (H + 2, -3), (H + 4, -5), (H + 12, -5), (H + 15, -12), (H + 18, 14), (H + 21, -12), (H + 24, 6), (H + 28, -4), (64, 0)), loc=fly(-.10), scale=FAT),
    'gum': dict(rot=nod((0, 0), (19, 0), (21, -20), (23, -36), (25, -36), (H, -24), (H + 1, 0), (H + 2, 9), (H + 10, 4), (H + 14, 0), (64, 0)), loc=fly(-.10), scale=FAT),
    **{f'pec1.{s}': dict(rot=[(0, Z), (10, (0, -8 * q, 0)), (21, (0, -4 * q, 0)), (H, (0, 26 * q, 22 * q)), (H + 10, (0, 22 * q, 16 * q)), (H + 16, (0, -14 * q, -4 * q)), (H + 22, (0, 5 * q, 3 * q)), (H + 28, Z), (64, Z)]) for s, q in (('L', 1), ('R', -1))},        # it braces itself with both fins, until it is thrown back
    'fx_bite': dict(scale=[(0, 0), (64, 0)]), 'fx_ring': dict(scale=[(0, 0), (64, 0)]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 4, .8), (H + 10, 1.1), (H + 14, 0), (64, 0)], loc=[(0, Z), (H, Z), (H + 14, (0, .1, -.4)), (64, (0, .1, -.4))]),
}], strokes=[(0, 0), (12, .45), (19, .5), (H, 1.12), (H + 12, 1.25), (64, 2)], gain=[(0, 1), (12, .4), (19, .3), (24, .7), (H + 3, .4), (H + 14, .35), (54, .9), (64, 1)], extra=range(65), step=1, hit=H, rear=[(0, 1), (8, .25), (13, 0), (H + 16, 0), (H + 28, .5), (60, 1), (64, 1)])
guard(m, 56, turn=32, roll=10, R=1.1, at=(0, -.5, 1.05))
E = 62          # the entrance: first the jaws alone, shot up out of the water; they reach over the edge of the card, bite into the floor, and drag the rest of the shark out flat after them
REACH = [(0, 0), (7, 0), (9, .45), (12, 1.10), (16, 1.15), (22, 1.05), (26, .86), (28, .82), (33, .42), (35, .36), (39, .03), (42, 0), (E, 0)]
SWELL = [(f, (1 + .10 * k, 1 + .55 * k, 1 + .75 * k)) for f, k in ((0, 0), (7, 0), (12, 1), (24, 1), (33, .5), (39, 0), (E, 0))]
m.swim('summon', E, {
    'body': dict(rot=[(0, (-84, 0, 0)), (12, (-82, 0, 0)), (17, (-66, 0, 0)), (22, (-50, 0, 0)), (27, (-38, 0, 5)), (33, (-20, 0, -5)), (39, (-6, 0, 3)), (43, (4, 0, 0)), (49, (-9, 0, 0)), (56, (2, 0, 0)), (E, Z)],
                 loc=[(0, (0, .3, -3.0)), (7, (0, .3, -2.65)), (12, (0, .35, -2.45)), (17, (0, .50, -1.50)), (22, (0, .55, -.98)), (26, (0, .38, -.92)), (28, (0, .36, -.92)), (33, (0, .08, -.78)), (35, (0, .05, -.76)), (39, (0, -.16, -.62)), (43, (0, -.20, -.58)), (50, (0, -.06, -.06)), (55, (0, 0, .06)), (E, Z)]),
    'neck': dict(rot=nod((0, 0), (12, 0), (17, 16), (22, 28), (27, 20), (33, 12), (39, 4), (44, -6), (50, 2), (E, 0))),
    'head': dict(rot=nod((0, 0), (12, 0), (16, 10), (22, 42), (27, 32), (33, 18), (39, 10), (43, 4), (47, -10), (53, 2), (E, 0))),
    'snout1': dict(rot=nod((0, 0), (8, 0), (11, -20), (19, -24), (23, -12), (36, -6), (42, 0), (E, 0))),
    'jaw': dict(rot=nod((0, -12), (7, -8), (9, 30), (12, 46), (18, 58), (20, 46), (22, 2), (23, -5), (38, -5), (42, 16), (46, -10), (51, 3), (E, 0)), loc=[(f, (0, -k, -.10 * k)) for f, k in REACH], scale=SWELL),
    'gum': dict(rot=nod((0, 0), (8, 0), (11, -26), (18, -36), (21, -14), (22, 0), (24, 8), (38, 3), (42, 0), (E, 0)), loc=[(f, (0, -k, -.10 * k)) for f, k in REACH], scale=SWELL),
    **{b: dict(rot=[(0, Z), (20, Z), (26, (0, 0, 9 if i < 2 else -9)), (31, (0, 0, -9 if i < 2 else 9)), (36, (2, 0, 8 if i < 2 else -8)), (41, (3, 0, -5 if i < 2 else 5)), (47, (-6, 0, 0)), (54, (3, 0, 0)), (E, Z)]) for i, b in enumerate(m.tail)},      # it wriggles itself free
    **{f'pec1.{s}': dict(rot=[(0, (0, 40 * q, 0)), (20, (0, 40 * q, 0)), (27, (0, -6 * q, 0)), (32, (0, -14 * q, 12 * q)), (37, (0, -4 * q, -10 * q)), (43, (0, -20 * q, 0)), (49, (0, 24 * q, 0)), (56, (0, -5 * q, 0)), (E, Z)]) for s, q in (('L', 1), ('R', -1))},
    **wet(E, 8, 38, up=19, size=.9),
}, cycles=2, gain=[(0, .1), (40, .2), (54, 1), (E, 1)], extra=range(E + 1), step=1)

if __name__ == '__main__':
    m.done(clip='attack', frame=23, yaw=48, pitch=12, water=False)

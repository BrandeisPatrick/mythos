"""Serrath, Saw of the Shallows: the sawshark. A third of it is a flat blade, long and short teeth by turns, with two feelers halfway; two equal fins, no fin under the tail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1a86b4', '#0f5684', '#67c8dc')

hull = Hull([(-1.72, 1.06, .055, .022, .02, 2.6), (-1.25, 1.05, .088, .028, .024, 2.6), (-.86, 1.04, .13, .042, .034, 2.5), (-0.68, 1.03, 0.236, 0.106, 0.071, 2.2), (-0.46, 1.02, 0.363, 0.218, 0.158, 2.1),
             (-0.08, 1.01, 0.383, 0.271, 0.224, 2.1), (0.34, 1.01, 0.304, 0.251, 0.198, 2), (0.85, 1.03, 0.178, 0.165, 0.132, 2), (1.36, 1.06, 0.073, 0.073, 0.059, 2)], nose=.10, flat=False)
m = Shark('serrath', 'Serrath, Saw of the Shallows', hull, [-.42, -.16, .12, .42, .74, 1.05, 1.36], jaw=dict(y0=-.70, y1=-.47, w=.155, fade=.5), fore=(-.84, -1.28),
          type='Sawshark', level=4, atk=1800, defense=1200, accent='#ff6a3a', range='melee', reach=3.4,
          lore='The carpenters of the coast once asked to borrow its saw. They got it back through the keel.')
m.style = dict(sweep=.11, waves=.95, nose=.14, gape=9, fins=dict(pec1=1, pec2=1.4))


def spots(t, back):
    """The saw is an old cutter's blade: brass with one engraved wave and a coral hem. On the body three broad saddles, cut like fronds of kelp."""
    y, v = t.y, t.x
    blade = smoothstep(-y, .74, .84)
    x = np.abs(t.wx)
    w = pchip([-1.72, -1.25, -.86, -.68], [.055, .088, .13, .20], y)
    t.paint(t.ramp(x / w, [(0, '#b9742c'), (.35, '#e2a645'), (.62, '#ffe0a0'), (.8, '#e0a040'), (1, '#a8602a')]), blade)
    q = t.soft(.011 - np.abs(t.wx - w * .34 * np.sin(y * 30))) * blade
    t.paint('#5a2f16', q * .85).raise_(-.004, q)
    t.paint(CORAL, t.soft(x - w * .88) * blade)
    for i, c in enumerate((-.22, .34, .88)):
        u = np.clip((v + .12) / 1.05, 0, 1)
        lobes = .030 * np.sin(u * 21 + i) + .020 * np.sin(u * 9 + 2 * i)
        d = np.abs(y - c - .10 * np.sin(u * 3 + i)) - (.135 - .022 * i) * u ** .7 - lobes * (y > c) + lobes * (y <= c)
        f = t.soft(-d, .010) * back * (1 - blade) * (v > -.10)
        t.paint(t.ramp(u, [(0, '#1f8f86'), (.6, '#12605f'), (1, '#0c4450')]), f * .92).raise_(.005, f)
        rib = t.soft(.010 - np.abs(y - c - .10 * np.sin(u * 3 + i))) * f
        t.light(.40, rib, '#8fe0c8')


SOCKET = (*hull.at(-.60, .52)[0], .040)
skin = coat(line=lambda y: -.16 + .10 * smoothstep(y, .3, 1.2), wobble=.05, every=.16, pattern=spots, gill=dict(y=-.36, step=.042, low=-.45, high=.30, width=.014),
            mark=dict(at=(0, -.11), size=.26), eyes=SOCKET, nose=(-.72, -.6, .03))
m.body(skin, fine=.028, coarse=.055, cols=52, up=.05, down=.045, head=-.3, chin=.05)
m.gums(.010)
m.teeth((12, 12), (.026, .022), wide=.8)
m.eye(-.60, .52, .040, sink=.74, brow=20, look=(0, -.4, .25))

# the teeth of the saw: long ones, and a short one between two of them
out = None
for q in (1, -1):
    for i in (range(15) if q > 0 else reversed(range(15))):
        y = -.84 - .055 * i
        w = float(hull.row(y)[1])
        h = (.115 - .0028 * i) if i % 2 == 0 else .055
        k = tube([(0, 0, -.03), (0, 0, h * .5), (0, 0, h)], [(.022, .011), (.015, .008), (0, 0)] if i % 2 == 0 else [(.014, .008), (.009, .006), (0, 0)], 8, 2, up=(1, 0, 0), sharp=180)
        k.warp(lambda v: v + np.stack([0 * v[:, 0], -.22 * np.maximum(v[:, 2], 0) ** 2 / h, 0 * v[:, 0]], 1))
        k = k.rot(0, 90 * q, 0).move(q * w * .96, y, float(hull.row(y)[0]))
        out = k if out is None else out + k
tooth = lambda t: t.paint(t.ramp(np.abs(t.wx), [(.05, '#d8b48e'), (.12, '#fdf6e6'), (.2, '#ffffff')]))
web(out, len(k.v), 8)
m.ride(out.use('bone').surface('smooth').paint(IVORY).brush(tooth))
barb = tube([(.055, -1.13, 1.035), (.080, -1.10, .97), (.095, -1.05, .915), (.10, -.99, .885)], [.030, .023, .014, .005], 8, 5, sharp=180)
m.ride(barb.use('bone').surface('smooth').paint(CORAL).brush(lambda t: t.paint(t.ramp(t.wz, [(.8, '#ffb48a'), (.9, CORAL), (1.02, '#2a63b8')]))), y=-1.15, mirror=True)

pec = m.finbones('pec', [(.30, -.14, .95), (.62, .04, .89), (.92, .26, .85)], 'chest')
m.fin('pec', [(.24, -.28, .97), (.52, -.18, .92), (.80, .02, .87), (.97, .22, .845)], [(.24, .22, .97), (.46, .34, .93), (.70, .42, .88), (.89, .41, .85)], .07, finish_fin(under=MILK, tip=CORAL, tip_at=.84, rays=1), pec, mirror=True)
fin = finish_fin(tip=CORAL, tip_at=.74, rays=1)
d1 = m.finbones('dors', [(0, .30, 1.22), (0, .48, 1.58)], 'tail1', '')
m.fin('dors', [(0, .10, 1.22), (0, .27, 1.43), (0, .45, 1.63)], [(0, .50, 1.18), (0, .47, 1.33), (0, .58, 1.62)], .07, fin, d1)
m.fin('dors2', [(0, .72, 1.17), (0, .87, 1.33), (0, 1.02, 1.49)], [(0, 1.04, 1.11), (0, 1.01, 1.24), (0, 1.11, 1.48)], .055, fin)
m.fin('pelv', [(.09, .42, .92), (.21, .50, .87), (.27, .58, .85)], [(.07, .64, .95), (.17, .62, .89), (.26, .64, .85)], .035, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 1.30, 1.08), (0, 1.68, 1.24), m.tail[-1]), m.bone('flukeL', (0, 1.30, 1.03), (0, 1.5, .95), m.tail[-1])]
m.fin('fluke', [(0, 1.42, .84), (0, 1.26, .94), (0, 1.14, 1.06), (0, 1.30, 1.21), (0, 1.60, 1.38), (0, 1.94, 1.52)], [(0, 1.48, .83), (0, 1.47, .94), (0, 1.50, 1.03), (0, 1.62, 1.11), (0, 1.84, 1.23), (0, 2.01, 1.45)],
      .07, finish_fin(both_ends=True, tip=CORAL, tip_at=.84, rays=1), fl, both_ends=True, spread=.42)
m.style['soft'] = [('flukeU', 4.2, 12), ('flukeL', 4.0, 6)]

pool(m, .8)
for i, q in enumerate((1, -1)):
    n = f'fx_cut{i + 1}'
    m.bone(n, (0, -1.5, 1.05), (0, -1.5, 1.35), 'root')
    c = crescent(.80, 1.95, 12, 168, '#8fdcff', '#ffffff', 1.).rot(90, 0, 0).scale(1, 1, 1)          # lies flat, open towards the shark
    c.v[:, 2] += c.v[:, 0] * .16 * q
    if q > 0:
        c.v[:, 0] *= -1
        c.f = [k[::-1] for k in c.f]
    m.add(c.move(0, -1.5, 1.05), n)
m.bone('fx_splash', (0, -3.1, 1.0), (0, -3.1, 1.3), 'root')
m.add(drops(12, .6, (.018, .042), 5, shape=lambda r: A(r.uniform(-.7, .7), r.uniform(-.25, .2), r.uniform(-.15, .45))).move(0, -3.1, 1.0), 'fx_splash')
m.bone('fx_guard', (0, -.9, 1.0), (0, -.9, 1.3), 'root')
m.add(shell(1.1).move(0, -.55, 1.0), 'fx_guard')

m.stance({})
Z = (0, 0, 0)
m.cruise(None, 28, jaw=-6)
# rest: nervous. Small quick beats, the nose down; the saw strikes twice shortly to the side, waits, and again
SAW = ((0, 0), (9, 0), (15, 80), (22, -78), (29, 66), (37, 0), (84, 0))
m.rest(84, [(0, 0), (84, 5)], [(0, .50), (84, .50)], layers=[m.bend(*SAW, front=1.05, tail=.35, lag=.6)],
       body=[(0, 0, 0, -.02, 10, 0, 0), (16, 0, .08, .02, 11, 0, 0), (24, 0, -.04, .0, 11, 0, 0), (40, 0, .02, .05, 8, 0, 0), (62, 0, 0, -.03, 9, 0, 0), (84, 0, 0, -.02, 10, 0, 0)],
       fins=[(0, -6, -8), (20, -12, -12), (40, -4, -6), (84, -6, -8)], snout2=[(f + 1 if 0 < f < 84 else f, (0, 0, a * .10)) for f, a in SAW])
H = 21          # it winds itself up to one side and lashes the saw across him: to and fro and to, three quick sideways blows out of the whole body; tail and saw go to the same side, the middle to the other, and the path stays straight
CUTS = [(0, 0), (5, 26), (12, 108), (18, 118), (H, 44), (H + 2, -26), (H + 4, -88), (H + 6, -92), (H + 9, 0), (H + 12, 84), (H + 15, 0), (H + 18, -78), (H + 25, 12), (H + 32, 0), (62, 0)]
late = lambda d, k: dict(rot=[(0, Z), (6 + d, Z)] + [(f + d, (0, 0, a * k)) for f, a in CUTS[2:-2]] + [(H + 34, Z), (62, Z)])       # the thin blade follows a little later
m.swim('attack', 62, [m.bend(*CUTS, lag=.8, front=1.35, tail=.9), {
    'body': dict(loc=[(0, Z), (7, (0, .30, .02)), (14, (0, .62, .06)), (17, (0, .62, .06)), (H, (0, -.95, .04)), (H + 7, (0, -1.10, .02)), (H + 14, (0, -1.25, .02)), (H + 19, (0, -1.25, .05)), (H + 28, (0, -.65, .06)), (54, (0, -.08, .02)), (62, Z)],
                 rot=[(f, (3 * min(1, f / 12) * min(1, max(0, (58 - f) / 12)), a * .13, 0)) for f, a in CUTS]),        # it leans into every blow
    'snout1': late(1.2, .07), 'snout2': late(2, .09),
    'jaw': dict(rot=[(0, Z), (10, (-7, 0, 0)), (H + 18, (-7, 0, 0)), (62, Z)]),
    **{f'pec1.{s_}': dict(rot=[(0, Z), (9, (0, -8 * q, -6 * q)), (17, (0, -12 * q, -10 * q)), (H, (0, 10 * q, 10 * q)), (H + 17, (0, -10 * q, -6 * q)), (H + 26, (0, 6 * q, 0)), (56, Z), (62, Z)]) for s_, q in (('L', 1), ('R', -1))},      # spread, so that the blow does not turn it round
    'fx_cut1': dict(scale=[(0, 0), (62, 0)]), 'fx_cut2': dict(scale=[(0, 0), (62, 0)]),      # the blade is enough
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 3, .9), (H + 6, .3), (H + 10, .3), (H + 15, 1.1), (H + 21, .5), (H + 26, 0), (62, 0)], loc=[(0, Z), (H, Z), (H + 6, (0, 0, -.3)), (H + 10, (0, 0, -.1)), (H + 16, (0, .1, -.2)), (H + 26, (0, .2, -.6)), (62, (0, .2, -.6))]),
}], strokes=[(0, 0), (14, .5), (H, 1), (H + 20, 1.3), (62, 3)], gain=[(0, 1), (12, .2), (H + 18, .15), (H + 30, 1.1), (62, 1)], extra=range(63), step=1, hit=H, rear=[(0, 1), (8, .5), (14, 0), (H + 22, 0), (54, .95), (62, 1)])
m.swim('defend', 56, {      # it lays its saw across, like a blade held up in both hands
    'body': dict(loc=[(0, Z), (11, (.25, .25, .10)), (24, (.25, .3, .10)), (28, (.25, .55, .12)), (35, (.25, .3, .10)), (42, (.2, .25, .08)), (56, Z)], rot=[(0, Z), (11, (-6, -22, -40)), (42, (-6, -22, -40)), (56, Z)]),
    'head': dict(rot=[(0, Z), (11, (0, 0, -20)), (42, (0, 0, -20)), (56, Z)]), 'neck': dict(rot=[(0, Z), (11, (0, 0, -12)), (42, (0, 0, -12)), (56, Z)]),
    **{b: dict(rot=[(0, Z), (11, (0, 0, -12)), (42, (0, 0, -12)), (56, Z)]) for b in m.tail[:4]},
    'fx_guard': dict(scale=[(0, 0), (6, 0), (12, 1), (26, 1), (29, 1.1), (34, 1), (42, 1), (47, 0), (56, 0)]),
}, cycles=1, gain=[(0, 1), (11, .4), (42, .4), (56, 1)], guard=(11, 42))
E = 60          # the entrance: the blade alone comes through, saws the water open from one side to the other and back, then the shark leaps out and brings the blade down like a sword
m.swim('summon', E, {
    'body': dict(rot=[(0, (-90, 0, 0)), (8, (-90, -10, 0)), (11, (-90, -12, 0)), (16, (-90, 14, 0)), (21, (-90, -14, 0)), (24, (-90, 0, 0)), (30, (-94, 0, 0)), (33, (-84, 0, 0)), (37, (-44, 0, 0)), (40, (10, 0, 0)), (42, (34, 0, 0)), (46, (22, 0, 0)), (52, (-6, 0, 0)), (E, Z)],
                 loc=[(0, (-.5, .1, -2.9)), (5, (-.5, .1, -2.5)), (9, (-.48, .1, -1.80)), (11, (-.42, .1, -1.72)), (16, (.46, .1, -1.72)), (21, (-.40, .1, -1.70)), (24, (0, .1, -1.55)), (30, (0, .15, -.55)), (34, (0, .1, -.12)), (38, (0, -.05, .20)), (42, (0, -.25, .16)), (46, (0, -.18, .12)), (E, Z)]),
    'head': dict(rot=[(0, Z), (28, Z), (34, (-16, 0, 0)), (38, (-12, 0, 0)), (42, (14, 0, 0)), (48, (-4, 0, 0)), (E, Z)]),
    **{b: dict(rot=[(0, Z), (30, Z), (35, (-5, 0, 0)), (39, (-9, 0, 0)), (43, (7, 0, 0)), (47, (-3, 0, 0)), (E, Z)]) for b in ('snout1', 'snout2')},
    'jaw': dict(rot=[(0, (-6, 0, 0)), (30, (-6, 0, 0)), (35, (16, 0, 0)), (42, (-8, 0, 0)), (E, Z)]),
    **{b: dict(rot=[(0, Z), (12, (0, 0, 5)), (18, (0, 0, -7)), (24, (0, 0, 6)), (30, (-5, 0, 0)), (35, (-10, 0, 0)), (40, (-8, 0, 0)), (44, (12, 0, 0)), (50, (-3, 0, 0)), (E, Z)]) for b in m.tail},
    **{f'pec1.{s}': dict(rot=[(0, (0, 40 * q, 0)), (25, (0, 40 * q, 0)), (33, (0, -30 * q, 0)), (42, (0, 26 * q, 0)), (50, (0, -5 * q, 0)), (E, Z)]) for s, q in (('L', 1), ('R', -1))},
    **wet(E, 9, 32, up=26, size=1.),
}, cycles=2, gain=[(0, .1), (28, .2), (46, 1), (E, 1)], extra=range(E + 1), step=1)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=40, pitch=30)

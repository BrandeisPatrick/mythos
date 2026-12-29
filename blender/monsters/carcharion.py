"""Carcharion, White Verdict: the great white. A barrel of muscle, a ragged water line breaking
over its back like surf, old harpoon scars healed with gold, and jaws that slide forward when they close."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#2368c8', '#17489a', '#74b4f0')

hull = Hull([(-1.78, 1.22, .15, .12, .09, 2), (-1.45, 1.18, .25, .21, .17, 2), (-1.1, 1.15, .36, .32, .30, 2.1), (-.6, 1.14, .465, .43, .43, 2.1), (-.1, 1.14, .49, .47, .45, 2.05),
             (.5, 1.15, .39, .39, .34, 2), (1.0, 1.17, .23, .25, .20, 2), (1.45, 1.19, .12, .115, .10, 2), (1.8, 1.2, .085, .05, .05, 2)], nose=.26,
            warp=lambda P, v, y: P * 1 + np.stack([np.sign(P[..., 0]) * .022 * np.exp(-((y + 1.33) / .12) ** 2 - ((v - .55) / .2) ** 2), 0 * y, .02 * np.exp(-((y + 1.33) / .14) ** 2 - ((v - .55) / .25) ** 2)], -1))
m = Shark('carcharion', 'Carcharion, White Verdict', hull, [-.72, -.35, .05, .48, .9, 1.3, 1.78], jaw=dict(y0=-1.46, y1=-.95, w=.315),
          type='Great White', level=6, atk=2400, defense=1800, accent='#ff6a3a', range='melee', reach=3.6,
          lore='It circles a ship three times before it judges. No crew has ever asked what the fourth circle is for.')
m.style = dict(sweep=.10, waves=.72, nose=.10, gape=25, fins=dict(pec1=1, pec2=1.4))
S = -.62


LINE = lambda y: .40 + .11 * np.sin(y * 5.2 + 1) - .50 * smoothstep(-y, .95, 1.45) - .25 * smoothstep(y, .7, 1.6)


def surf(t, back):
    """The white of the flank breaks over the back: a second line of foam runs ahead of it, with a few round flecks thrown upwards."""
    d = t.x - LINE(t.y) + t.noise(.26, 11, 2, on='w') * .17
    on = back * smoothstep(t.y, -.98, -.75) * smoothstep(-t.y, -1.6, -1.2)
    ahead = t.soft((.048 + .034 * t.noise(.2, 5, 1, on='w')) - np.abs(d - .19 - .06 * np.sin(t.y * 9)), .008)
    t.light(.35, smoothstep(.17 - d, 0, .12) * on, '#bfe2fb')
    t.paint('#f4fbff', ahead * on * .92).raise_(.005, ahead * on)
    p, k = t.spots(.19, .034, 6, on='w', vary=.7, jitter=.9)
    t.paint('#eaf7ff', p * on * (d > .24) * (d < .56) * (k > .35) * .9)


def scar(t, back):
    surf(t, back)
    for i, (a, b) in enumerate((((-.02, .92), (.16, .28)), ((.07, .95), (.25, .33)), ((.16, .97), (.33, .42)))):
        d = np.abs(t.y - (a[0] + (a[1] - t.x) * .27)) - .012 * np.sin(np.clip((t.x - b[1]) / (a[1] - b[1]), 0, 1) * math.pi)
        q = t.soft(-d) * (t.x > b[1]) * (t.x < a[1]) * (t.wx > 0)
        t.shade(.5, t.soft(.020 - d - .012) * (t.x > b[1]) * (t.x < a[1]) * (t.wx > 0), '#0a2560')
        t.paint(GOLD, q).raise_(-.005, q)


skin = coat(line=LINE, wobble=.17, every=.26, pattern=scar,
            gill=dict(y=-.76, step=.078, low=-.46, high=.62, width=.026), mark=dict(at=(0, -.42), size=.40), seam=(-.4, 1.7, .22), eyes=(.285, -1.34, 1.24, .055), nose=(-1.62, -.35, .06))
m.body(skin, fine=.032, coarse=.07, cols=64, up=.13, down=.09, chin=.12)
m.gums(.022)
m.teeth((14, 12), (.135, .10), wide=.78)
m.eye(-1.34, .30, .052, brow=22)

pec = m.finbones('pec', [(.36, -.30, 1.0), (.75, -.02, .86), (1.12, .30, .74)], 'chest')
m.fin('pec', [(.30, -.42, 1.02), (.62, -.24, .92), (.95, .06, .80), (1.17, .40, .71)], [(.30, .06, 1.0), (.55, .12, .92), (.88, .30, .81), (1.13, .47, .72)], .10,
      finish_fin(under=MILK, tip=DEEP, tip_at=.86, rays=1), pec, mirror=True)
d = m.finbones('dors', [(0, -.02, 1.5), (0, .22, 1.95), (0, .38, 2.25)], 'chest', '')
m.fin('dors', [(0, -.22, 1.50), (0, .0, 1.76), (0, .20, 2.04), (0, .40, 2.26)], [(0, .42, 1.50), (0, .31, 1.64), (0, .32, 1.95), (0, .44, 2.25)], .11, finish_fin(tip=CORAL, tip_at=.80, rays=1), d)
m.fin('dors2', [(0, 1.05, 1.36), (0, 1.17, 1.46), (0, 1.25, 1.50)], [(0, 1.22, 1.33), (0, 1.24, 1.42), (0, 1.29, 1.49)], .035, finish_fin(tip=DEEP, tip_at=.6))
m.fin('pelv', [(.13, .72, 1.0), (.27, .84, .92), (.33, .94, .88)], [(.10, .98, 1.02), (.23, .96, .94), (.32, 1.0, .88)], .05, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 1.78, 1.24), (0, 2.12, 1.80), m.tail[-1]), m.bone('flukeL', (0, 1.78, 1.16), (0, 2.0, .72), m.tail[-1])]
m.fin('fluke', [(0, 2.12, .55), (0, 1.90, .82), (0, 1.66, 1.12), (0, 1.62, 1.25), (0, 1.84, 1.56), (0, 2.22, 1.98)], [(0, 2.19, .56), (0, 2.02, .90), (0, 1.96, 1.14), (0, 1.97, 1.26), (0, 2.08, 1.58), (0, 2.30, 1.98)],
      .15, finish_fin(both_ends=True, tip=CORAL, tip_at=.86, rays=1), fl, both_ends=True, spread=.5)
m.style['soft'] = [('flukeU', 4.2, 9), ('flukeL', 4.0, 7)]
m.style['hold'] = {'head': (-5, 0, 0), 'neck': (-4, 0, 0)}

pool(m, 1.15)
m.bone('fx_bite', (0, -3.2, 1.2), (0, -3.2, 1.5), 'root')
m.bone('fx_splash', (0, -3.3, 1.1), (0, -3.3, 1.4), 'root')
m.bone('fx_guard', (0, -1.0, 1.1), (0, -1.0, 1.4), 'root')
for q in (1, -1):       # two waves that close like jaws
    m.add(crescent(.72, 1.05, 25, 155, seg=30).scale(1, 1, q).rot(12 * q, 0, 0).move(0, -3.2, 1.2), 'fx_bite')
m.add(drops(14, .8, (.02, .05), 5, shape=lambda r: (lambda a: A(math.cos(a) * r.uniform(.5, .95), r.uniform(-.5, .1), math.sin(a) * r.uniform(.5, .95)))(r.uniform(0, 6.28))).move(0, -3.3, 1.15), 'fx_splash')
m.bone('fx_wake', (0, 0, .02), (0, 0, .4), 'root')
def wake(a=.62, b=3.1, w=.20):
    """The water that the fin cuts open: two long ridges that run apart behind it, and a short white bow wave."""
    out = None
    for q in (1, -1):
        k = np.linspace(0, 1, 26)
        x, y = q * (.05 + a * k ** .8), -.35 + b * k
        wide = w * (.35 + .9 * k) * np.sin(np.clip(k * .96 + .04, 0, 1) * math.pi) ** .5
        rows = [np.stack([x + q * g_ * wide, y, np.full(26, .02 + h * .20) * (1 - .6 * k)], 1) for g_, h in ((-.8, 0), (0, 1), (1, 0))]
        al = (1 - k) ** .7
        C = np.vstack([np.column_stack([np.tile(mix(c, c, 0), (26, 1)), al * v]) for c, v in (('#2f8fe0', .15), ('#e8f8ff', 1), ('#2f8fe0', .1))])
        F = [(o + j, o + j + 1, p + j + 1, p + j) for j in range(25) for o, p in ((0, 26), (26, 52))]
        g = Geo(np.vstack(rows), F, C, mat='fx', sharp=180)
        out = g if out is None else out + g
    return out
m.add(wake(), 'fx_wake')
m.add(shell(1.35).move(0, -.55, 1.1), 'fx_guard')

m.stance({})
Z = (0, 0, 0)
m.cruise(None, 30, jaw=-16)
# rest: restless. Two quick strokes turn him out to one side, he stops and looks, nose up, and two quick strokes throw him over to the other
m.rest(176, [(0, 0), (6, .05), (30, 2), (88, 2.5), (94, 2.55), (118, 4.5), (176, 5)], [(0, .22), (6, .5), (14, 1.25), (28, 1.0), (44, .22), (88, .22), (94, .5), (102, 1.25), (116, 1.0), (132, .22), (176, .22)],
       layers=[m.bend((0, 0), (12, 46), (30, 14), (46, 0), (88, 0), (100, -46), (118, -14), (134, 0), (176, 0), lag=1.2)],
       body=[(0, -.06, .10, .05, -9, 0, -17), (8, -.05, .08, .02, -7, 4, -14), (22, .02, -.08, .10, -11, 13, 10), (38, .06, .02, .08, -10, 3, 18), (62, .06, .08, .03, -8, 0, 17), (88, .06, .10, .05, -9, 0, 17), (96, .05, .08, .02, -7, -4, 14), (110, -.02, -.08, .10, -11, -13, -10), (126, -.06, .02, .08, -10, -3, -18), (150, -.06, .08, .03, -8, 0, -17), (176, -.06, .10, .05, -9, 0, -17)],
       fins=[(0, 4, 0), (16, -8, 14), (40, 8, -6), (88, 4, 0), (104, -8, 14), (128, 8, -6), (176, 4, 0)])
H = 30          # it sinks until only its back fin runs at the enemy, faster and faster strokes under the floor, then the tail drives it up under him with the jaws wide; it bites, shakes him with its whole body, twice to and fro, pulls its tail out of the water with two strokes and curves off
DORS = d[0]
m.swim('attack', 70, [m.bend((0, 0), (H + 2, 0), (H + 5, 74), (H + 8, -78), (H + 11, 70), (H + 15, 26), (H + 20, 44), (H + 28, 0), (70, 0), lag=.8, front=1.25), {
    'body': dict(loc=[(0, Z), (3, (0, .10, .08)), (7, (0, .05, -.70)), (11, (0, -.05, -1.30)), (14, (0, -.20, -1.42)), (20, (0, -.65, -1.42)), (24, (0, -1.10, -1.42)), (26, (0, -1.45, -1.22)), (28, (0, -1.80, -.70)), (H, (0, -2.05, -.24)), (H + 3, (0, -1.98, .02)), (H + 8, (0, -1.94, -.06)), (H + 11, (0, -1.85, -.20)),
                      (H + 15, (.04, -1.78, .02)), (H + 19, (.12, -1.70, .14)), (H + 24, (.24, -1.55, .10)), (H + 30, (.22, -1.2, .02)), (63, (.03, -.15, 0)), (70, Z)],
                 rot=[(0, Z), (3, (-7, 0, 0)), (7, (13, 0, 0)), (11, (5, 0, 0)), (14, Z), (23, Z), (24, (-4, 0, 0)), (27, (-38, 0, 0)), (H, (-42, 0, 0)), (H + 3, (-34, 0, 0)), (H + 5, (-34, 14, 0)), (H + 8, (-34, -16, 0)), (H + 11, (-32, 14, 0)), (H + 15, (-24, 16, 10)), (H + 19, (-12, 18, 26)), (H + 24, (-2, 12, 38)), (H + 30, (0, 4, 26)), (63, (0, 0, 3)), (70, Z)]),
    'head': dict(rot=[(0, Z), (7, (5, 0, 0)), (14, Z), (23, Z), (26, (-18, 0, 0)), (28, (-36, 0, 0)), (H, (-34, 0, 0)), (H + 1, (-10, 0, 0)), (H + 3, (16, 0, 0))] + [(H + 14, (13, 0, 0)), (56, Z)] + [(70, Z)]),
    'neck': dict(rot=[(0, Z), (14, Z), (23, Z), (28, (-9, 0, 0)), (H, (-4, 0, 0)), (H + 2, (9, 0, 0))] + [(H + 14, (7, 0, 0)), (56, Z)] + [(70, Z)]),
    'jaw': dict(rot=[(0, Z), (5, (-15, 0, 0)), (22, (-15, 0, 0)), (25, (14, 0, 0)), (27, (40, 0, 0)), (H, (46, 0, 0)), (H + 1, (30, 0, 0)), (H + 3, (-15, 0, 0)), (H + 14, (-14, 0, 0)), (H + 19, (6, 0, 0)), (64, Z), (70, Z)], loc=[(0, Z), (22, Z), (27, (0, -.07, 0)), (H + 3, (0, -.07, .01)), (H + 14, Z), (70, Z)]),
    'gum': dict(loc=[(0, Z), (22, Z), (27, (0, -.10, -.06)), (H + 3, (0, -.05, -.03)), (H + 14, Z), (70, Z)]),
    'pec1.L': dict(rot=[(0, Z), (6, (0, -24, 0)), (14, (0, -8, 0)), (24, (0, -8, 0)), (H, (0, 26, 18)), (H + 12, (0, -10, 0)), (H + 24, (0, 8, 0)), (70, Z)]), 'pec1.R': dict(rot=[(0, Z), (6, (0, 24, 0)), (14, (0, 8, 0)), (24, (0, 8, 0)), (H, (0, -26, -18)), (H + 12, (0, 10, 0)), (H + 24, (0, -8, 0)), (70, Z)]),
    'fx_pool': dict(scale=[(0, 0), (3, 0), (7, 1.1), (12, .9), (15, .30), (23, .30), (26, .95), (H + 4, 1.15), (H + 14, 1.15), (H + 20, 1.0), (H + 24, 0), (70, 0)], rot=[(0, Z), (70, (0, 0, 110))],
                    loc=[(0, Z), (11, (0, 0, 0)), (15, (0, -.12, 0)), (20, (0, -.58, 0)), (24, (0, -1.5, 0)), (H, (0, -1.35, 0)), (70, (0, -1.0, 0))]),
    'fx_wake': dict(scale=[(0, 0), (9, 0), (14, 1), (23, 1.15), (26, .9), (28, 0), (70, 0)], loc=[(0, Z), (14, (0, -.18, 0)), (20, (0, -.63, 0)), (24, (0, -1.08, 0)), (28, (0, -1.2, 0)), (70, (0, -1.2, 0))]),
    DORS: dict(scale=[(0, 1), (8, 1), (13, 1.55), (23, 1.55), (28, 1), (70, 1)]),       # the fin that is all one sees of it stands high
    'fx_bite': dict(scale=[(0, 0), (70, 0)]),       # the jaws are enough
    'fx_splash': dict(scale=[(0, 0), (H - 4, 0), (H, .8), (H + 6, 1.35), (H + 12, 0), (70, 0)], loc=[(0, (0, 1.0, -.7)), (H - 4, (0, 1.0, -.7)), (H + 4, (0, .9, .1)), (H + 12, (0, .8, -.6)), (70, (0, .8, -.6))]),
}], strokes=[(0, 0), (7, .5), (14, 1.2), (20, 2.2), (26, 3.5), (H, 4.4), (H + 11, 4.6), (H + 24, 5.8), (56, 6.3), (70, 7)], gain=[(0, 1), (7, 1.1), (20, 1.1), (27, 1.4), (H, .8), (H + 4, .15), (H + 11, .3), (H + 17, 1.1), (70, 1)], extra=range(71), step=1, hit=H, rear=[(0, 1), (5, .4), (11, 0), (H + 20, 0), (64, .95), (70, 1)])
m.swim('defend', 60, {
    'body': dict(loc=[(0, Z), (12, (.1, .35, .05)), (24, (.1, .45, .05)), (28, (.1, .75, .08)), (36, (.1, .4, .05)), (46, (.1, .3, .05)), (60, Z)], rot=[(0, Z), (12, (-8, 14, 34)), (44, (-8, 14, 34)), (60, Z)]),
    'head': dict(rot=[(0, Z), (12, (2, 0, -18)), (44, (2, 0, -18)), (60, Z)]), 'neck': dict(rot=[(0, Z), (12, (0, 0, -10)), (44, (0, 0, -10)), (60, Z)]),
    'jaw': dict(rot=[(0, Z), (12, (-9, 0, 0)), (44, (-9, 0, 0)), (60, Z)]),
    **{b: dict(rot=[(0, Z), (12, (0, 0, 9)), (44, (0, 0, 9)), (60, Z)]) for b in m.tail[:4]},
    'pec1.L': dict(rot=[(0, Z), (12, (0, 26, -26)), (44, (0, 26, -26)), (60, Z)]),
    'fx_guard': dict(scale=[(0, 0), (6, 0), (13, 1), (26, 1), (29, 1.10), (34, 1), (44, 1), (50, 0), (60, 0)]),
}, cycles=1, gain=[(0, 1), (12, .4), (44, .4), (60, 1)], guard=(12, 45))
E = 51          # the entrance, one single movement: fin and back break the water at the rim of the card, already slanting up; out of it four hard strokes drive the whole of it into the leap, the jaws wide, it tips over and settles into its restless rest
RING = wet(E, 8, 24, up=17, size=.85, drops_=.6, at=(0, .15)); RING['fx_pool2'] = dict(scale=[(0, 0), (E, 0)])          # one calm ring, where it breaks through
m.swim('summon', E, {
    'body': dict(rot=[(0, (-18, 0, 0)), (6, (-24, 0, 0)), (11, (-37, 0, 0)), (16, (-55, 0, 0)), (22, (-61, 0, 0)), (27, (-46, 0, 4)), (31, (-8, 0, 0)), (35, (7, 0, -5)), (41, (-8, 0, -14)), (46, (-10, 0, -17)), (E, (-9, 0, -17))],
                 loc=[(0, (0, 1.10, -1.55)), (6, (0, .92, -1.28)), (11, (0, .70, -1.00)), (16, (0, .47, -.50)), (22, (0, .22, .32)), (27, (0, .02, .74)), (31, (0, -.10, .60)), (36, (0, -.13, .02)), (42, (-.03, .02, -.03)), (47, (-.06, .09, .05)), (E, (-.06, .10, .05))]),
    'head': dict(rot=[(0, Z), (8, Z), (16, (-18, 0, 0)), (23, (-28, 0, 0)), (27, (-24, 0, 0)), (30, (14, 0, 0)), (36, (4, 0, 0)), (E, Z)]),
    'neck': dict(rot=[(0, Z), (18, Z), (24, (-10, 0, 0)), (30, (8, 0, 0)), (E, Z)]),
    'jaw': dict(rot=[(0, (-14, 0, 0)), (9, (-14, 0, 0)), (16, (26, 0, 0)), (27, (38, 0, 0)), (30, (-14, 0, 0)), (36, (-10, 0, 0)), (44, (2, 0, 0)), (E, Z)]),
    **{f'pec1.{s}': dict(rot=[(0, (0, 8 * q, 16 * q)), (14, (0, 20 * q, 10 * q)), (22, (0, 34 * q, 0)), (29, (0, -28 * q, 0)), (36, (0, 20 * q, 0)), (44, (0, 0, 0)), (E, (0, 4 * q, 0))]) for s, q in (('L', 1), ('R', -1))},
    **RING,
}, strokes=[(0, 0), (6, .8), (12, 1.8), (18, 2.9), (25, 3.9), (32, 4.5), (E, 5)], gain=[(0, 1), (12, 1.3), (24, 1.4), (32, .9), (42, .4), (E, .22)], extra=range(E + 1), step=1, rear=[(0, 0), (E, 0)])

if __name__ == '__main__':
    m.done(clip='attack', frame=20, yaw=50, pitch=30)

"""Malleor, Hammer of the Reef Gate: the scalloped hammerhead. A swept wing of a head with notches in its front edge and an eye at each end, a small mouth under it, a sickle of a fin.
Its head is the anchor of a lost ship: iron arms with gilded flukes, the shank laid along the neck, the sign on its back as the ring."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#2a67b6', '#173f80', '#78b0e4')

W = .84


def hammer(P, v, y):
    x = np.abs(P[..., 0]) / W
    f = np.exp(-np.maximum(y + 1.72, 0) / .16)
    notch = .040 * np.exp(-(x / .07) ** 2) + .045 * np.exp(-((x - .42) / .085) ** 2) + .040 * np.exp(-((x - .74) / .06) ** 2)
    front = np.exp(-((y + 1.56) / .22) ** 2)
    ends = np.exp(-((x - .95) / .14) ** 2) * front
    z0 = 1.24
    return P + np.stack([0 * y, .27 * np.minimum(x, 1.05) ** 2 * (y < -.95) + notch * f, (P[..., 2] - z0) * .75 * ends + .055 * x ** 2 * front], -1)


hull = Hull([(-1.76, 1.24, W * .97, .070, .060, 2.8), (-1.60, 1.24, W, .092, .078, 2.8), (-1.47, 1.23, W * .90, .100, .085, 2.5), (-1.36, 1.22, W * .56, .125, .10, 2.2), (-1.24, 1.21, .30, .155, .13, 2.05),
             (-1.05, 1.19, .275, .20, .17, 2), (-.65, 1.17, .35, .31, .28, 2), (-.2, 1.16, .41, .38, .37, 2.05), (.3, 1.17, .36, .345, .31, 2), (.85, 1.19, .22, .225, .185, 2), (1.35, 1.21, .11, .11, .10, 2), (1.74, 1.22, .08, .05, .05, 2)],
            nose=.17, flat=True, warp=hammer)
m = Shark('malleor', 'Malleor, Hammer of the Reef Gate', hull, [-.86, -.45, -.02, .42, .84, 1.24, 1.74], jaw=dict(y0=-1.33, y1=-1.0, w=.185, fade=.7),
          type='Hammerhead', level=5, atk=2200, defense=1800, accent='#ff6a3a', range='melee', reach=3.5,
          lore='It sees both ends of the horizon at once and has never understood why others argue about the middle. What stands in its way it does not go around.')
m.style = dict(sweep=.105, waves=.85, nose=.30, gape=11, fins=dict(pec1=1, pec2=1.4))


def forge_mark(t, back):
    """The hammer wears a pale hem along its front edge and two strokes behind it; the back carries a row of broad, soft-edged chevrons."""
    y, x = t.wy, np.abs(t.wx)
    edge = y - (-1.76 + .27 * (x / W) ** 2)
    on = (y < -1.12) * (t.x > 0)
    iron = smoothstep(-t.y, 1.20, 1.36) * smoothstep(t.x, -.12, -.02)
    t.paint(t.ramp(t.n[:, 2], [(-.2, '#16263f'), (.5, '#27405f'), (1, '#4a6c8f')]), iron)
    t.shade(.25, smoothstep(t.noise(.13, 71, 2, on='w'), .1, .6) * iron, '#7a3d20')
    t.paint(GOLD, t.soft(.050 + .010 * np.cos(x * 22) - edge, .006) * on)
    # the shank along the neck, its stock across, and the ring: the sign itself
    up = smoothstep(t.n[:, 2], .15, .4)
    shank = t.soft(.052 - .010 * smoothstep(y, -1.4, -.7) - x) * (y > -1.50) * (y < -.655) * up
    stock = t.soft(.034 * np.sqrt(np.clip(1.08 - (x / .235) ** 2, 0, 1)) - np.abs(y + .80 - .5 * x ** 2)) * (x < .245) * up
    m_ = np.maximum(shank, stock)
    rim = np.maximum(t.soft(.072 - .010 * smoothstep(y, -1.4, -.7) - x) * (y > -1.50) * (y < -.64) * up, t.soft(.054 * np.sqrt(np.clip(1.08 - (x / .255) ** 2, 0, 1)) - np.abs(y + .80 - .5 * x ** 2)) * (x < .262) * up)
    t.paint('#122442', rim).paint(t.ramp(x, [(0, '#ffdf96'), (.05, GOLD), (.2, '#c98a32')]), m_).raise_(.010, m_)
    t.shade(.55, np.exp(-((edge - .075) / .022) ** 2) * on, '#0a2560')
    q = t.soft(.017 * np.sqrt(np.clip((x - .20) / .15, 0, 1)) - np.abs(edge - .175), .004) * (x > .20) * (x < W * .84) * on
    t.paint(CORAL, q).raise_(.004, q)
    s = np.zeros(len(y), np.float32)
    for i in range(4):
        c = .40 + i * .29
        d = np.abs(t.y - c + .30 * (1 - t.x)) - (.078 - .010 * i) * np.sqrt(np.clip((t.x - .12) / .5, 0, 1))
        s = np.maximum(s, t.soft(-d, .010) * (t.x > .12))
        t.light(.35, np.exp(-((d - .020) / .014) ** 2) * (t.x > .16) * back, '#b4dcff')
    t.shade(.62, s * back, '#0a2560').raise_(.004, s * back)


def pores(t, back):
    """Under the hammer: the pits with which it feels the heartbeat of a fish in the sand, of three sizes."""
    under = (t.x < -.05) * (t.wy < -1.38)
    for size, every, seed in ((.012, .085, 3), (.007, .06, 8)):
        p, k = t.spots(every, size, seed, on='w', vary=.5)
        p = p * under * (k > .35)
        t.shade(.6, p, '#1b4a94').raise_(-.004, p)


skin = coat(line=lambda y: -.16 + .05 * np.sin(y * 4.6) + .13 * smoothstep(y, .2, 1.4), wobble=.07, every=.22, pattern=forge_mark, after=pores, gill=dict(y=-.80, step=.066, low=-.48, high=.32, width=.018),
            mark=dict(at=(0, -.44), size=.40, colour='#ffd98a'), water=.30, seam=(-.35, 1.65, .20))
m.body(skin, fine=.026, coarse=.066, cols=72, up=.075, down=.05, head=-.85, inset=.030, chin=.05)
m.gums(.014)
m.teeth((14, 12), (.052, .042), wide=.72)
P, n = hull.at(-1.55, .12)
for q in (1, -1):         # the flukes: two gilded barbs that look back from the ends of the arms
    g = m.fin('palm', [(q * .74, -1.34, 1.275), (q * .90, -1.12, 1.30), (q * .93, -.80, 1.33)], [(q * .44, -1.24, 1.24), (q * .62, -1.09, 1.28), (q * .89, -.77, 1.33)], .085,
              lambda t: t.paint(t.ramp(t.x, [(0, '#b9782c'), (.35, GOLD), (.6, '#ffe2a0'), (1, '#c98a32')])).shade(.4, t.hollow, '#6a2a14').paint('#27405f', 1 - smoothstep(t.y, .16, .20)), flare=1.3)
    g.w = ('own', ['head'], np.ones((len(g.v), 1)))
m.eye(-1.55, .10, .060, sink=.66, lid=66, brow=16, look=(0, -.55, .10))

pec = m.finbones('pec', [(.32, -.38, 1.02), (.66, -.12, .88), (.98, .18, .76)], 'chest')
m.fin('pec', [(.25, -.50, 1.04), (.55, -.32, .93), (.84, -.04, .82), (1.03, .26, .74)], [(.25, -.04, 1.02), (.48, .02, .94), (.78, .17, .83), (.99, .33, .75)], .09, finish_fin(under=MILK, tip=DEEP, tip_at=.84, rays=1), pec, mirror=True)
d = m.finbones('dors', [(0, -.08, 1.45), (0, .16, 1.92), (0, .40, 2.36)], 'chest', '')
m.fin('dors', [(0, -.32, 1.46), (0, -.10, 1.78), (0, .16, 2.12), (0, .46, 2.42)], [(0, .30, 1.44), (0, .18, 1.62), (0, .26, 2.00), (0, .49, 2.40)], .10, finish_fin(tip=CORAL, tip_at=.80, rays=1), d)
m.fin('dors2', [(0, .98, 1.35), (0, 1.12, 1.46), (0, 1.24, 1.53)], [(0, 1.24, 1.30), (0, 1.20, 1.41), (0, 1.30, 1.52)], .035, finish_fin(tip=DEEP, tip_at=.6))
m.fin('pelv', [(.12, .62, 1.02), (.25, .73, .94), (.31, .83, .90)], [(.09, .87, 1.05), (.21, .85, .96), (.30, .89, .90)], .045, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 1.70, 1.26), (0, 2.10, 1.80), m.tail[-1]), m.bone('flukeL', (0, 1.70, 1.18), (0, 1.9, .84), m.tail[-1])]
m.fin('fluke', [(0, 1.98, .74), (0, 1.80, .92), (0, 1.58, 1.16), (0, 1.55, 1.28), (0, 1.80, 1.60), (0, 2.26, 2.00)], [(0, 2.05, .74), (0, 1.94, .96), (0, 1.88, 1.16), (0, 1.90, 1.27), (0, 2.06, 1.56), (0, 2.34, 1.98)],
      .13, finish_fin(both_ends=True, tip=CORAL, tip_at=.86, rays=1), fl, both_ends=True, spread=.45)
m.style['soft'] = [('flukeU', 4.2, 9), ('flukeL', 4.0, 7)]

pool(m, 1.15)
for n, y in (('fx_wave', -3.0), ('fx_wave2', -3.0), ('fx_splash', -3.1)):
    m.bone(n, (0, y, .04), (0, y, .4), 'root')
m.add(hoop(1.05, .26, .13, '#3f9ae8', waves=9, amp=.04, seg=60).move(0, -3.0, .04), 'fx_wave')
m.add(hoop(.72, .15, .08, '#3f9ae8', waves=7, amp=.03, seg=52).move(0, -3.0, .04), 'fx_wave2')
m.add(drops(16, 1., (.024, .058), 8, shape=lambda r: (lambda a, q: A(math.cos(a) * q, math.sin(a) * q * .8, r.uniform(.15, 1.0)))(r.uniform(0, 6.28), r.uniform(.5, 1.1))).move(0, -3.1, .05), 'fx_splash')
m.bone('fx_arc', (0, -2.7, 1.3), (0, -2.7, 1.6), 'root')
m.add(crescent(1.35, 1.75, 98, 178, '#a8e0ff', '#ffffff', 1., seg=30).rot(0, 0, 90).move(0, -1.55, 1.0), 'fx_arc')       # the path of the hammer, seen from the side

m.stance({})
Z = (0, 0, 0)
m.cruise(None, 32, jaw=-7)
# rest: he searches the floor. Low and level the hammer sweeps far to one side, waits, and far to the other, and the body lies into it; the tail only keeps him in his place
m.rest(154, [(0, 0), (154, 3)], [(0, .45), (154, .45)], layers=[m.bend((0, 0), (26, 58), (50, 60), (77, 0), (103, -58), (127, -60), (154, 0), tail=.16, front=1.)],
       body=[(0, .0, 0, -.34, 4, 0, 0), (28, .10, 0, -.38, 6, 15, 11), (50, .10, 0, -.38, 6, 15, 11), (77, 0, 0, -.34, 4, 0, 0), (105, -.10, 0, -.38, 6, -15, -11), (127, -.10, 0, -.38, 6, -15, -11), (154, 0, 0, -.34, 4, 0, 0)],
       fins=[(0, 2, 0), (154, 2, 0)], head=[(0, (5, 0, 0)), (154, (5, 0, 0))])
H = 28          # it swims up over him in two strokes, tips over on its breast fins and drives the hammer down on him; there it holds him to the floor, the tail beating on high, and grinds the hammer to both sides, as it pins a ray in the sand
m.swim('attack', 70, [m.bend((0, 0), (H + 2, 0), (H + 6, 34), (H + 11, -34), (H + 16, 26), (H + 21, 0), (70, 0), tail=.35, front=1.1), {
    'body': dict(loc=[(0, Z), (7, (0, .12, -.05)), (14, (0, -.10, .50)), (20, (0, -.45, 1.02)), (24, (0, -.95, 1.05)), (H, (0, -1.45, .42)), (H + 3, (0, -1.50, .26)), (H + 7, (0, -1.50, .32)), (H + 12, (0, -1.50, .27)), (H + 17, (0, -1.45, .34)), (H + 25, (0, -1.10, .42)), (58, (0, -.35, .12)), (70, Z)],
                 rot=[(0, Z), (7, (4, 0, 0)), (14, (-24, 0, 0)), (19, (-16, 0, 0)), (24, (16, 0, 0)), (H, (42, 0, 0)), (H + 3, (46, 0, 0)), (H + 17, (43, 0, 0)), (H + 25, (4, 0, 0)), (H + 31, (-6, 0, 0)), (70, Z)]),
    'neck': dict(rot=[(0, Z), (14, (-4, 0, 0)), (22, (-10, 0, 0)), (H, (10, 0, 0)), (H + 17, (8, 0, 0)), (H + 26, Z), (70, Z)]), 'head': dict(rot=[(0, Z), (14, (-4, 0, 0)), (22, (-14, 0, 0)), (H, (-8, 0, 0)), (H + 17, (-10, 0, 0)), (H + 26, Z), (70, Z)]),      # drawn back, then flat on its broad side
    'jaw': dict(rot=[(0, Z), (10, (-8, 0, 0)), (H + 14, (-8, 0, 0)), (70, Z)]),
    **{f'pec1.{s_}': dict(rot=[(0, Z), (9, (0, 14 * q, 12 * q)), (17, (0, 8 * q, 10 * q)), (23, (0, -24 * q, -14 * q)), (H + 1, (0, -16 * q, -8 * q)), (H + 17, (0, -20 * q, -10 * q)), (H + 26, (0, 8 * q, 0)), (60, Z), (70, Z)]) for s_, q in (('L', 1), ('R', -1))},
    'fx_arc': dict(scale=[(0, 0), (70, 0)]),
    'fx_wave': dict(scale=[(0, 0), (H + 1, 0), (H + 6, .75), (H + 13, 1.05), (H + 17, 0), (70, 0)], rot=[(0, Z), (70, (0, 0, 60))], loc=[(0, (0, -.25, 0)), (70, (0, -.25, 0))]),       # the water of the floor, pressed out under the hammer
    'fx_wave2': dict(scale=[(0, 0), (H + 14, 0), (H + 18, .7), (H + 24, 1.0), (H + 28, 0), (70, 0)], loc=[(0, (0, -.25, 0)), (70, (0, -.25, 0))]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 4, .9), (H + 10, 1.15), (H + 15, 0), (70, 0)], loc=[(0, (0, -.2, .45)), (H, (0, -.2, .45)), (H + 6, (0, -.3, .4)), (H + 15, (0, -.4, -.1)), (70, (0, -.4, -.1))]),
}], strokes=[(0, 0), (7, .35), (13, 1.0), (19, 1.75), (24, 2.0), (H, 2.4), (H + 9, 3.2), (H + 18, 4.0), (56, 5.0), (70, 6)], gain=[(0, 1), (7, .8), (13, 1.35), (20, 1.0), (24, .5), (H, .9), (H + 16, 1.0), (H + 24, 1.1), (70, 1)], extra=range(71), step=1, hit=H, rear=[(0, 1), (6, .3), (12, 0), (H + 16, 0), (58, .95), (70, 1)])
guard(m, 60, turn=-40, roll=-8, curl=9, rot=(-6, 0), lift=.12, at=(0, -.75, 1.15), R=1.35)      # it turns its flank, coils, and looks over the end of the hammer
E = 66          # the entrance: hauled up like an anchor, hammer first, pull by pull, and swinging wide to both sides on its chain; then it is let go and falls level
m.swim('summon', E, {
    'body': dict(rot=[(0, (-88, 0, 0)), (8, (-88, 0, 0)), (14, (-88, 20, 0)), (21, (-88, -26, 0)), (28, (-86, 26, 0)), (35, (-82, -24, 0)), (41, (-64, 23, 0)), (46, (-30, -8, 0)), (52, (15, 0, 0)), (58, (-6, 0, 0)), (62, (2, 0, 0)), (E, Z)],
                 loc=[(0, (0, .2, -3.2)), (7, (0, .2, -3.0)), (9, (0, .2, -2.92)), (14, (.10, .2, -1.95)), (17, (0, .2, -2.02)), (21, (-.16, .2, -1.50)), (24, (0, .2, -1.42)), (28, (.20, .2, -.95)), (31, (.02, .2, -.95)), (35, (-.20, .15, -.42)), (41, (.18, .1, -.20)), (46, (0, .05, .24)), (52, (0, -.10, -.10)), (58, (0, 0, .05)), (E, Z)]),
    'head': dict(rot=[(0, Z), (9, (4, 0, 0)), (12, (-6, 0, 0)), (18, (4, 0, 0)), (22, (-6, 0, 0)), (29, (4, 0, 0)), (33, (-8, 0, 0)), (41, (4, 0, 0)), (48, (12, 0, 0)), (53, (-10, 0, 0)), (60, (3, 0, 0)), (E, Z)]),
    'jaw': dict(rot=[(0, (-6, 0, 0)), (40, (-6, 0, 0)), (48, (14, 0, 0)), (54, (-5, 0, 0)), (E, Z)]),
    # the tail swings after the head
    **{b: dict(rot=[(0, Z), (10, Z), (17, (0, 0, 9)), (24, (0, 0, -11)), (31, (0, 0, 11)), (38, (-3, 0, -9)), (45, (-7, 0, 4)), (52, (7, 0, 0)), (57, (5, 0, 0)), (62, (-2, 0, 0)), (E, Z)]) for b in m.tail},
    **{f'pec1.{s}': dict(rot=[(0, (0, 42 * q, 0)), (30, (0, 42 * q, 0)), (40, (0, 34 * q, 0)), (48, (0, -34 * q, 0)), (53, (0, 20 * q, 0)), (60, (0, -4 * q, 0)), (E, Z)]) for s, q in (('L', 1), ('R', -1))},
    **wet(E, 10, 40, up=36, size=1.),
}, cycles=2, gain=[(0, .1), (40, .2), (54, 1), (E, 1)], extra=range(E + 1), step=1)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=36, pitch=24)

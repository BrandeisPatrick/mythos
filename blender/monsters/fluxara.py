"""Fluxara, Manta of the Deep Field: a ray cut into slices. Its wings are eight broad slices, black and white in turn, that lie edge to edge and rise and fall one after another; the body is two halves with
the core between them. In the attack the wings are thrown wide open and the wave that runs through them goes on through the air."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Magnet('fluxara', 'Fluxara, Manta of the Deep Field', centre=(0, .10, 1.25), level=5, atk=2200, defense=1900, attribute='WATER', range='ranged',
           lore='When it passes overhead the instruments bow. The crew bows too, a little late, and pretends to be looking for a dropped screw.')

Z = 1.25
m.part('front', (0, -.02, Z), (0, -.48, Z), 'rig', .9)
g = pebble([(0, -.14, Z + .02), (0, -.42, Z + .03), (0, -.74, Z), (0, -.98, Z - .03)], [(.30, .165), (.35, .19), (.29, .14), (.17, .075)], 2.5, 36, 7)
m.put(g, 'front', art=glass(g.L, (0,), .16, extra=lambda t: (circuit(t, t.wx, -(t.wy + .40), .085, .015, smoothstep(t.n[:, 2], .35, .65)))))
m.part('rear', (0, .22, Z), (0, .56, Z), 'rig', .9)
g = pebble([(0, .34, Z + .02), (0, .56, Z + .02), (0, .84, Z), (0, 1.04, Z)], [(.29, .16), (.29, .165), (.18, .105), (.085, .06)], 2.5, 34, 6)
m.put(g, 'rear', art=ceramic(g.L, (0,), .16, crackle=lambda t: smoothstep(t.wy, .60, .85), extra=lambda t: (
    t.paint(t.ramp(t.n[:, 2], BLACK), t.soft(.165 - np.hypot(t.wx, t.wy - .60)) * smoothstep(t.n[:, 2], .1, .3)), t.paint(CYAN, t.soft(.009 - np.abs(np.hypot(t.wx, t.wy - .60) - .165)) * smoothstep(t.n[:, 2], .1, .3)),
    mark(t, -t.wx, -(t.wy - .60), .25, smoothstep(t.n[:, 2], .2, .4)))))
m.bone('fx_core', (0, .10, Z + .02), (0, .10, Z + .3), 'rig'); m.links['fx_core'] = None
m.add(egg((.17, .135, .14), (0, .10, Z + .02), 28, 15).use(LIGHT).paint('#dffbff'), 'fx_core')
h = egg((.24, .18, .20), (0, .10, Z + .02), 22, 12); h.paint(CYAN); h.col[:, 3] = .22
m.add(h.use('fx'), 'fx_core')
m.link('waist', (0, .10, Z + .02), (0, 1, 0), .275, gap=.17, veil=.0)

# eyes at the sides of the brow; two lobes that reach forward
m.eyes((.262, -.80, Z + .055), (1, -.75, .35), .070, 10, 'front')
m.part('lobe', (.20, -1.00, Z - .04), (.27, -1.18, Z - .05), 'front', .7, mirror=True)
g = pebble([(.215, -1.06, Z - .05), (.275, -1.21, Z - .07), (.255, -1.38, Z - .13)], [(.070, .055), (.078, .055), (.040, .032)], 2.4, 20, 5)
m.put(g, 'lobe.L', True, ceramic(extra=lambda t: (t.paint(INK, t.soft(-t.wy - 1.30)), t.paint(CYAN, t.soft(.008 - np.abs(t.wy + 1.285))))))

# the wings in slices: front edge and back edge of a manta, cut across
NEAR = lambda x: .40 + (np.asarray(x) - .40) * .82                         # the span, drawn in a little
EDGE_X = NEAR([.40, .75, 1.10, 1.45, 1.80, 2.05])
FRONT_ = lambda x: np.interp(x, EDGE_X, (-.66, -.52, -.22, .18, .62, .92))
BACK_ = lambda x: np.interp(x, EDGE_X, (.66, .56, .52, .62, .86, 1.02))
CUT = [tuple(NEAR(q)) for q in ((.40, .862), (.872, 1.272), (1.282, 1.652), (1.662, 2.05))]
par = 'rig'
for i, (x0, x1) in enumerate(CUT):
    if i == 0:
        x0 = .315                                                            # the root lies against the body
    xs = np.linspace(x0, x1, 4)
    lift = lambda x: Z + .05 * (x - .4) + .05 * (x - .4) ** 2
    mid = (FRONT_((x0 + x1) / 2) + BACK_((x0 + x1) / 2)) / 2
    n = f'slice{i}'
    m.part(n, (x0 - .045, mid, lift(x0)), ((x0 + x1) / 2, mid, lift((x0 + x1) / 2)), par, .55, mirror=True)
    pts = [(x, 0, lift(x)) for x in xs]
    ch = [(-FRONT_(x), BACK_(x)) for x in xs]
    last = i == len(CUT) - 1
    g = wing(pts, ch, [.215 - .034 * i - .008 * k for k in range(4)], tip=.55 if last else .10, root=.10, N=18 if last else 14, K=17)

    def black(t, x0=x0, x1=x1):
        f = FRONT_(np.abs(t.wx))
        t.paint(CYAN, t.soft(.011 - np.abs(t.wy - f - .10)) * (t.n[:, 2] > 0))
        xm = (x0 + x1) / 2
        trace(t, np.abs(t.wx) - xm, t.wy, [(0, BACK_(xm) - .12), (0, FRONT_(xm) + .30)], .016, (t.n[:, 2] > .2) * 1.)

    def white(t, x0=x0, x1=x1, i=i):
        f, b = FRONT_(np.abs(t.wx)), BACK_(np.abs(t.wx))
        k = t.soft(f + .115 - t.wy)
        t.paint(INK, k).paint(CYAN, t.soft(.009 - np.abs(t.wy - f - .125)))
        t.paint(INK, t.soft(t.wy - b + .085)); t.paint(CYAN, t.soft(.009 - np.abs(t.wy - b + .098)))
        if i == 1:
            warn(t, np.abs(t.wx) - .905, -(t.wy - .10), .15, (t.n[:, 2] > .2) * 1.)
    m.put(g, n + '.L', True, glass(extra=black) if i % 2 == 0 else ceramic(extra=white))
    for k, q in enumerate((-.28, .28)):                                     # two rings in every cut, one before, one behind
        c = (FRONT_(x0) + BACK_(x0)) / 2 + q * (BACK_(x0) - FRONT_(x0)) * .9
        m.link(f'cut{i}{k}', (x0 - .045, c, lift(x0)), (1, 0, .1), .060 - .013 * i, 'rig' if i == 0 else f'slice{i - 1}.L', n + '.L', gap=.035, r=.011, mirror=True, veil=.45)
    par = n + '.L'

# tail: four beads and a long thorn
p, prev = 'rear', A(0, 1.04, Z)
for i, (y, z, r) in enumerate(((1.20, Z + .01, .068), (1.37, Z + .03, .056), (1.52, Z + .055, .046))):
    c = A(0, y, z); d = unit(c - prev); j = (c + prev) / 2 if i else c - d * r * 1.35
    m.part(f'tail{i}', tuple(j), tuple(c), p, .45)
    m.put(bead(r, r * 1.05, c, d, 18, 11), f'tail{i}', art=glass() if i % 2 == 0 else ceramic())
    m.link(f'tail{i}', tuple(j), d, r * .85, p, f'tail{i}', gap=.03, r=.009, veil=0)
    p, prev = f'tail{i}', c
m.part('thorn', (0, 1.60, Z + .07), (0, 1.80, Z + .11), p, .5)
g = pebble([(0, 1.62, Z + .075), (0, 1.78, Z + .10), (0, 2.06, Z + .17)], [(.036, .036), (.040, .040), (.008, .008)], 2.1, 14, 6)
m.put(g, 'thorn', art=ceramic(extra=lambda t: (t.paint(INK, t.soft(t.wy - 1.90)), t.paint(CYAN, t.soft(.008 - np.abs(t.wy - 1.888))))))

for i in range(3):
    m.bone(f'fx_wave{i}', (0, -1.4, Z), (0, -1.7, Z), 'root')
    q = np.radians(np.linspace(-68, 68, 40))                                # one soft bow of light, thick in the middle, that travels forward
    w = np.cos(q * 1.2) ** .7
    v, col = [], []
    for k, (o, al) in enumerate(((-.42, 0), (-.16, .80), (0, 1.), (.09, 0))):
        for a, ww in zip(q, w):
            v.append(A(np.sin(a) * (1.15 + o * ww), -1.4 + (1 - np.cos(a)) * 1.15 - o * ww * 1.4, Z)); col.append((*rgb('#1fb4e0' if k < 2 else '#e6fcff'), al * min(1, ww * 1.8)))
    n = len(q)
    f = [(k * n + j, k * n + j + 1, (k + 1) * n + j + 1, (k + 1) * n + j) for k in range(3) for j in range(n - 1)]
    G = Geo(np.array(v), f, np.array(col), mat='fx', sharp=180)
    G2 = G.copy(); G2.v = G2.v + A(0, .02, 0); G2.v[:, 2] = Z + (np.abs(np.repeat(np.array([-.42, -.16, 0, .09]), n)) * .9)   # a little body, so that it shows from the side
    m.add(G, f'fx_wave{i}'); m.add(G2, f'fx_wave{i}')
m.halo('hit', (0, -6.3, 1.35), .95, c=CYAN, disc=.28)
m.bubble((1.6, 1.85, .95), (0, .12, Z))

m.stance({'rig': dict(rot=(-3, 0, 0))})
def flap(ph, a=8., base=0.):
    """The beat runs from the body to the tips."""
    out = {}
    for i in range(4):
        v = a * (.55 + .22 * i) * np.sin(2 * np.pi * (ph - .13 * i)) + base
        out[f'slice{i}.L'], out[f'slice{i}.R'] = (0, v, 0), (0, -v, 0)
    return out


zero = flap(0)
rel = lambda *a, **k: {b: tuple(np.array(v) - np.array(zero[b])) for b, v in flap(*a, **k).items()}       # so that every clip begins in the same pose
tail_ = [dict(bones=['tail0', 'tail1', 'tail2', 'thorn'], axis='x', amp=7, cycles=1, lag=.13)]
m.play('idle', 104, {13 * k: add_pose(rel(k / 8), {'rig': dict(loc=(0, 0, .06 * np.sin(2 * np.pi * k / 8)), rot=(0, 2.5 * np.sin(2 * np.pi * k / 8), 0))}) for k in range(1, 8)}, wave=tail_, loop=True, light={26: 1.08, 78: .94})
whip = lambda *v: {b: (x, 0, 0) for b, x in zip(('tail0', 'tail1', 'tail2', 'thorn'), v)}
K = {12: add_pose(rel(0, 0, -20), {'rig': dict(loc=(0, .30, .26), rot=(-20, 14, -8))}, whip(14, 12, 10, 8), m.burst(.05, ('slice', 'front', 'rear'), 1.2)),
     20: add_pose(rel(0, 0, -26), {'rig': dict(loc=(0, .34, .46), rot=(-36, 0, 0))}, whip(26, 22, 18, 14), m.burst(.13, ('slice', 'front', 'rear', 'lobe'), 1.35)),      # the front stands up, the tail hangs down
     25: add_pose(rel(0, 0, 20), {'rig': dict(loc=(0, -.42, .10), rot=(16, 0, 0))}, whip(-8, 14, 20, 20), m.burst(-.015, ('slice', 'front', 'rear'), 1.)),
     28: add_pose(rel(0, 0, 12), {'rig': dict(loc=(0, -.30, .06), rot=(8, 0, 0))}, whip(-34, -26, -10, 6)),                                                             # it slaps down, the tail whips up over it
     32: add_pose(rel(0, 0, 4), {'rig': dict(loc=(0, .02, .10), rot=(-7, 0, 0))}, whip(-20, -34, -30, -22)), 38: add_pose(rel(0, 0, 6), {'rig': dict(loc=(0, .16, .12), rot=(-9, 3, 0))}, whip(8, -8, -22, -26)),
     46: add_pose(rel(.25, 8), {'rig': dict(loc=(0, .06, .10), rot=(-2, -6, 0))}, whip(6, 12, 6, -4)), 58: add_pose(rel(.7, 6), {'rig': dict(loc=(0, 0, .02))}, whip(-3, -2, 4, 6))}
for i, (f, e) in enumerate(((25, 38), (28, 41), (31, 44))):                  # it is born between the lobes and grows until it is as wide as the ray itself
    for fr, v in {f - 1: dict(loc=(0, .1, 0), scale=HID), f: dict(loc=(0, .05, 0), scale=.30), f + 4: dict(loc=(0, -.9, .03), scale=1.0), e - 3: dict(loc=(0, -3.8, .08), scale=1.85), e: dict(loc=(0, -4.9, .10), scale=2.05), e + 2: dict(loc=(0, -5.1, .10), scale=(1.2, 1.2, 1.2)), e + 3: dict(loc=(0, -5.2, .10), scale=HID)}.items():
        K.setdefault(fr, {})[f'fx_wave{i}'] = v
K = dict(sorted(K.items()))
m.play('attack', 74, K, fxk={'hit': {36: 0, 40: .9, 46: 1.1, 53: 0}}, light={20: 1.4, 25: .95}, hit=38)
m.guard(58, extra=add_pose({b: v for b, v in rel(0, 0, 22).items()}, {'rig': dict(loc=(0, .05, -.10), rot=(8, 0, 0))}))
m.rise(57, 9, lift=.0)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='attack', frame=9, yaw=32, pitch=30, zoom=1.25))

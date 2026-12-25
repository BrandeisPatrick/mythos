"""Threscia, Sickle of the Tide: a thresher that is one single curve. From the snout over the back to the point of the tail the whole shark is a sickle, its outer edge ground to a line of cold light;
it lies in the water like a new moon on its back. It does not bite: it turns, once, and the tail comes round through everything that stands there."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

ICE = '#7fdcff'
palette('#122a50', '#050c1c', '#3f74a8')
hull = Hull([(-2.60, 0, .05, .05, .04, 2), (-2.25, 0, .13, .13, .11, 2), (-1.75, 0, .21, .24, .20, 2), (-1.10, 0, .26, .34, .28, 2), (-.40, 0, .26, .37, .30, 2), (.35, 0, .22, .33, .26, 2), (1.05, 0, .16, .25, .20, 2), (1.75, 0, .105, .18, .145, 2),
             (2.45, 0, .06, .12, .10, 2)], nose=.55)
m = Shark('threscia', 'Threscia, Sickle of the Tide', hull, [-1.75, -1.15, -.55, 0, .5, 1.0, 1.5, 2.0, 2.6, 3.2, 3.9, 4.85], jaw=dict(y0=-2.34, y1=-1.86, w=.135, fade=.6),
          type='Thresher', level=6, atk=2300, defense=2000, accent='#7fdcff', range='ranged',
          lore='The sea has one blade, and at every turn of the tide it is drawn.')
m.style = dict(yaw=1.5, tail=1.6, curve=0, droop=0, lag=.4, gape=20, rear=0, lift=0, bank=0, face=0, fins=dict(pec1=1))


def shimmer(t, back):
    """Flecks of light in a long row along the water line, and fine pale scratches over the shoulder."""
    for size, every, seed, lo, hi in ((.036, .19, 4, -.22, .06), (.019, .13, 9, -.05, .30)):
        p, k = t.spots(every, size, seed, on=(t.y * 0, t.y, t.x * .42), vary=.6)
        t.light(.55, p * back * (t.x > lo) * (t.x < hi) * (k > .3), '#cfeaff')


m.body(coat(line=lambda y: -.20 + .04 * np.sin(y * 4), wobble=.06, every=.25, water=0, belly='#8fb4cc', hem='#081428', pattern=shimmer, gill=dict(y=-1.62, step=.062, low=-.42, high=.40, width=.018), nose=(-2.44, -.2, .03)),
       fine=.032, coarse=.05, cols=60, up=.06, down=.04, head=-1.4, inset=.014, chin=.04)
m.gums(.010, colour='#2c2c50')
m.teeth((13, 12), (.070, .058), wide=.55, thick=.38, hook=.42, lean=.32, sizes=(1., .74, .90, .66))
m.eye(-2.02, .34, .054, brow=30, sink=.80, lid=62)
fin_ = lambda **k: finish_fin(rays=1, **k)
m.fin('pec', [(.17, -1.20, -.10), (.46, -.94, -.16), (.80, -.44, -.18), (1.05, .26, -.12)], [(.17, -.74, -.10), (.38, -.56, -.15), (.68, -.14, -.17), (1.03, .32, -.12)], .06, fin_(under='#8fb4cc'), m.finbones('pec', [(.20, -.95, -.11), (.62, -.55, -.17), (.92, .02, -.15)], 'chest'), mirror=True)
m.fin('dors', [(0, -.66, .33), (0, -.40, .56), (0, -.06, .70)], [(0, -.20, .33), (0, -.18, .48), (0, -.03, .69)], .05, fin_())

# ---- the tail runs on into the blade
L_ = 3.3
u = np.linspace(0, 1, 13)
y = 1.50 + L_ * u
up = pchip([1.5, 2.0, 2.45, 3.1, 3.9, 4.8], [.185, .145, .108, .062, .024, .004], y)          # it begins inside the body, as deep as the body is there, and comes out of it without a step
dn = pchip([1.5, 2.0, 2.5, 3.0, 3.6, 4.2, 4.6, 4.8], [.150, .142, .178, .212, .180, .105, .044, .004], y)


def edge(t):
    """The skin of the back runs down over the blade; below it is ground bare, bright to the edge."""
    c, s = t.x, t.y
    t.paint(t.ramp(c, [(0, PAL['deep']), (.35, PAL['main']), (.61, '#3f74a8'), (.65, '#a4cbe2'), (.82, '#d4f0ff'), (1, '#ffffff')]))
    g = t.noise(.10, 7, 3, on='w')
    t.shade(.2, np.clip(g, 0, 1) * (c < .60), PAL['deep']).light(.14, np.clip(-g, 0, 1) * (c < .60), '#a8d4f0')
    t.shade(.5, t.band(c, .61, .025, .008), '#081428')
    t.paint(t.ramp(c, [(0, PAL['deep']), (.40, PAL['main']), (.585, '#3f74a8'), (.61, '#8fb4cc'), (1, '#a9c8dc')]), smoothstep(-s, -.36, -.16))


w = m.fin('whip', [(0, a, b) for a, b in zip(y, up)], [(0, a, -b) for a, b in zip(y, dn)], .12, edge, res=6, chord=15, flare=1.0)
m.own(w, m.spine(w.v[:, 1]))
k = np.linspace(.30, .992, 60)                       # the ground edge is a thread of light
low = np.interp(k, u, dn)
m.ride(tube(np.stack([0 * k, 1.50 + L_ * k, -low - .004], 1), .017 * np.sin(np.linspace(.25, math.pi - .12, 60)) ** .6, 6, 1, sharp=180).paint('#e8faff').use('glow:' + ICE))

# ---- one clean arc: everything is laid round a circle, the back inside, the belly and the edge outside. The bone body sits in the middle of the circle.
RAD, HIGH = (2.6 + 1.5 + L_) / math.radians(212.), 1.92


def lay(P):
    P = np.asarray(P, float)
    a = P[..., 1] / RAD
    return np.stack([P[..., 0], (RAD - P[..., 2]) * np.sin(a), HIGH - (RAD - P[..., 2]) * np.cos(a)], -1)


for g in m.parts:
    g.p0 = g._p0().copy()
    g.v = lay(g.v)
m.bones = {b: (h, t, p) if b == 'root' else (A(0, 0, HIGH), A(0, 0, HIGH + .3), p) if b == 'body' else (lay(h), lay(t), p) for b, (h, t, p) in m.bones.items()}

# ---- water. The first two arcs belong to the sickle and are always there; the others are the cut
MID = A(0, 0, HIGH)
ring_ = lambda *a, **k: crescent(*a, **k).rot(0, 0, 90).move(*MID)
for n, r0, r1, a0, a1, al in (('fx_arc', RAD + .12, RAD + .46, 206, 346, .95), ('fx_arc2', RAD + .54, RAD + .62, 222, 332, .65)):
    m.bone(n, MID, MID + A(0, 0, .3), 'body')
    m.add(ring_(r0, r1, a0, a1, colour='#2f9cf0', seg=56, alpha=al), n)
for n, r0, r1, a0, a1 in (('fx_cut', RAD - .35, RAD + .75, 20, 250), ('fx_cut2', RAD + .2, RAD + .95, -150, 10)):
    m.bone(n, MID, MID + A(0, 0, .3), 'body')
    m.add(ring_(r0, r1, a0, a1, colour='#3fa8f4', seg=64, alpha=.9), n)
FAR = -6.6
m.bone('fx_blade', (0, FAR, 1.25), (0, FAR, 1.55), 'root')          # the cut goes on without it: one flat sickle of water that flies out
m.add(crescent(1.5, 2.5, 196, 344, colour='#3fa8f4', seg=48, alpha=1.).rot(-90, 0, 0).rot(0, -16, 0).move(0, FAR + 2.1, 1.25), 'fx_blade')
m.bone('fx_splash', (0, FAR, 1.2), (0, FAR, 1.5), 'root')
m.add(drops(16, 1., (.03, .075), 5, shape=lambda r: A(r.uniform(-1.3, 1.3), r.uniform(-.5, .4), r.uniform(-.5, .7))).move(0, FAR, 1.2), 'fx_splash')
pool(m, 1.5)

m.stance({})
Z = (0, 0, 0)
TURN0, LEAN = 16, -58                                # how it lies: turned in its own plane, and leaned over so that the whole sickle is seen from above
plain_swim = m.swim


def sickle(name, L, tracks=None, turn=None, lean=None, yaw=None, loc=None, arcs=None, flex=None, **kw):
    """turn: degrees round its own circle (the sweep); lean: how flat it lies; flex: how much the tail closes."""
    T = dict(tracks or {})
    at = lambda k, f: float(pchip([q[0] for q in k], [q[1] for q in k], f)) if k else 0.
    T['body'] = dict(rot=[(f, (TURN0 + at(turn, f), LEAN + at(lean, f), at(yaw, f))) for f in range(L + 1)], loc=loc or [(0, Z), (L, Z)])
    for i, b in enumerate(m.tail):
        T[b] = dict(rot=[(f, (at(flex, f) * (.4 + .12 * i) + 1.5 * math.sin(2 * math.pi * f / L * kw.get('cycles', 1) - .5 * i), 0, 0)) for f in range(L + 1)])
    for n, s_ in (('fx_arc', 1), ('fx_arc2', -1)):
        T[n] = dict(scale=arcs or [(0, 1), (L, 1)], rot=[(f, (4 * s_ * math.sin(2 * math.pi * f / L), 0, 0)) for f in range(0, L + 1, 3)] if L % 3 == 0 else [(0, Z), (L, Z)])
    plain_swim(name, L, T, step=1, **kw)


sickle('idle', 90, cycles=1, loop=True, bob=.05, turn=[(0, 0), (22, 3), (68, -3), (90, 0)], flex=[(0, 0), (45, 1.2), (90, 0)])
H = 32
sickle('attack', 78, {
    'jaw': dict(rot=[(0, Z), (14, (-12, 0, 0)), (26, (6, 0, 0)), (44, (-14, 0, 0)), (62, Z), (78, Z)]),
    'fx_cut': dict(scale=[(0, 0), (17, 0), (22, .9), (30, 1.05), (36, 0), (78, 0)]),
    'fx_cut2': dict(scale=[(0, 0), (20, 0), (25, .9), (33, 1.05), (39, 0), (78, 0)]),
    'fx_blade': dict(scale=[(0, 0), (23, 0), (26, .7), (H, 1), (H + 5, 1.15), (H + 10, 0), (78, 0)], loc=[(0, (0, 4.4, .1)), (23, (0, 4.4, .1)), (H, Z), (H + 10, (0, -1.1, 0)), (78, (0, -1.1, 0))]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 5, 1), (H + 12, 1.4), (H + 16, 0), (78, 0)], loc=[(0, Z), (H, Z), (H + 16, (0, 0, -.5)), (78, (0, 0, -.5))]),
}, cycles=2, hit=H, extra=(H,), turn=[(0, 0), (14, -58), (18, -50), (30, 300), (44, 352), (58, 362), (78, 360)], lean=[(0, 0), (14, 8), (22, -20), (36, -20), (60, 0), (78, 0)],
    loc=[(0, Z), (14, (0, .75, .15)), (18, (0, .7, .12)), (27, (0, -1.35, .05)), (34, (0, -1.5, .02)), (56, (0, -.3, .1)), (78, Z)], flex=[(0, 0), (14, -7), (24, 6), (34, 4), (54, -1), (78, 0)],
    arcs=[(0, 1), (12, 1), (18, 0), (40, 0), (58, 1), (78, 1)])
# it sets itself up on edge before its master and turns: a wheel with one spoke of light
m.bone('fx_guard', (0, -.9, 1.6), (0, -.9, 1.9), 'root')
m.add(shell(1.9).move(0, -.2, 1.1), 'fx_guard')
sickle('defend', 66, {
    'jaw': dict(rot=[(0, Z), (13, (-16, 0, 0)), (50, (-16, 0, 0)), (66, Z)]),
    'fx_cut': dict(scale=[(0, 0), (9, 0), (15, .85), (46, .85), (53, 0), (66, 0)]),
    'fx_guard': dict(scale=[(0, 0), (7, 0), (14, 1), (30, 1), (33, 1.08), (39, 1), (50, 1), (56, 0), (66, 0)]),
}, cycles=1, guard=(13, 50), turn=[(0, 0), (13, 120), (50, 640), (66, 720)], lean=[(0, 0), (13, 40), (50, 40), (66, 0)], yaw=[(0, 0), (13, -84), (50, -84), (66, 0)],
    loc=[(0, Z), (13, (0, .3, .95)), (28, (0, .35, .95)), (32, (0, .75, .95)), (40, (0, .35, .95)), (50, (0, .3, .95)), (66, Z)], flex=[(0, 0), (13, 7), (50, 7), (66, 0)], arcs=[(0, 1), (10, 0), (54, 0), (66, 1)])
# the entrance: a moon that rises out of the ring of water, on edge, and leans back into its place
sickle('summon', 76, {
    'jaw': dict(rot=[(0, (-18, 0, 0)), (30, (-18, 0, 0)), (44, (10, 0, 0)), (76, Z)]),
    'fx_pool': dict(scale=[(0, 0), (9, 1), (34, 1.05), (48, 1.25), (54, 0), (76, 0)], rot=[(0, Z), (76, (0, 0, 70))]),
    'fx_pool2': dict(scale=[(0, 0), (12, 0), (24, 1), (40, 1.5), (46, 0), (76, 0)], rot=[(0, Z), (76, (0, 0, -60))]),
    'fx_spray': dict(scale=[(0, 0), (13, 0), (24, 1.1), (36, 1.4), (42, 0), (76, 0)], loc=[(0, Z), (24, (0, 0, .25)), (42, (0, 0, -.1)), (76, Z)]),
    'fx_cut': dict(scale=[(0, 0), (24, 0), (32, .9), (46, 1), (54, 0), (76, 0)]),
}, cycles=1, turn=[(0, -250), (12, -250), (40, -40), (56, 6), (76, 0)], lean=[(0, 56), (30, 56), (46, 26), (62, -3), (76, 0)],
    loc=[(0, (0, .2, -5.2)), (12, (0, .2, -5.0)), (34, (0, .1, .9)), (44, (0, 0, 1.15)), (62, (0, 0, -.04)), (76, Z)], flex=[(0, 8), (30, 8), (50, -3), (76, 0)], arcs=[(0, 0), (50, 0), (66, 1), (76, 1)])

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=74, pitch=36, fill=.82)

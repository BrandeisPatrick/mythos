"""Engrenix, one brass cog out of the tower: ten thick round teeth, a midnight blue web, a hub with one amber light. Nothing else.
It stands on two teeth and rocks to the beat. It strikes as a wheel does: it turns its edge to him, spins on the spot, and rolls through him."""
import os
import sys
V = int(os.environ.get("V", "1"))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('engrenix', 'Engrenix, Lost Tooth of the Tower', H=1.4, role='small', attribute='LIGHT', type='Machine', level=3, atk=1300, defense=2200, accent='#ffcf70', range='melee', reach=3.0,
          lore='The day it fell out of the tower, the clock stood still. It has been rolling home ever since, and the way is uphill.')
R, N, TH = .60, 10, .30
M = 2 * R / N
RO = R + .80 * M
Z = RO * math.cos(math.radians(18)) + .005                                  # it stands on two teeth
c.bone('body', (0, 0, 0), (0, 0, .3), 'root')                               # leans and turns on the floor
c.bone('wheel', (0, 0, Z), (0, -.2, Z), 'body')                             # turns about its axle
c.axes['wheel'] = A(0, 1, 0)


def outline(n=22):
    """Ten round teeth: a smooth wave with flat tips."""
    a = np.linspace(0, 2 * np.pi, N * n, endpoint=False)
    k = np.cos((a - math.radians(18)) * N)
    s = np.sign(k) * np.abs(k) ** .55
    return a, R + M * (.80 * np.clip(s, 0, 1) + .58 * np.clip(s, -1, 0))


a, ro = outline()
RI = .395
h = TH / 2
prof = [(np.full(len(a), RI), -.060), (np.full(len(a), RI + .012), -h + .03), (np.full(len(a), RI + .045), -h), (ro - .055, -h), (ro - .016, -h + .018), (ro, -h + .055),
        (ro, h - .055), (ro - .016, h - .018), (ro - .055, h), (np.full(len(a), RI + .045), h), (np.full(len(a), RI + .012), h - .03), (np.full(len(a), RI), .060)]
k_, n_ = len(prof), len(a)
v = np.stack([np.stack([r * np.sin(a), np.full(n_, y), r * np.cos(a)], 1) for r, y in prof], 1).reshape(-1, 3)
f = [(i * k_ + j, i * k_ + j + 1, ((i + 1) % n_) * k_ + j + 1, ((i + 1) % n_) * k_ + j) for i in range(n_) for j in range(k_ - 1)]
rim = Geo(v, f, sharp=48)
if rim.normals()[3] @ (rim.v[f[3][0]] * [0, 1, 0]) < 0:
    rim.f = [q[::-1] for q in rim.f]


def brass_rim(t):
    brass(t)
    r, w = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
    side = smoothstep(np.abs(t.n[:, 1]), .6, .9)
    g = t.soft(.008 - np.abs(r - .455)) * side                              # one groove round the web, one mark on every tooth
    t.shade(.65, g, '#6a2a1a').raise_(-.007, g)
    d = ((w - math.radians(18)) / (2 * np.pi / N) + .5) % 1 - .5
    q = np.abs(d * 2 * np.pi / N * r) / .042 + np.abs(r - .575) / .055
    o = t.soft((1 - q) * .035) * side
    t.paint(NIGHT, o).raise_(-.006, o)
    b = t.soft(.036 - np.abs(t.y)) * (1 - side) * t.soft(r - RI - .06)      # a blue band runs round the edge: seen from the side it is still ours
    t.paint(NIGHT, b).raise_(-.005, b)
    t.light(.35, smoothstep(r, R + .2 * M, RO) * (1 - side) + .5 * t.soft(r - R - .45 * M) * side)


c.add(fresh(rim.move(0, 0, Z)).use('metal').surface('smooth').brush(lambda t: (setattr(t, 'z', t.z - Z), brass_rim(t))), 'wheel')


def web(t):
    r, w = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
    t.paint(t.ramp(r, [(.12, NIGHT_HI), (.25, NIGHT), (.40, NIGHT_LO)]))
    guilloche(t, t.x, t.z, t.soft(.375 - r) * t.soft(r - .19), 20, .16, .40, 2.2, .003)
    g = t.soft(.009 - np.abs(r - .375))
    t.paint(BRASS, g).raise_(.004, g)


def hub(t):
    brass(t)
    r = np.hypot(t.x, t.z)
    t.shade(.5, t.soft(.008 - np.abs(r - .143)), '#6a2a1a')
    q = t.soft((1 - np.abs(t.x) / .088 - np.abs(t.z) / .126) * .07)         # the stone sits in a blue lozenge
    t.paint(NIGHT, q)


for q in (0, 180):
    c.add(disc([(0, .062), (.20, .062), (.34, .058), (RI + .01, .055)], 72).rot(z=q).move(0, 0, Z).use('bone').surface('smooth').brush(web), 'wheel')
    c.add(disc([(0, .130), (.128, .130), (.158, .118), (.174, .092), (.178, .05)], 40).rot(z=q).move(0, 0, Z).use('metal').surface('smooth').brush(hub), 'wheel')
    nn = A(0, -1 if q == 0 else 1, 0)
    if q: c.gem(A(0, 0, Z) + nn * .128, nn, .165, 'wheel', w=.70)

if V == 1:                                                                    # it kept the hands of its clock: they stay upright on the axle while the wheel turns, one short, one long
    c.bone('long', (0, -.19, Z), (0, -.4, Z), 'body'); c.bone('short', (0, -.19, Z), (0, -.4, Z), 'body'); c.axes['long'] = c.axes['short'] = A(0, 1, 0)
    c.add(disc([(0, .150), (.120, .150), (.150, .138), (.165, .105), (.17, .05)], 48).move(0, 0, Z).use('metal').surface('smooth').paint('#d89a3c'), 'body')
    for b, L_, w, y, col in (('long', .54, .056, -.215, '#fff0d0'), ('short', .36, .078, -.185, '#ffd98a')):
        c.add(tube([(0, y, Z - .10), (0, y, Z + L_ * .30), (0, y, Z + L_ * .62), (0, y, Z + L_ * .74), (0, y, Z + L_)], [(w * .55, .018), (w * .60, .018), (w * .75, .018), (w * 1.35, .018), (.004, .006)], 12, 4, up=(0, 1, 0), sharp=180).paint(col).use('metal').surface('smooth'), b)
    c.add(ball((.060, .040, .060), 24, 14).move(0, -.215, Z).paint('#ffcf70').use('metal').surface('smooth'), 'body')
else:                                                                         # three little wheels run round its hub, each the other way, as in a watch
    c.gem(A(0, -.128, Z), A(0, -1, 0), .150, 'wheel', w=.70)
    for i in range(3):
        a = 2 * np.pi * i / 3 + .5; o = A(.285 * math.sin(a), -.115, Z + .285 * math.cos(a)); c.bone(f'pin{i}', tuple(o), tuple(o + A(0, -.2, 0)), 'wheel'); c.axes[f'pin{i}'] = A(0, 1, 0); w_ = np.linspace(0, 2 * np.pi, 120, endpoint=False); r_ = .098 + .016 * np.clip(2.2 * np.cos(9 * w_), -1, 1)
        P_ = [(np.zeros(120) + .03, -.045), (r_ - .012, -.045), (r_, -.032), (r_, .02), (np.zeros(120) + .03, .02)]; g_ = Geo(np.stack([np.stack([q * np.sin(w_), np.full(120, y), q * np.cos(w_)], 1) for q, y in P_], 1).reshape(-1, 3), [(j * 5 + k, j * 5 + k + 1, ((j + 1) % 120) * 5 + k + 1, ((j + 1) % 120) * 5 + k) for j in range(120) for k in range(4)], sharp=40)
        if g_.normals()[0] @ A(0, -1, 0) < 0: g_.f = [q[::-1] for q in g_.f]
        c.add(g_.move(*o).paint('#f0c060').use('metal').surface('smooth'), f'pin{i}'); c.add(ball((.036, .024, .036), 18, 10).move(*(o + A(0, -.05, 0))).paint('#b43a2a').use('gem').surface('smooth'), f'pin{i}')

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), .75, .10, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -.80, .80), (0, -1, 0), .68, .10)
c.fx_sparks('fx_spark', (0, -2.9, .55), .70, 9, .09)
c.fx_sparks('fx_grind', (0, 0, .10), .42, 6, .08, normal=(0, 0, 1), seed=4)
c.ready()
turn = lambda L, a, b=0: {f: ({'long': (0, a * f / L, 0), 'short': (0, 115 + b * f / L, 0)} if V == 1 else {f'pin{i}': (0, -a * f / L, 0) for i in range(3)}) for f in range(0, L + 1, 2)}

STEP = 360 / N
P = lambda y=0, z=0, yaw=0, lean=0, roll=0, sc=1.: {'body': dict(loc=(0, y, z), rot=(lean, roll, yaw), scale=sc)}
# at rest it rocks from one tooth to the other, one beat to the left, one to the right
rock = lambda L, n, d: {int(L * i / (2 * n)): {'body': dict(loc=(0, 0, .012 * (i % 2)), rot=(0, d * [0, 1, 0, -1][i % 4], 0))} for i in range(2 * n + 1)}
c.play('idle', 96, turn(96, 360, 30), rock(96, 2, 5.5), {0: {'wheel': (0, 0, 0)}, 96: {'wheel': (0, 0, 0)}}, loop=True)

L, HIT = 66, 30
c.play('attack', L, turn(L, 2160, 360), c.run('wheel', {0: 0, 5: 12, 9: 0, 18: -400, HIT: -1080, HIT + 8: -1440, HIT + 16: -1620, 56: -1440 - 5 * STEP, L: -1440 - 5 * STEP}, 2),
       {0: P(), 6: P(.10, -.02, 40), 10: P(.18, .0, 88, 0, 0), 18: P(.26, -.03, 90, 0, 0, (1.0, 1.0, .97)), 23: P(-.55, .05, 90), HIT: P(-1.95, .04, 90, 0, 0), HIT + 4: P(-2.30, .02, 90, 0, 0, (1., 1., .97)), HIT + 9: P(-2.25, .10, 90, 0, 0), HIT + 15: P(-1.45, .03, 90, 0, 0),
        HIT + 21: P(-.60, .02, 84), HIT + 26: P(-.25, .02, 50), 61: P(-.03, 0, 6), L: P()},
       c.show('fx_grind', (9, .4, (0, .30, 0)), (13, 1.1, (0, .45, .05)), (18, .8, (0, .6, .05)), (21, .02, (0, .7, .05))),
       c.show('fx_spark', (HIT, .3), (HIT + 6, 1.2), (HIT + 12, .5)), hit=HIT)

G0, G1, D = 12, 45, 60                                                      # it turns its face to him and spins: a wheel nobody reaches into
c.play('defend', D, turn(D, 1080, 360), c.run('wheel', {0: 0, 10: 40, G1: 600, D: 720}, 3), {0: P(), 8: P(.04, .06, 0, -8), G0: P(.05, -.02, 0, -6, 0, (1.05, 1.0, .97)), 26: P(.05, 0, 0, -6), 30: P(.16, 0, 0, -11), 36: P(.05, 0, 0, -6), G1: P(.05, 0, 0, -6), 53: P(0, .02, 0, 2), D: P()},
       c.show('fx_wall', (9, .2), (14, 1.1), (18, 1.), (G1, 1.), (51, .1)), guard=(G0, G1))

S = 70                                                                      # it falls out of the light on its edge, spins like a coin, and comes to rest
c.play('summon', S, turn(S, -720, -360), {0: {'wheel': (0, 0, 0)}, S: {'wheel': (0, 0, 0)}},
       {0: P(0, 2.2, -900, 0, 0, .7), 6: P(0, 1.4, -780), 12: P(0, .02, -660, 0, 0, (1.05, 1.05, .90)), 16: P(0, .26, -570), 21: P(0, 0, -465, 0, 0, (1.03, 1.03, .95)), 27: P(0, .06, -350, 6), 33: P(0, .02, -245, 10), 39: P(0, .02, -155, 14), 46: P(0, .0, -75, 11), 54: P(0, 0, -18, 6), 62: P(0, 0, 3, -2), S: P()},
       c.show('fx_ring', (11, .3), (19, 1.3), (27, 1.8), (32, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=10, zoom=1.05), ao=0 if '--draft' in sys.argv else .5)
"""Courtoise, Keeper of the Paint: a basketball hoop built as the gate of a fortress. Two towers, between them a board of night blue glass that runs in rails like a portcullis,
the great ring with a net of golden chain, and before it the painted parquet it keeps. Its boast: the gate comes down, and nothing passes the paint."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from sports_things import *

c = Thing('courtoise', 'Courtoise, Keeper of the Paint', H=3.7, role='medium', attribute='EARTH', level=5, atk=1800, defense=2600, accent='#ffd27a', range='ranged',
          lore='Kings were turned away at this gate, and so were three champions of the league. It opens only for a ball that comes from very far, and then it sends one back.')
c.bone('body', (0, 0, .30), (0, 0, .7), 'root')
TX, TY = 1.42, .42                                                           # the towers


# ---------------------------------------------------------------- the floor: parquet, the painted lane, a step of dark steel
def parquet(t):
    x, y = t.wx, t.wy
    i = np.floor(x / .105)
    v = y / .62 + (i % 3) * .37
    j = np.floor(v)
    q = np.abs(np.sin((i * 7.13 + j * 3.77 + 1) * 12.9898) * 43758.5453) % 1
    g = t.noise(.05, 3, 2, stretch=(1, 9, 1))
    t.paint(t.ramp(q * .6 + g * .25 + .2, [(0, '#8a5026'), (.5, '#c5823f'), (1, '#e6b06a')]))
    t.shade(.5, np.maximum(t.soft(.0035 - np.abs((x / .105) % 1 - .5 + .5 - 1 * ((x / .105) % 1 > .5)) * .105), t.soft(.0035 - np.abs((v % 1) - 1 * ((v % 1) > .5)) * .62)), '#3a1a10')
    r = np.hypot(x, y + .62)
    lane = np.maximum(t.soft(.62 - np.abs(x)) * (y > -.62), t.soft(.62 - r))
    navy(t, lane * .94)
    L = np.maximum(t.soft(.016 - np.abs(np.abs(x) - .62)) * (y > -.62), np.maximum(t.soft(.016 - np.abs(r - .62)) * (y < -.60), t.soft(.016 - np.abs(y + .62)) * (np.abs(x) < .62)))
    ivory(t, L)
    a = np.arctan2(x, -(y + .62))
    s = np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2
    gold(t, t.soft(.07 + .24 * np.clip(s - .5, 0, .5) * 2 - r), .002)
    t.shade(.45, t.hollow, '#2a1030')


def step(t):
    navy(t)
    gold(t, np.maximum(t.band(t.wz, .055, .035), t.band(t.wz, .175, .022)))
    shine(t, .85)


o = [(-1.95, .95), (-1.95, -.72), (-1.45, -1.30), (1.45, -1.30), (1.95, -.72), (1.95, .95)]
put(c, firm(extrude([(x, -y) for x, y in o], .22, .03)).rot(90, 0, 0).move(0, 0, .11), step, 'body', 'metal')
put(c, firm(extrude([(x * .955, -y * .945) for x, y in o], .04, .010)).rot(90, 0, 0).move(0, 0, .232), parquet, 'body', 'bone')

# ---------------------------------------------------------------- two towers
a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
sq = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .35, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .35], 1)


def tower(t):
    x = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    u = np.where(x, t.wy - TY, np.abs(t.wx) - TX)
    side = np.maximum(np.abs(t.n[:, 0]), np.abs(t.n[:, 1])) > .7
    course, w = .165, .26
    k = np.floor(t.wz / course)
    v = u / w + (k % 2) * .5
    i = np.floor(v)
    q = np.abs(np.sin((i * 7.13 + k * 3.77 + 1) * 12.9898) * 43758.5453) % 1
    t.paint(t.ramp(t.n[:, 2] + (q - .5) * .5, [(-1, IV_LO), (0, IV), (1.0, IV_HI)]))
    j = np.maximum(t.soft(.007 - np.abs((t.wz / course + .5) % 1 - .5) * course), t.soft(.007 - np.abs((v + .5) % 1 - .5) * w)) * side
    t.shade(.55, j, '#4a3048').raise_(-.010, j)
    win = side * (~x) * t.soft(.055 - np.abs(u)) * t.soft(.26 - np.abs(t.wz - 1.55) - np.abs(u) * 1.2)     # one tall slit of light
    gold(t, side * (~x) * t.soft(.080 - np.abs(u)) * t.soft(.31 - np.abs(t.wz - 1.55) - np.abs(u) * 1.2))
    t.paint(t.ramp(t.wz, [(1.3, '#fff0b0'), (1.8, '#ffa838')]), win)
    navy(t, t.soft(.52 - t.wz) + t.band(t.wz, 2.80, .20) * 1.)
    gold(t, np.maximum.reduce([t.band(t.wz, z, .035) for z in (.30, .53, 2.68, 2.92)]))
    e = t.soft(.062 - np.abs(((u / .19) % 1) - .5) * .19 - np.abs(t.wz - 2.80) * .8) * side
    gold(t, e)
    light(t, .76, '#3a1a5a', .7, .05)


def roof(t):
    x = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    u = np.where(x, t.wy - TY, np.abs(t.wx) - TX)
    h, rim, k = t.scales(u, t.wz, .11, 1.0)
    t.paint(t.ramp(t.wz + h * .2, [(3.1, NV_LO), (3.5, NV), (4.0, NV_HI)]))
    t.shade(.25, k).shade(.65, rim, '#05070f').raise_(.012, h)
    gold(t, t.soft(3.17 - t.wz))
    gold(t, t.soft(t.wz - 4.05))
    light(t, .95, '#4a1020', .6, .05)


for x in (1, -1):
    T = lambda rows, **k: tube([(x * TX, TY, z) for _, z in rows], [(r, r) for r, _ in rows], res=1, section=sq, cap='flat', sharp=45, **k)
    put(c, T([(.40, .23), (.40, .30), (.34, .34), (.32, .52), (.27, .56), (.27, .75), (.262, 1.2), (.255, 1.7), (.248, 2.2), (.245, 2.55), (.245, 2.62), (.33, 2.70), (.33, 2.90), (.37, 2.94), (.37, 3.06)]), tower)
    put(c, T([(.40, 3.05), (.40, 3.12), (.27, 3.26), (.15, 3.60), (.065, 4.00), (.018, 4.22)]), roof)
    put(c, lathe([(0, -.10), (.05, -.08), (.035, .0), (.085, .08), (.075, .15), (.03, .20), (.018, .36), (0, .40)], 20, 2, 180).move(x * TX, TY, 4.24), solid(gold), 'body', 'metal')
    put(c, tube([(x * 1.13, TY, .24), (x * 1.13, TY, 2.88)], [(.055, .075)] * 2, 4, 1, cap='flat', section=[(1, 1), (-1, 1), (-1, -1), (1, -1)], sharp=30), solid(iron), 'body', 'metal')   # the rail of the gate

# the bridge between them, and the wheels that carry the gate
put(c, firm(block((2.36, .34, .30), 1., .03, 2)).move(0, TY + .02, 3.02), lambda t: (navy(t), gold(t, np.maximum(t.band(t.wz, 2.895, .03), t.band(t.wz, 3.145, .03))), gold(t, t.soft(.075 - np.abs(((t.wx / .30) % 1) - .5) * .30 - np.abs(t.wz - 3.02) * .9)), shine(t, .9)), 'body', 'metal')
MER = [firm(block((.20, .30, .20), .92, .025, 1), 1).move(q * .39, TY + .02, 3.26) for q in (-2, -1, 1, 2)]
put(c, join(MER), lambda t: (ivory(t), gold(t, t.soft(t.wz - 3.32)), light(t, .95, '#3a1a5a', .6, .05)))
c.gear('w', (0, TY - .24, 3.10), (0, -1, 0), .40, 16, 'body', thick=.12, spokes=6)      # one wheel in the middle: two would be eyes over the ring

# ---------------------------------------------------------------- the gate: the board, the ring, the net
Z0 = 2.02                                                                    # the middle of the board at rest
c.bone('gate', (0, TY, Z0), (0, TY, Z0 + .4), 'body')
BW, BH = 1.06, .70
YB = TY - .07


def board_(t):
    x, z = t.wx, t.wz - Z0
    e = np.minimum(BW - np.abs(x), BH - np.abs(z))
    t.paint(t.ramp(z + .25 * x, [(-.8, '#0c1232'), (0, '#1c2c68'), (.8, '#4a6cc0')]))
    s = (x * .8 + z) / .62
    t.light(.16, t.soft(.10 - np.abs(s - np.round(s)) * .62) * t.soft(e - .10), '#a9c8ff')                       # light on the glass
    ivory(t, t.soft(.013 - np.abs(e - .13)))
    q = np.maximum(np.abs(x) - .34, np.abs(z + .12) - .27)
    ivory(t, t.soft(.028 - np.abs(q)))
    gold(t, t.soft(.008 - np.abs(q - .045)))
    orange(t, t.soft(.0, .001) * 0.)
    gold(t, t.soft(.075 - e))
    r = np.minimum(np.hypot((x / .265 - np.round(x / .265)) * .265, np.minimum(np.abs(z - BH + .038), np.abs(z + BH - .038))), np.hypot(np.abs(x) - BW + .038, (z / .233 - np.round(z / .233)) * .233))
    t.shade(.6, t.soft(.017 - r), BRASS_LO).raise_(.008, t.soft(.015 - r))
    light(t, .95, '#1c0e4a', .5, .06)


put(c, firm(block((2 * BW, .12, 2 * BH), 1., .025, 2), 3).move(0, YB, Z0), board_, 'gate', 'bone')
SP = [tube([(x, YB, Z0 - BH + .04), (x, YB, Z0 - BH - .10), (x, YB, Z0 - BH - .26)], [(.050, .040), (.050, .040), (.004, .004)], 6, 1, sharp=40) for x in np.linspace(-.90, .90, 7)]
put(c, join(SP), solid(iron), 'gate', 'metal')                                 # the teeth of the portcullis
for x in (1, -1):
    g = fresh(tube([(x * .72, YB, Z0 + BH - .03), (x * .72, YB, 2.98)], .026, 8, 1))
    k = (g.v[:, 2] > 2.9) * 1.
    c.bend(g.use('metal').surface('smooth').brush(lambda t: (gold(t), t.shade(.6, t.soft((.18 - np.abs((t.wz / .085) % 1 - .5)) * .05), BRASS_LO))[0]), body=k, gate=1 - k)                                      # the chains stay with the bridge above
RR, ZR, YR = .60, Z0 - .36, YB - .06 - .76                                    # the ring stands out over the floor
ring_ = tube([(RR * math.sin(q), YR - RR * math.cos(q), ZR) for q in np.linspace(0, 2 * math.pi, 49)], .050, 10, 1, sharp=180)
put(c, ring_, solid(orange, .9), 'gate', 'metal')
ARM = [tube([(x * .28, YB - .05, ZR + dz), (x * .30, YB - .16, ZR + dz * .6), (x * .30, YR + RR * .87, ZR)], [.050, .045, .040], 8, 3, sharp=180) for x in (1, -1) for dz in (0, -.26)]
put(c, join(ARM + [firm(block((.86, .06, .44), .92, .02, 1), 1).move(0, YB - .075, ZR - .10)]), solid(gold), 'gate', 'metal')
c.bone('net', (0, YR, ZR), (0, YR, ZR - .5), 'gate')
NET, M_ = [], 12
rn = lambda k: RR * (1 - .46 * k ** .8 + .06 * k ** 3)
for d in (1, -1):
    for i in range(M_):
        P = []
        for k in np.linspace(0, 1, 9):
            q = 2 * math.pi * (i + d * k * 2.) / M_
            P.append((rn(k) * math.sin(q), YR - rn(k) * math.cos(q), ZR - .03 - .80 * k))
        NET.append(tube(P, .0165, 5, 1, sharp=180))
g = fresh(join(NET))
k = np.clip((ZR - g.v[:, 2]) / .80, 0, 1)
c.bend(g.use('metal').surface('smooth').brush(lambda t: (gold(t), t.shade(.7, t.soft((.20 - np.abs((t.wz / .055) % 1 - .5)) * .05), '#5a2a08'), light(t, .95))[0]), net=k, gate=1 - k)

# ---------------------------------------------------------------- the ball of light that rests in the ring
BA = A(0, YR, ZR + .20)
c.bone('ball', BA, BA + A(0, 0, .3), 'gate')
c.axes['ball'] = A(1, 0, 0)


def basket_(t):
    d = np.stack([t.x, t.y, t.z], 1)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    t.paint(t.ramp(d[:, 2] - d[:, 1] * .4, [(-1, '#ff9a30'), (0, '#ffc860'), (1, '#fff3c8')]))
    s = np.minimum.reduce([np.abs(d[:, 0]), np.abs(d[:, 2]), np.abs(np.hypot(np.abs(d[:, 0]) - 1.05, d[:, 2]) - .72)])
    t.paint('#8a3a10', t.soft((.036 - s) * .42))


g = ball(.44, 32, 22)
g.p0 = g.v.copy()
c.add(g.rot(12, 0, 24).move(*BA).use('glow:#ffc860').surface('smooth').brush(basket_), 'ball')

# ---------------------------------------------------------------- light of the moves
HIT = A(0, -6.2, 1.2)
c.comet(r=.44, L=3.0, cols=('#fff0c0', '#ffd27a', '#ff9a4a'))
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.3, .24, marks=0)
c.fx_sparks('fx_spark', HIT, 1.6, 12, .15)
c.fx_ring('fx_rim', BA, (0, 0, 1), .95, .2, up=(0, -1, 0), marks=0)
c.fx_ring('fx_wall', (0, -1.75, 1.4), (0, -1, 0), 1.6, .22, marks=0)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 2.3, .24, up=(0, -1, 0), marks=0)
c.ready()
# ================================================================ movement: the wheel turns exactly as far as the gate runs
def gate(k):
    """{frame: metres up}"""
    e = eased(k)
    fr = sorted(set(range(0, int(max(k)) + 1, 2)) | set(k))
    return merge({f: {'gate': dict(loc=(0, 0, e(f)))} for f in fr}, c.run('w', {f: math.degrees(v / .40) for f, v in k.items()}, 2))


net = lambda k: {f: {'net': dict(scale=(w, w, h), rot=(r, 0, 0))} for f, (w, h, r) in k.items()}
bl = lambda k: {f: {'ball': dict(loc=(0, y, z), scale=s, rot=(r, 0, 0))} for f, (y, z, s, r) in k.items()}
b = lambda x=0, y=0, z=0: {'body': dict(rot=(x, 0, 0), loc=(0, y, z))}
c.play('idle', 108, gate({0: 0, 54: .035, 108: 0}), net({0: (1, 1, 0), 27: (1.02, 1.03, 2.5), 54: (1, 1, 0), 81: (1.02, 1.03, -2.5), 108: (1, 1, 0)}), bl({0: (0, 0, 1, 0), 27: (0, .03, 1.04, 0), 54: (0, 0, 1, 0), 81: (0, .03, 1.04, 0), 108: (0, 0, 1, 0)}), loop=True)
H, L = 48, 104
M = BA + A(0, -.1, .7)
# the gate drops, the net is pressed together like a spring, and the ball leaves in a high arc
c.play('attack', L, gate({0: 0, 13: -.62, 18: -.66, 24: .26, 30: .14, 42: .10, 70: 0, L: 0}), net({0: (1, 1, 0), 15: (1.18, .55, 0), 18: (1.20, .50, 0), 23: (.80, 1.40, 0), 29: (1.08, .86, 6), 36: (.97, 1.08, -4), 46: (1, 1, 0), L: (1, 1, 0)}),
       bl({0: (0, 0, 1, 0), 14: (0, -.16, 1.08, 40), 18: (0, -.20, 1.12, 60), 23: (0, .5, 1.05, -60), 24: (0, .6, HIDDEN, 0), 74: (0, 1.2, HIDDEN, 0), 82: (0, .75, 1, 0), 89: (0, -.05, 1.05, 0), 94: (0, .10, 1, 0), 99: (0, 0, 1, 0), L: (0, 0, 1, 0)}),
       {0: b(), 14: b(-2, .04), 24: b(3, -.06), 34: b(-1), 44: b(), L: b()}, c.show('fx_rim', (22, .4), (29, 1.3), (36, 1.6), (40, .02)),
       {k: {'fx_comet': dict(loc=tuple(M + (HIT - M) * u + A(0, 0, 4 * 1.5 * u * (1 - u))), scale=.85 + .4 * u, rot=(math.degrees(math.atan2(-((HIT - M)[2] + 6. * (1 - 2 * u)), 4.8)), 0, 0))} for k, u in ((24, 0), (30, .25), (36, .5), (42, .75), (H, 1.))},
       {23: {'fx_comet': dict(scale=HIDDEN, loc=tuple(M))}, H + 2: {'fx_comet': dict(scale=.1, loc=tuple(HIT))}, H + 3: {'fx_comet': dict(scale=HIDDEN, loc=tuple(HIT))}},
       c.show('fx_hit', (H, .3), (H + 7, 1.3), (H + 14, 1.6), (H + 19, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.25), (H + 17, .5)), hit=H)
# the portcullis falls
D_ = -(Z0 - BH - .26 - .25)
c.play('defend', 68, gate({0: 0, 4: .08, 10: D_, 13: D_ + .05, 16: D_, 46: D_, 62: .04, 68: 0}), {0: b(), 10: b(0, 0, -.02), 13: b(), 68: b()}, net({0: (1, 1, 0), 9: (1.05, .75, 0), 13: (1.12, .60, 0), 46: (1.10, .62, 0), 60: (1, 1, 0), 68: (1, 1, 0)}),
       bl({0: (0, 0, 1, 0), 10: (0, .12, 1, 0), 15: (0, 0, 1, 0), 68: (0, 0, 1, 0)}), c.show('fx_wall', (10, .2), (16, 1.1), (19, 1.), (46, 1.), (52, .1)), guard=(12, 46))
# towers rise out of the ground, the gate runs up between them, a ball falls in from above
L = 96
c.play('summon', L, {0: b(0, 0, -4.5), 26: b(0, 0, .06), 31: b(), L: b()}, gate({0: D_, 34: D_, 54: .10, 60: 0, L: 0}), net({0: (1, 1, 0), 56: (1, 1, 0), 68: (.84, 1.25, 0), 75: (1.06, .90, 0), 84: (1, 1, 0), L: (1, 1, 0)}),
       bl({0: (0, 3.5, HIDDEN, 0), 52: (0, 3.5, HIDDEN, 0), 54: (0, 3.2, 1, 180), 67: (0, -.10, 1.05, 0), 74: (0, .35, 1, 0), 81: (0, -.03, 1, 0), 88: (0, 0, 1, 0), L: (0, 0, 1, 0)}),
       c.show('fx_floor', (4, .4), (18, 1.), (28, 1.35), (34, .02)), c.show('fx_rim', (67, .4), (75, 1.3), (81, 1.5), (85, .02)))
if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=8, zoom=1.08, shift=(.031, -.044)))

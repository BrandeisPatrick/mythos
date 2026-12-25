"""Volanta: a shuttlecock on the wing. The cork is her head and breast, the ring of feathers her tail, two rackets her wings."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('volanta', 'Volanta, Queen of the Long Rally', deck='Sports', role='small', attribute='WIND', type='Winged Beast', level=4,
            atk=1800, defense=1200, accent=ORANGE, range='ranged',
            lore='The rally began before the hall had a roof. She has never touched the floor, and she has buried two umpires and a scoreboard.')
AX = np.array((0, .80, .60)) / math.hypot(.80, .60)                          # from cork to feathers: back and up
C = np.array((0, -.10, 1.02))                                                # the middle of the cork
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .02, .85), (0, .02, 1.2), 'root')
m.bone('tail', C + AX * .25, C + AX * .7, 'hips')
m.bone('head', (0, -.30, 1.20), (0, -.62, 1.30), 'hips')
WR = C + np.array((.24, .08, .20))
m.bone('wing1.L', WR, WR + (.55, .10, .22), 'hips')
m.bone('wing2.L', WR + (.55, .10, .22), WR + (1.10, .24, .52), 'wing1.L')
LEG = {'l': [(.15, .02, .84), (.19, -.10, .48), (.19, .04, .12)]}
quad(m, LEG)
m.mirror_bones()
m.bone('fx_shot', (0, -1.6, 1.4), (0, -1.6, 1.8), 'root')
m.bone('fx_burst', (0, -6.0, 1.2), (0, -6.0, 1.6), 'root')
m.bone('fx_ring', (0, -6.0, 1.2), (0, -6.0, 1.6), 'root')
m.bone('fx_ward', (0, -1.7, 1.2), (0, -1.7, 1.6), 'root')
m.budget = 60000

# ---- cork: leather over it, a band where the feathers begin
ck = lathe(spline([(0, -.36), (.16, -.33), (.27, -.22), (.315, -.05), (.31, .12), (.30, .20), (0, .20)], 3), 40)
ck.p0 = ck.v.copy()


def cork(t):
    tone(t, by=t.wz * 1.6 - 1.9 + t.n[:, 2] * .5)
    a = np.arctan2(t.x, -t.y)
    number(t, '3', (0, .90), .30, 'front')
    t.paint(CHALK, t.soft(t.z - .07, .004)).paint(INK, t.band(t.z, .075, .024, .003) + t.band(t.z, .155, .024, .003))
    t.shade(.3, t.hollow, DUSK)


m.add(hide(ck.aim(C, AX, (0, -1, 0)), cork), 'hips')

# ---- the skirt: sixteen feathers, one cone; their ends make the outline, shafts and two threads are painted
N, L = 16, 1.02
rows, own = [], []
for u in np.linspace(0, 1, 9):
    r, z = .235 + .34 * u ** .9, .10 + L * u
    ang = np.linspace(0, 2 * np.pi, N * 6, endpoint=False)
    k = np.abs(((ang / (2 * np.pi) * N) % 1) - .5) * 2                         # 0 on the shaft, 1 between two feathers
    zz = z - (.17 * k ** 2.2 + .02) * smoothstep(u, .55, 1)
    rr = r + .016 * np.cos(ang * N) * smoothstep(u, .1, .5)
    rows.append(np.stack([rr * np.cos(ang), rr * np.sin(ang), zz], 1))
v = np.vstack(rows)
q = N * 6
sk = Geo(v, [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(8) for j in range(q)], sharp=180).solidify(.018)
sk.p0 = sk.v.copy()


def feathers(t):
    a, r, z = np.arctan2(t.y, t.x), np.hypot(t.x, t.y), t.z
    u = np.clip((z - .10) / L, 0, 1)
    k = (a / (2 * np.pi) * N) % 1 - .5
    d = np.abs(k) * 2 * np.pi * r / N
    t.paint(t.ramp(u, [(0, '#d8c7b4'), (.4, CHALK), (1, '#ffffff')]))
    t.shade(.42, smoothstep(np.abs(k), .36, .5) * smoothstep(u, .25, .5), '#8a6f8a')      # one lies over the next
    b = t.soft(.0 + z - (.70 - .10 * (1 - np.abs(k) * 2)) * L, .006)
    t.paint(t.ramp(u, [(.6, ORANGE), (1, PEACH)]), b)                                      # dipped tips
    t.paint('#fff8ea', t.soft(.013 * (1.2 - u * .5) - d, .003)).raise_(.008, t.soft(.013 - d, .006))
    bb = t.stripes(z - d * .9, .075, .22, soft=.010) * smoothstep(u, .45, .6) * t.soft(d - .02, .01)
    t.shade(.14, bb, DUSK)
    for h in (.30, .47):
        t.shade(.4, t.band(z, h - .012, .045, .01), DUSK).paint(INK, t.band(z, h, .026, .003)).raise_(.008, t.band(z, h, .026, .006))
    t.shade(.35, t.hollow, DUSK)


m.add(cloth_(sk.aim(C, AX, (0, -1, 0)), feathers), 'tail')

# ---- the head: a small cork of its own, a headband, a hooked beak
H0 = np.array((0, -.40, 1.30))
hd = fuse([ball((.215, .22, .205), 22, 14), tube([(0, .26, -.22), (0, .12, -.10), (0, 0, 0)], [.17, .16, .15], 18, 3)], .026, 5, 2200).move(*H0)


def face(t):
    x, y, z = t.wx, t.wy - H0[1], t.wz - H0[2]
    t.paint(t.ramp(t.n[:, 2], [(-1, '#c9b8a4'), (0, CHALK), (1, '#ffffff')]))
    t.paint(t.ramp(t.n[:, 2], [(-1, RUST), (0, ORANGE), (1, PEACH)]), t.edge(z + y * .25, .045, .004))
    t.paint(INK, t.shape([(-.24, -.045), (-.24, .05), (-.05, .085), (.10, .06), (.08, .0), (-.06, -.05)], 'side', on=(x, y, z)))
    t.paint(CHALK, t.band(z + y * .25, .115, .045, .004)).paint(INK, t.band(z + y * .25, .145, .014, .003) + t.band(z + y * .25, .085, .014, .003))
    t.shade(.4, t.hollow, DUSK)


m.add(hide(hd, face), 'head')
fc = (.66, -.74, .06)
ep, en = land(hd, H0 + (.13, -.12, .012), fc)
eyes(m, 'head', ep + en * .003, tuple(en * .85 + np.array(fc) * .15), .070, -18, socket=1.05)
bk = tube([tuple(H0 + q) for q in ((0, -.16, -.03), (0, -.26, -.035), (0, -.38, -.07), (0, -.44, -.16))], [(.075, .065), (.062, .058), (.036, .040), .004] if False else [(.075, .065), (.062, .058), (.036, .040), (.004, .004)], 14, 5)
m.add(shell_(bk, rubber()), 'head')
for i, (x, l) in enumerate(((0, .34), (.055, .27), (-.055, .27))):
    g = leaf(l, .085, .022, .008, .6, -.35, 6).rot(-58, x * 260, 0).move(*(H0 + (x, .06, .17)))
    m.add(cloth_(g, lambda t: tone(t)), 'head')

# ---- wings: rackets, their strings a sheet with a painted net
RL, RW = .56, .40                                                            # the oval
org = np.array((1.02, 0, 0))
aa = np.linspace(0, 2 * np.pi, 40, endpoint=False)
fr = tube([(org[0] + RL * math.cos(a), 0, RW * math.sin(a)) for a in np.append(aa, aa[:2])], .034, 8, 1, 'none', sharp=180)
sh = join([tube([(0, 0, 0), (.16, 0, 0), (.47, 0, 0)], [.05, .042, .026], 10, 3), fr])
sh.p0 = sh.v.copy()


def frame(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, RUST), (0, ORANGE), (1, PEACH)]))
    a = np.arctan2(t.z / RW, (t.x - org[0]) / RL)
    t.paint(CHALK, t.soft(.42 - np.abs(np.abs(a) - 1.15), .02) * t.soft(t.x - .5, .01)).paint(INK, t.soft(.20 - t.x, .004) + t.band(t.x, .33, .04, .004))


st_ = lathe([(0, .008), (1, .008), (1, -.008), (0, -.008)], 40).scale(RL, RW, 1).rot(90).move(*org)
st_.p0 = st_.v.copy()


def strings(t):
    t.paint('#ffe9cf').light(.4, smoothstep(np.hypot((t.x - 1.02) / RL, t.z / RW), .9, .2), '#ffffff')
    e = .085
    for c in ((t.x - org[0]), t.z):
        g = np.abs(((c / e) % 1) - .5) * e
        t.shade(.35, t.soft(.016 - g, .006), DUSK).paint(INK, t.soft(.0085 - g, .003) * .75)
    kickoff(t, (1.02, 0), .20, 'front', on=(t.x, t.y, t.z))
    kickoff(t, (-1.02, 0), .20, 'back', on=(-t.x, t.y, t.z))


tilt = lambda g: g.rot(-38, -24, 14).move(*WR)
m.add(shell_(tilt(sh), frame), bones=['wing1.L', 'wing2.L'], power=4, mirror=True)
m.add(cloth_(tilt(st_), strings), bones=['wing1.L', 'wing2.L'], power=4, mirror=True)

# ---- legs
for k, p in LEG.items():
    m.add(cloth_(rope([np.add(p[0], (-.02, .02, .10)), p[0], p[1], p[2]], [.09, .115, .07, .055], 6, 0, 0), sock(.10, .95, CHALK, ORANGE, (.30, .42))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    f = [tube([(0, 0, .06), (0, 0, -.02), (0, -.02, -.07)], [.066, .07, .07], 12, 3)]
    for an, l in ((-30, .24), (0, .28), (30, .24), (180, .16)):
        d = (math.sin(math.radians(an)), -math.cos(math.radians(an)))
        f.append(tube([(d[0] * .03, d[1] * .03, -.075), (d[0] * l * .6, d[1] * l * .6, -.075), (d[0] * l, d[1] * l, -.105)], [.046, .040, .012], 8, 3))
    ft = fuse(f, .018, 3, 900)
    ft.v[:, 2] = np.maximum(ft.v[:, 2], -.118)
    m.add(cloth_(ft.move(*p[2]), rubber()), f'{k}3.L', mirror=True)

# ---- effects: a small shuttle is smashed
s0 = np.array((0, -1.6, 1.4))
m.add(ball((.085, .10, .085), 14, 10).move(*(s0 + (0, -.10, 0))).paint(ORANGE, 1.).use('fx'), 'fx_shot')
m.add(tube([tuple(s0 + (0, -.05, 0)), tuple(s0 + (0, .12, 0)), tuple(s0 + (0, .30, 0))], [.075, .11, .17], 14, 2, 'none').paint(CHALK, 1.).use('fx'), 'fx_shot')
for i in range(2):
    m.add(ring(.20 + .05 * i, .016, 26, 6).rot(90).move(*(s0 + (0, .42 + .2 * i, 0))).paint(PEACH, alpha=.6 - .2 * i).use('fx'), 'fx_shot')
burst(m, 'fx_burst', (0, -6.0, 1.2), 16, 1.05, .08, CONFETTI)
rings(m, 'fx_ring', (0, -6.0, 1.2))
net(m, 'fx_ward', (0, -1.7, 1.2), 2.4, 1.7)

m.stance(plant(m, {'hips': dict(loc=(0, 0, -.03), rot=(0, 0, -6)), 'head': (4, 0, 10), 'tail': (4, 0, 0)}, {'l': ((.21, -.10, .12), (-.21, .06, .12))}, (.15, -1, 0), 12))
pin(m, LEG)
flap = lambda up, back=0: {**both('wing1', 0, -up, back), **both('wing2', 0, -up * .5, back * .5)}
m.clip('idle', 72, {18: {'head': (3, 0, -10), **flap(-5)}, 36: {'hips': dict(loc=(0, 0, -.03)), 'tail': (-5, 0, 0), 'head': (4, 0, 0), **flap(6)}, 54: {'head': (-4, 0, 8), **flap(-3)}}, loop=True)
air = {f'l{s}': {8: (0, 0, 0), 14: (0, -.1, .55), 22: (0, -.2, .60), 40: (0, -.1, .35), 48: (0, 0, 0)} for s in 'LR'}
P0 = np.array((0, -1.2, 1.55)) - s0
m.clip('attack', 68, fly({8: {'hips': dict(loc=(0, .06, -.20), rot=(8, 0, 4)), **flap(-34)}, 15: {'hips': dict(loc=(0, .10, .62), rot=(-22, 0, 14)), 'head': (18, 0, -8), 'tail': (14, 0, 0), **flap(48, 26)},
                          20: {'hips': dict(loc=(0, .06, .72), rot=(-26, 0, 18)), 'head': (22, 0, -12), 'tail': (16, 0, 0), **flap(54, 34)}, 24: {'hips': dict(loc=(0, -.35, .62), rot=(18, 0, -16)), 'head': (-14, 0, 14), 'tail': (-14, 0, 0), **flap(-14, -58)},
                          31: {'hips': dict(loc=(0, -.36, .50), rot=(14, 0, -14)), 'head': (-12, 0, 12), 'tail': (-8, 0, 0), **flap(-20, -48)}, 41: {'hips': dict(loc=(0, -.12, .26), rot=(-4, 0, 0)), **flap(26)}, 49: {'hips': dict(loc=(0, 0, -.12)), **flap(-10)}},
                         'fx_shot', (22, 24, 34, 36), P0 + (0, 0, .35), np.array((0, -5.8, 1.2)) - s0),
       fx=[dict(bone='fx_shot', start=22, peak=24, hold=34, end=36), dict(bone='fx_burst', start=34, peak=43, hold=44, end=52), dict(bone='fx_ring', start=34, peak=41, hold=42, end=48)], hit=35, ik=air)
shut = lambda y: {'hips': dict(loc=(0, y, -.14), rot=(6, 0, 4)), 'head': (14, 0, -4), 'tail': (-10, 0, 0), **both('wing1', 0, 14, -78), **both('wing2', 0, 4, -30)}
m.clip('defend', 54, {8: shut(0), 20: shut(.12), 38: shut(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
m.clip('summon', 60, {0: {'hips': dict(loc=(0, .1, 1.3), rot=(34, 0, 0)), 'head': (-14, 0, 0), **flap(50, 40)}, 9: {'hips': dict(loc=(0, .05, .8), rot=(20, 0, 90)), **flap(30, 20)}, 17: {'hips': dict(loc=(0, .02, .3), rot=(-6, 0, 200)), **flap(46)},
                      25: {'hips': dict(loc=(0, 0, -.18), rot=(6, 0, 330)), **flap(-24)}, 34: {'hips': dict(loc=(0, 0, .04), rot=(-6, 0, 360)), 'head': (-12, 0, 0), 'tail': (10, 0, 0), **flap(34)}, 45: {'hips': dict(loc=(0, 0, .02), rot=(-4, 0, 360)), 'head': (-8, 0, -6), **flap(28)}, 60: {'hips': dict(rot=(0, 0, 360))}},
       ik={f'l{s}': {0: 0, 20: 0, 26: 1} for s in 'LR'})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=36, pitch=8, zoom=1.12))

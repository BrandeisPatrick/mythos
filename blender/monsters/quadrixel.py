"""Quadrixel, one of the big cubes the first boss is built of. It looks like one piece, and it is eight: it opens, snaps shut on him, and is a cube again."""
import os
import sys
V = int(os.environ.get("V", "2"))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from decks.pixel import *
from egypt import dense, merged

U = .10                                                                      # the cube of the whole deck
m = Fine('quadrixel', 'Quadrixel, the Piece That Fits', U, body='bone', attribute='WATER', type='Arcade Block', role='small', level=4, atk=1300, defense=1700, accent='#35d0f2', range='melee', reach=3.0,
         lore='It has fallen into every gap it was ever shown, and turned at the last moment each time. Eight of it are inside. They are very proud of the corners.')
m.letter('o', ['#8a2c06', '#c84a0c', '#f0701c', '#ff8a3a', '#ffc48a']); m.letter('n', ['#073c74', '#0b5296', '#0f66b0', '#1880cc', '#4aa8e4'])      # two colours: blue, and orange for the piece that goes in
N = 10; H = N // 2
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('box', (0, 0, .5), (0, 0, .8), 'root')
Q = [(i, j, k) for k in (0, 1) for j in (0, 1) for i in (0, 1)]              # i: its right, left | j: front, back | k: below, above
CEN = {q: A_((q[0] - .5) * .5, (q[1] - .5) * .5, .25 + .5 * q[2]) for q in Q}
name = lambda q: 'q%d%d%d' % q
for q in Q: m.bone(name(q), CEN[q], CEN[q] + (0, 0, .2), 'box')


def letter(x, y, z):                                                         # 0 .. 9 each way; y = 0 is its face
    a, b, c_ = (min(q, 9 - q) for q in (x, y, z))                             # how far from the nearest side
    u, v = (a, c_) if b == 0 else (b, c_) if a == 0 else (a, b)               # on every side the same drawing
    if min(a, b, c_) == 0:
        if V == 1 and u < 2 and v < 2: return 'o'                             # its corners are orange
        if V == 1 and 4 in (u, v): return 'n'                                 # a dark seam says that it is eight
        if V == 2 and (x > 4) == (z > 4) == (y < 5) == True and u < 4 and v < 4: return 'o'      # the one that is still to go in is orange
        if V == 2 and u == 4 or v == 4 and V == 2: return 'n'
    return 'c'


for q in Q:
    n0 = len(m.parts); c = {}
    for x in range(q[0] * H, q[0] * H + H):
        for y in range(q[1] * H, q[1] * H + H):
            for z in range(q[2] * H, q[2] * H + H):
                l = letter(x, y, z); inner = (x in (4, 5) or y in (4, 5) or z in (4, 5)) and l == 'c'
                c[x - H, y - H, z] = 'o' if inner and x not in (0, 9) and y not in (0, 9) and z not in (0, 9) else l      # open, it glows orange inside
    if False:                                                                 # two ears: the corners that would not go in
        for x in ((0, 1) if q[0] == 0 else (8, 9)):
            for y in ((3, 4) if q[1] == 0 else ()):
                c[x - H, y - H, N] = 'o'
                if x in (0, 9): c[x - H, y - H, N + 1] = 'o'
    m.skin(c, name(q))
    for g in m.parts[n0:]: g.v = g.v + A_(U / 2, U / 2, 0)                   # ten cells lie evenly round the middle

COL = ('#ffffff', '#9af1ff', '#35d0f2', '#ff8a3a')
HP = A_(0, -2.55, .75)
m.bone('fx_hit', tuple(HP), tuple(HP + A_(0, 0, .4)), 'root'); m.fx_crumbs('fx_hit', tuple(HP), 1.05, 30, (.06, .15), colours=COL)
m.bone('fx_land', (0, 0, .05), (0, 0, .45), 'root'); m.fx_ring('fx_land', (0, 0, .07), .95, 26, .11, colours=COL)

m.stance({})
B = lambda y=0, z=0, r=0, s=1., yaw=0: {'box': dict(loc=(0, y, z), rot=(r, 0, yaw), scale=s)}


def apart(d=0., flat=1., rot=0., front=0.):
    """The eight move out from the middle by d metres; rot: each turns a little; front: the four in front open like a mouth, up and down."""
    out = {}
    for q in Q:
        s = A_(q[0] - .5, q[1] - .5, q[2] - .5) * 2
        mv = A_(s[0] * d, s[1] * d * flat, s[2] * d)
        if front: mv = mv + (A_(0, 0, s[2] * front) if s[1] < 0 else A_(0, 0, s[2] * front * .35))
        out[name(q)] = dict(loc=tuple(mv), rot=(rot * s[2] * s[1], rot * s[0] * .6, 0))
    return out


ONE = 'q101'                                                                  # its upper front corner is loose
if V == 1: m.clip('idle', 96, dense({0: {**B(), **apart(.02)}, 20: {**B(0, .04, 0, yaw=3), **apart(.075)}, 30: {**B(0, .04), **apart(.075)}, 37: {**B(), **apart()}, 41: {**B(0, 0, 0, (1.03, 1.03, .95)), **apart()}, 48: {**B(), **apart()}, 72: {**B(0, .02, 0, yaw=-2), **apart(.03)}, 96: {**B(), **apart(.02)}}, 96), loop=True)      # it opens by a gap, one sees it glow, and it snaps shut
else: m.clip('idle', 96, dense({f: {**B(0, .02 * (f in (24, 72)), 0, yaw=2 * (f == 24) - 2 * (f == 72)), **apart(), ONE: dict(loc=(l, -l, l * 1.1), rot=(0, 0, r))} for f, l, r in ((0, .16, 0), (14, .20, 0), (26, .20, 90), (32, .02, 90), (36, 0, 90), (52, 0, 90), (62, .17, 90), (76, .20, 90), (88, .18, 0), (96, .16, 0))}, 96), loop=True)      # the last piece lifts, turns, tries, lifts again

ATT, HIT = 64, 27
# it squats, tips back, flies at him with its front wide open, and shuts on him like a box; then it bursts off and falls together again
K = {8: {**B(.12, -.05, 4, (1.08, 1.08, .86)), **apart()}, 13: {**B(.24, .10, -16), **apart(.03)}, 19: {**B(-.45, .62, -20), **apart(.10, .5, 8, .34)}, 23: {**B(-1.15, .60, -8), **apart(.13, .5, 14, .46)},
     HIT: {**B(-1.95, .22, 6, (1.03, 1.03, 1.0)), **apart(0)}, HIT + 3: {**B(-2.05, .18, 9, (1.05, 1.0, .95)), **apart(0)}, HIT + 7: {**B(-1.75, .30, -6), **apart(.17, 1, 24)}, HIT + 12: {**B(-1.20, .62, -14), **apart(.12, 1, 16)},
     HIT + 18: {**B(-.55, .30, -4), **apart(.02)}, HIT + 22: {**B(-.30, -.03, 0, (1.06, 1.06, .90)), **apart()}, HIT + 27: {**B(-.12, .05, -2), **apart()}, 61: {**B(-.01), **apart()}}
m.clip('attack', ATT, dense(K, ATT), fx=[dict(bone='fx_hit', start=HIT - 1, peak=HIT + 5, hold=HIT + 8, end=HIT + 17)], hit=HIT)

DEF, GA, GB = 62, 12, 46                                                     # the eight lay themselves into a wall, four wide and two high, the eyes in the middle
WALL = {}
for q in Q:
    x = (q[0] - .5) * .52 if q[1] == 0 else (q[0] - .5) * 1.56
    WALL[name(q)] = dict(loc=tuple(A_(x, -.62, .25 + .52 * q[2]) - CEN[q]))
WB = {k: dict(loc=tuple(A_(*v['loc']) + (0, .16, 0))) for k, v in WALL.items()}
m.clip('defend', DEF, dense({5: {**B(0, .04), **apart(.07)}, GA: {**B(), **WALL}, 26: {**B(), **WALL}, 29: {**B(), **WB}, 35: {**B(), **WALL}, GB: {**B(), **WALL}, GB + 7: {**B(0, .02), **apart(.06)}, GB + 12: {**B(0, 0, 0, (1.03, 1.03, .95)), **apart()}}, DEF), fx=[dict(bone='fx_land', start=GA - 2, peak=GA + 4, hold=GA + 6, end=GA + 14)], guard=(GA, GB))

SUM = 62                                                                     # they come down one after another and fill the gap, the last one with half a turn
K = {f: {} for f in range(SUM + 1)}
ORDER = [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0), (1, 1, 1), (0, 1, 1), (1, 0, 1), (0, 0, 1)]
for i, q in enumerate(ORDER):
    f1 = 9 + 3.4 * i; turns = 180 if i == 7 else 90 * (i % 2)
    for f in range(SUM + 1):
        k = min(max((f1 - f) / 9, 0), 1.6); squash = max(0, 1 - abs(f - f1 - 1.5) / 2.5) * .12 if f >= f1 else 0
        K[f][name(q)] = dict(loc=(0, 0, 3.2 * k ** 1.25 - squash * .2), rot=(0, 0, turns * min(k, 1)), scale=(1 + squash * .5, 1 + squash * .5, 1 - squash))
SQ = dense({35: B(0, 0, 0), 38: B(0, 0, 0, (1.10, 1.10, .80)), 43: B(0, .12, 0, (.96, .96, 1.07)), 48: B(0, 0, 0, (1.03, 1.03, .95)), 53: B()}, SUM)
m.clip('summon', SUM, merged(K, SQ), fx=[dict(bone='fx_land', start=35, peak=41, hold=44, end=54)])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=22, zoom=1.12))

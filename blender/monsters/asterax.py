"""Asterax, the Winding House itself: a square labyrinth of white marble walls, and out of its two sides rise the horns of the one who lived there. No beast, no face: a warm light wanders through the
passages. Its walls rise and close on the enemy, the horns do the rest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('asterax', 'Asterax, Keeper of the Winding House', role='medium', attribute='EARTH', type='Rock', level=6, atk=2500, defense=1900, accent='#ffb52e', range='melee', reach=4.0,
          lore='They built him a house with nine hundred corners so that he would never find the door. In the end the house learned the way better than he did. Now it goes out by itself, and whoever stands before it is already inside.')
RG = (1.34, .96, .58)                                                           # half the side of the three square walls, measured to their middle
WT, FL, WH = .080, .34, (.62, .80, .98)                                          # half a wall's thickness, height of the floor, heights of the walls: the house climbs towards its heart
b = m.bone
b('root', (0, 0, 0), (0, 0, .2)); b('base', (0, 0, 0), (0, 0, .3), 'root')
for i in range(3):
    b(f'ring{i}', (0, 0, FL), (0, 0, FL + .5), 'base')
b('heart', (0, 0, FL), (0, 0, FL + .4), 'base')


def box(L, lo_, hi_, cell=.17):
    """A block of marble in even squares (long thin faces tear when the card picture is smoothed), added to the list L."""
    lo_, hi_ = np.asarray(lo_, float), np.asarray(hi_, float)
    n = np.maximum(np.round((hi_ - lo_) / cell).astype(int), 1)
    at_, V, F = {}, [], []

    def p(i, j, k):
        if (i, j, k) not in at_:
            at_[i, j, k] = len(V); V.append(lo_ + (hi_ - lo_) * np.array([i, j, k]) / n)
        return at_[i, j, k]
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for end in (0, n[ax]):
            for i in range(n[u]):
                for j in range(n[v]):
                    q = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        c = [0, 0, 0]; c[ax], c[u], c[v] = int(end), i + di, j + dj; q.append(p(*c))
                    F.append(tuple(q if end else q[::-1]))
    L.append(Geo(np.array(V), F, mat='stone', sharp=40))


def whole(L):
    g = L[0]
    for k in L[1:]:
        g = g + k
    g.p0 = g.v.copy()
    return g.use('stone').paint(M2).surface('smooth')


# ---- the maze: walls as runs (ring, side, from, to). Gaps are the ways through; short cross walls make the blind ends
GAPS = {0: [('S', -.16, .16)], 1: [('E', -.62, -.36), ('W', .30, .58), ('N', -.13, .13)], 2: [('N', .16, .40), ('S', -.40, -.16)]}
CROSS = {0: [('S', .62), ('E', .20), ('N', -.55), ('W', -.25), ('N', .72)], 1: [('E', .22), ('S', -.02), ('W', -.12)]}        # from ring i inwards to ring i + 1


def at(side, u, r, z):
    return A(*{'S': (u, -r, z), 'N': (u, r, z), 'E': (r, u, z), 'W': (-r, u, z)}[side])


def span(L, side, u0, u1, r0, r1, z0, z1, **kw):
    p, q = at(side, u0, r0, z0), at(side, u1, r1, z1)
    box(L, np.minimum(p, q), np.maximum(p, q), **kw)


WL = []
for i, R_ in enumerate(RG):
    L = []; top = FL + WH[i]
    for side in 'SNEW':
        e = R_ + WT if side in 'SN' else R_ - WT                                 # two sides run through, two stand between them
        x = -e
        for a, c in [*sorted((a, c) for s_, a, c in GAPS[i] if s_ == side), (e, None)]:
            n = 2 if a - x > .75 else 1                                          # laid in lengths: time has let some of them sink, or taken a course away
            for j in range(n):
                u0, u1 = x + (a - x) * j / n, x + (a - x) * (j + 1) / n
                e_ = .006 * j
                span(L, side, u0 - (.03 if j else 0), u1, R_ - WT + e_, R_ + WT - e_, FL - .10, top - (0, .035, .075, .0, .05)[(j * 2 + i + 'SNEW'.index(side)) % 5])
            x = c
    for side, u in CROSS.get(i, []):
        span(L, side, u - WT * .85, u + WT * .85, RG[i + 1] + WT * .5, R_, FL - .10, top - .10)
    WL.append(L)
# gate posts in front: the way in
for q in (1, -1):
    box(WL[0], (q * .26 - .115, -RG[0] - .13, FL - .1), (q * .26 + .115, -RG[0] + .10, FL + WH[0] + .20))
box(WL[0], (-.44, -RG[0] - .15, FL + WH[0] + .18), (.44, -RG[0] + .12, FL + WH[0] + .33))


def side_uv(t):
    """Metres along a wall, whatever way it looks."""
    n = np.abs(t.n); return np.where(n[:, 1] > n[:, 0], t.wx, t.wy), n[:, 2] < .6


GLOW = [(0, '#fff0b0'), (.35, '#ffc24a'), (1, '#e8901c')]


def wall_paint(i):
    def fn(t):
        marble(t, FL - .5, FL + 1.3, 21 + i, .8, cut=.10)
        u, side = side_uv(t); z = t.wz - FL; top = WH[i]
        # courses of blocks
        h_ = .20; row_ = np.floor(z / h_)
        d = np.minimum(np.abs((z / h_ + .5) % 1 - .5) * h_, np.abs(((u / .44 + .5 * (row_ % 2) + .5) % 1) - .5) * .44)
        ln = t.soft(.0055 - d, .004) * side * (z < top - .05)
        t.shade(.70, ln, '#5d5478').raise_(-.008, ln)
        # the passages: warm at the foot, where the light goes by; the outer face stays cool
        r = np.maximum(np.abs(t.wx), np.abs(t.wy))
        out = (r > RG[0] + WT * .8) * 1.
        lo_ = np.clip(1 - z / (top * .85), 0, 1) ** 1.3 * (1 - out) * side
        t.shade(.45, (1 - out) * side * (1 - lo_), '#7a62a4')
        t.paint(t.ramp(1 - lo_, GLOW), lo_ * .92)
        cap = sst(t.n[:, 2], .55, .8) * (z > top * .6)
        t.light(.35, cap, '#ffffff')
        if i == 0:
            on = out * side
            frieze(t, u, z, top - .105, .105, 'key', None, on * (np.abs(t.wx) > .46) + on * (np.abs(t.wy) < RG[0]) > 0)
            gold(t, t.soft(.012 - np.abs(z - .035)) * on, .005)
            jm = joint(t, A(1.36, -.95, FL + .30), (.75, .55, .45), .62, .050, 3); joint(t, A(-.85, -1.36, FL + .3), (.8, .2, .5), .50, .045, 6); joint(t, A(-1.3, .9, FL + .3), (.4, .8, .5), .5, .045, 8)
            capital_on(t, t.wx, t.wz - (FL + WH[0] + .255), .070, (t.n[:, 1] < -.6) * (np.abs(t.wx) < .3) * 1.)
        else:
            gold(t, t.soft(.030 - np.abs(np.abs(r - RG[i]) - 0)) * cap * 1., .004)
            joint(t, A(.5 * (-1) ** i, -RG[i], FL + .5), (.8, .3, .5), .36, .040, 4 + i)
    return fn


for i, L in enumerate(WL):
    m.add(whole(L).brush(wall_paint(i)), f'ring{i}')

# ---- the ground it stands on: two square steps; the floor of the passages glows
B_ = []
box(B_, (-1.62, -1.62, .0), (1.62, 1.62, .17), .20); box(B_, (-1.50, -1.50, .10), (1.50, 1.50, FL), .20)
box(B_, (-.36, -1.88, .0), (.36, -1.5, .10), .20); box(B_, (-.36, -1.72, .0), (.36, -1.45, .24), .20)


def ground(t):
    marble(t, -.3, .6, 31, .9, cut=.10)
    u, side = side_uv(t); r = np.maximum(np.abs(t.wx), np.abs(t.wy)); up = 1 - side
    d = np.abs(((u / .54 + .25 * (t.wz > .17)) % 1) - .5) * .54
    ln = t.soft(.006 - np.abs(.27 - d), .004) * side
    t.shade(.7, ln, '#5d5478').raise_(-.008, ln)
    t.shade(.5, up * t.soft(.05 - np.abs(r - 1.51), .04) * (t.wz < .25), '#6f5f94')
    in_ = up * (t.wz > FL - .05) * (r < RG[0] - WT * .6)
    q = np.min([np.abs(r - (RG[0] + RG[1]) / 2), np.abs(r - (RG[1] + RG[2]) / 2), np.maximum(r - .30, 0)], 0) / .13
    t.paint(t.ramp(q, GLOW), in_)
    gt = up * (np.abs(t.wx) < .30) * (t.wy < -RG[0]) * np.clip(1 - (-t.wy - RG[0]) / .5, 0, 1)
    t.paint('#ffc860', gt * .85)
    joint(t, A(.9, -1.6, .1), (.8, .2, .3), .5, .045, 9, 1 - in_)


m.add(whole(B_).brush(ground), 'base')
# the heart: a shaft of light in the innermost room
pit = lathe([(0, .045), (.10, .045), (.20, .03), (.27, 0)], 28, 1, 180)
m.add(pit.move(0, 0, FL).use(EYE).paint('#ffe9a0').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy) / .27, [(0, '#fffbe0'), (.6, '#ffe08a'), (1, '#ffb83a')]))), 'heart')
from forge import _stitch as stitch
for r0, r1, h_, al in ((.12, .15, 1.45, 1.0), (.20, .27, 2.10, .80), (.27, .40, 2.60, .45)):          # a soft shaft without an edge: three veils of light, one in the other
    q = np.linspace(0, 1, 9); an = np.linspace(0, 2 * pi, 24, endpoint=False)
    g = stitch([np.stack([(r0 + (r1 - r0) * v) * cos(an), (r0 + (r1 - r0) * v) * sin(an), np.full(24, FL + .03 + h_ * v)], 1) for v in q], False, 180).use('fx')
    g.col[:, :3] = mix(rgb('#fff2c0'), rgb('#ffb648'), np.repeat(q, 24)); g.col[:, 3] = np.repeat(al * (1 - q) ** 1.15, 24)
    m.add(g, 'heart')
# the light that wanders
b('wisp', (0, 0, FL + .30), (0, 0, FL + .5), 'base')
m.add(ball((.085, .085, .115), 14, 10).move(0, 0, FL + .30).use(EYE).paint('#fff2b8'), 'wisp')

# ---------------------------------------------------------------- the horns
H_ = Stone()
HP_ = [A(1.12, .30, .60), A(1.52, .32, .74), A(2.04, .28, 1.20), A(2.24, .10, 1.95), A(2.00, -.20, 2.76), A(1.46, -.58, 3.36)]
H_.limb(HP_, [.25, .285, .260, .200, .122, .004], k=.02, res=8, mirror=True)
HS = spline(np.array(HP_), 8)


def horn(t):
    d, k = ways(t, [HS, HS * [-1, 1, 1]], .4)
    L = np.linalg.norm(np.diff(HS, axis=0), axis=1).sum()
    lit = t.n[:, 2] * .5 - t.n[:, 1] * .35
    t.paint(t.ramp(k + .10 * lit, [(0, '#15130f'), (.30, '#2b2618'), (.58, '#6b4f1c'), (.78, O2), (1.0, '#fff0b4')]))
    s_ = (k * L / .115) % 1; low = sst(.66 - k, 0, .20) * (k * L > .62)              # rings of growth, only at the foot
    gr = t.soft(.016 - np.abs(s_ - .5) * .115, .010) * low
    t.shade(.8, gr, '#050403').raise_(-.014, gr); t.light(.40, t.soft(.012 - np.abs(((s_ + .28) % 1) - .5) * .115, .010) * low, '#c9a24a')
    t.light(.35, sst(lit, .30, .62), '#ffe9b0')
    gold(t, np.maximum(t.soft(.020 - np.abs(k * L - .52)), t.soft(.012 - np.abs(k * L - .59))), .012)


for q, n in SIDES:
    b('hornA' + n, HP_[0] * [q, 1, 1], HP_[2] * [q, 1, 1], 'base'); b('hornB' + n, HP_[2] * [q, 1, 1], HP_[4] * [q, 1, 1], 'hornA' + n)
m.add(H_.mesh(.0170, 5600, horn, 'metal', B0), bones=['hornA.L', 'hornB.L', 'hornA.R', 'hornB.R'], power=6)
for q, n in SIDES:                                                               # where they break out of the wall the stone is cut away and set in gold
    m.add(torus(A(q * 1.45, .315, .705), A(q * 1., .02, .42), .285, .285, .13, .040).paint(O2).surface('smooth').brush(lambda t: gold(t, 1., 0)), 'hornA' + n)

# ---------------------------------------------------------------- how a house moves
m.soft = []
RP = (RG[1] + RG[2]) / 2
PATH = np.array([(RP, -RP), (RP, RP), (-RP, RP), (-RP, -RP)])


def wisp(u):
    u = (u % 1) * 4; i = int(u); p = PATH[i] + (PATH[(i + 1) % 4] - PATH[i]) * (u - i)
    return (p[0], p[1], .04 * sin(u * 5))


def ps(at=(0, 0, 0), tilt=(0, 0, 0), rings=(1, 1, 1), heart=1., w=0., gore=0., cross=0., lift=0., on=1.):
    """rings: how high each wall stands (1 = rest). gore: horns sweep down to the front, cross: they close before the house, in degrees; w: how far the light has wandered."""
    p = {'base': dict(rot=tilt, loc=at), 'heart': dict(scale=(min(heart, 1.05), heart, min(heart, 1.05))), 'wisp': dict(loc=wisp(w), scale=on)}
    for i in range(3):
        p[f'ring{i}'] = dict(scale=(1, rings[i], 1), loc=(0, 0, lift * i))
    p.update(both('hornA', gore, -cross * .55, -cross * .6)); p.update(both('hornB', gore * .35, -cross * .35, -cross * .5))
    return p


m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0, 'ring');                                    # plain rings: nothing square stands in a wreath
rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
for q, n in SIDES:                                                               # the two horns leave one arc each
    fxb(m, 'fx_arc' + n, (q * .5, -2.4, 1.3)); m.add(sweep_arc(1.35, 200, 330, .30, .9).rot(0, 90, 0).rot(0, 0, -q * 14).move(q * .62, -2.05, 1.55), 'fx_arc' + n)
dust = Dust(m, 'chip', 16, .085, 17)
IDL = {}
for f in range(0, 121, 6):
    c = 2 * pi * f / 120
    IDL[f] = ps(rings=(1, 1 + .10 * sin(c), 1 + .14 * sin(c + 2.1) - .14 * sin(2.1)), heart=1 + .10 * sin(2 * c), w=f / 120, gore=1.5 * sin(c), cross=1.2 * sin(c))
IDL[120] = ps(w=.99999)
m.move('idle', 120, IDL, loop=True, step=2)
AT = tuple(A(0, -3.3, 0))
K = {0: ST, 8: ps((0, .06, .02), (-3, 0, 0), (1.0, 1.15, 1.35), 1.3, .12), 18: ps((0, .22, .30), (-15, 0, 0), (1.05, 1.45, 1.85), 1.9, .30, -16, -8), 25: ps((0, -.95, .28), (16, 0, 0), (1.05, 1.35, 1.65), 2.0, .42, 42, 14), 28: ps((0, -1.10, .16), (13, 0, 0), (1.0, 1.25, 1.5), 1.8, .46, 46, 20),
     40: ps((0, -1.08, .12), (9, 0, 0), (1.0, 1.2, 1.35), 1.5, .62, 40, 16), 54: ps((0, -.45, .06), (-2, 0, 0), (1, 1.05, 1.1), 1.1, .82, 6, 2), 64: ps((0, -.05, 0), (0, 0, 0), (1, 1, 1), 1., .95), 74: ps(w=.99999)}
show(K, 'fx_arc.L', (21, .4), (26, 1), (32, 1.08), (38, .2)); show(K, 'fx_arc.R', (21, .4), (26, 1), (32, 1.08), (38, .2))
show(K, 'fx_w0', (26, .2, AT), (34, 1.4, AT), (46, 1.7, AT), (53, .05, AT)); show(K, 'fx_g0', (26, .2, AT), (36, 2.1, AT), (42, .05, AT))
dust.go(K, 26, AT, 20, 1.2, 1.3)
m.move('attack', 74, K, hit=27)
G = ps((0, 0, 0), (0, 0, 0), (2.15, 1.35, 1.1), .9, .25, 14, 30)
K = {0: ST, 6: ps((0, 0, -.02), (0, 0, 0), (.80, .85, .9), 1., .05), 14: G, 17: ps((0, 0, 0), (0, 0, 0), (2.05, 1.40, 1.15), .9, .30, 13, 29), 28: ps((0, 0, 0), (0, 0, 0), (2.08, 1.36, 1.12), .95, .48, 14, 30), 42: ps((0, 0, 0), (0, 0, 0), (2.05, 1.38, 1.12), .9, .70, 14, 30), 54: ps((0, 0, 0), (0, 0, 0), (.94, 1, 1), 1., .90), 64: ps(w=.99999)}
show(K, 'fx_w1', (10, .4), (17, 2.35), (41, 2.42), (48, .05))
m.move('defend', 64, K, guard=(14, 43))
# summon: a square of stone comes up, the light goes on, wall after wall grows round it, last of all the horns break out
def su(z, r, h, w, hs, on=1.):
    p = ps((0, 0, z), (0, 0, 0), r, h, w, on=on)
    for n in ('.L', '.R'):
        p['hornA' + n] = dict(rot=p['hornA' + n]['rot'], scale=hs)
    return p


o_ = .02
K = {0: su(-.40, (o_, o_, o_), o_, 0, o_, o_), 8: su(0, (o_, o_, o_), o_, .05, o_, o_), 14: su(0, (o_, o_, o_), 1.6, .10, o_, 1.4), 20: su(0, (o_, o_, 1.15), 1.3, .22, o_), 26: su(0, (o_, 1.15, 1.), 1.1, .34, o_), 32: su(0, (1.15, 1., 1.), 1., .46, .02), 36: su(-.02, (1., 1., 1.), 1., .54, .35),
     41: su(0, (1., 1.05, 1.1), 1.6, .62, 1.10), 50: su(0, (1., 1.05, 1.1), 1.5, .78, 1.), 66: su(0, (1, 1, 1), 1., .99999, 1.)}
show(K, 'fx_g1', (3, .5), (13, 2.2), (19, .05)); show(K, 'fx_w0', (33, .6), (42, 2.3), (52, 2.5), (58, .05))
dust.go(K, 33, (0, 0, .2), 20, 2.0, 1.4)
m.move('summon', 66, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=22, zoom=1.10, shift=(.0, .0)), ao_tint='#7a6a9a')

"""Skvaldur, Gossip of the World Tree: the red squirrel of the North in its winter coat, grey on the back, white below, rust on hands, feet, ears and tail. Tufted ears, great hind legs,
a tail larger than the rest of the animal. An iron torc with the sign; in the hands a frozen cone, which will not stay there.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('skvaldur', 'Skvaldur, Gossip of the World Tree', deck='Norse', attribute='EARTH', type='Beast', level=3, role='small', atk=1200, defense=1900, accent='#8fdcff', range='ranged',
          lore='It runs up the tree with an insult and down the tree with the answer. Both ends of the world would have made peace long ago, if they had ever met without it.')
m.aim = 27000
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
bb('root', (0, 0, 0), (0, 0, .3))
bb('body', (0, .14, .44), (0, .06, .70), 'root'); bb('chest', (0, .06, .70), (0, -.04, .98), 'body'); bb('neck', (0, -.04, .98), (0, -.09, 1.12), 'chest')
bb('head', (0, -.09, 1.12), (0, -.36, 1.14), 'neck'); bb('jaw', (0, -.18, 1.08), (0, -.36, 1.04), 'head')
LG = (A(.150, .16, .44), A(.255, -.12, .40), A(.215, .12, .13)); FT = A(.215, .06, 0)
AR = (A(.135, -.06, .90), A(.225, -.05, .70), A(.110, -.27, .74))
for q, n in SIDES:
    s = A(q, 1, 1)
    bb('la' + n, LG[0] * s, LG[1] * s, 'body'); bb('lb' + n, LG[1] * s, LG[2] * s, 'la' + n); bb('lc' + n, LG[2] * s, (FT + A(0, -.12, .04)) * s, 'lb' + n)
    m.leg('l' + n, ('la' + n, 'lb' + n, 'lc' + n), FT * s, LG[2] * s, (q * .35, -1, .3))
    bb('aa' + n, AR[0] * s, AR[1] * s, 'chest'); bb('ab' + n, AR[1] * s, AR[2] * s, 'aa' + n); bb('ac' + n, AR[2] * s, AR[2] * s + A(-q * .02, -.09, .01), 'ab' + n)
    bb('ear' + n, (q * .085, -.08, 1.24), (q * .13, -.04, 1.44), 'head')
TA = np.array([(0, .28, .38), (0, .56, .34), (0, .80, .60), (0, .84, 1.00), (0, .74, 1.38), (0, .80, 1.70), (0, 1.02, 1.80)])
TAIL = m.chain('tail', TA, 'body')
m.soft = [dict(bones=TAIL[1:], w=.40, gain=.8, amp=2.4, axis=(1, 0, 0), most=22)]
tr = lambda P, r, s=22: tube(P, r, s, 5, sharp=180)
# ================================================================ body
parts = [ball((.235, .25, .27), 24, 16).move(0, .12, .50), tr([(0, .10, .50), (0, .04, .74), (0, -.04, .94), (0, -.09, 1.10)], [(.215, .215), (.180, .175), (.150, .145), (.115, .115)])]
for q, _ in SIDES:
    s = A(q, 1, 1)
    parts += [ball((.110, .20, .19), 20, 14).move(q * .185, .05, .42), tr([AR[0] * s + A(0, 0, .03), AR[0] * s * .5 + AR[1] * s * .5], [.075, .062], 14)]
trunk = fuse(parts, .020, 6, 4200)


def fur_(t):
    x, y, z, up = t.wx, t.wy, t.wz, t.n[:, 2]
    t.paint(t.ramp(z + .10 * up, [(0, ICE1), (.35, ICE1), (.8, ICE2), (1.3, ICE3)]))
    bk = smoothstep(t.n[:, 1], .25, .8) * smoothstep(np.abs(x), .14, .04)
    t.paint(BR1, bk * .75)                                                # the rusty line down the back, which stays in winter
    rust = np.clip(smoothstep(z, .22, .10) + smoothstep(np.abs(np.abs(t.n[:, 0]) - .75), .35, .1) * smoothstep(np.abs(z - .44), .16, .04) * .5, 0, 1)
    t.paint(t.ramp(z, [(0, BR1), (.2, BR2), (.5, BR3)]), rust * .85)
    bl = smoothstep(-t.n[:, 1], .35, .70) * smoothstep(np.abs(x), .175, .12) * smoothstep(z, .26, .34)
    t.paint(ICE4, bl)
    coat(t, np.arctan2(x, -(y - .05)) * .19, z, .085, 2.4, np.clip(.35 + .5 * smoothstep(np.abs(z - .62), .1, .3), 0, 1) * (1 - bl * .5) * smoothstep(z, .10, .22))
    t.shade(.6, t.hollow, NIGHT)


BN = ['body', 'chest', 'neck']
m.add(trunk.paint('#ffffff').use('hair').tile('fur').brush(fur_), bones=BN, power=5)
S = Skin(trunk, far=.6)
pa = [tr([LG[0] + A(0, .02, .02), LG[0] * .5 + LG[1] * .5, LG[1], LG[1] * .5 + LG[2] * .5, LG[2], FT + A(0, .03, .06)], [(.13, .16), (.125, .155), (.090, .100), (.060, .068), (.048, .052), (.050, .052)], 20),
      tr([FT + A(0, .06, .055), FT + A(0, -.10, .050), FT + A(.004, -.24, .042)], [(.048, .044), (.060, .042), (.066, .036)], 18)]
for i in range(4):
    x = i - 1.5
    pa.append(tr([FT + A(x * .034, -.23, .040), FT + A(x * .046, -.31 + .012 * abs(x), .038), FT + A(x * .050, -.365 + .02 * abs(x), .010)], [.028, .023, .008], 10))
g = fuse(pa, .0125, 3, 1700); g.v[:, 2] = np.maximum(g.v[:, 2], .002)


def claws(t):
    fur_(t)
    k = smoothstep(FT[1] - .325 - t.wy, 0, .012)
    t.paint(IR1, k)


m.add(dens(g.paint('#ffffff').use('hair').tile('fur').brush(claws), .9), bones=['la.L', 'lb.L', 'lc.L'], power=7, mirror=True)
hv = unit(AR[2] - AR[1])
pa = [tr([AR[0] + A(0, 0, .02), AR[0] * .5 + AR[1] * .5, AR[1], AR[1] * .5 + AR[2] * .5, AR[2]], [.070, .064, .052, .044, .036], 16), ball((.045, .050, .034), 14, 10).move(*(AR[2] + A(-.012, -.030, .0)))]
for i in range(4):
    e = AR[2] + A(-.012, -.055, .028 - .020 * i)
    pa.append(tr([e, e + A(-.012, -.045, .004), e + A(-.050, -.062, .0)], [.019, .017, .008], 10))
g = fuse(pa, .0098, 2, 1300)


def arm_(t):
    d = np.linalg.norm(np.stack([np.abs(t.wx), t.wy, t.wz], 1) - AR[2], axis=1)
    fur_(t)
    t.paint(t.ramp(d, [(0, BR1), (.08, BR2), (.18, BR3)]), smoothstep(d, .20, .10))
    t.paint(IR1, smoothstep(np.abs(t.wx), .055, .048) * (t.wy < AR[2][1] - .06))


m.add(dens(g.paint('#ffffff').use('hair').tile('fur').brush(arm_), 1.), bones=['aa.L', 'ab.L', 'ac.L'], power=7, mirror=True)

# ================================================================ head
hp = [ball((.150, .175, .140), 24, 16).move(0, -.12, 1.150), tr([(0, -.18, 1.135), (0, -.29, 1.110), (0, -.365, 1.092)], [(.108, .100), (.074, .070), (.046, .044)], 20)]
for q, _ in SIDES:
    hp += [ball((.070, .085, .070), 16, 10).move(q * .078, -.20, 1.085), ball((.035, .070, .024), 12, 8).rot(0, 0, q * 18).move(q * .082, -.235, 1.205)]
skull = fuse(hp, .0105, 3, 3200)
HS = Skin(skull, far=.5)


def face(t):
    x, y, z, up = np.abs(t.wx), t.wy, t.wz, t.n[:, 2]
    t.paint(t.ramp(z + .06 * up, [(1.0, ICE4), (1.07, ICE4), (1.10, ICE3), (1.18, ICE2), (1.34, ICE1)]))
    t.paint(BR2, smoothstep(np.abs(z - 1.105 - .25 * (y + .36)), .022, .008) * smoothstep(x, .05, .09) * .65)      # a rusty line under the eye
    t.paint(BR1, smoothstep(x, .040, .016) * smoothstep(up, .3, .7) * .7)
    k = np.hypot((y + .215) / .062, (z - 1.165) / .040)
    t.paint(ICE4, smoothstep(k, 1.75, 1.35) * (x > .05)); t.paint(IR0, smoothstep(k, 1.05, .85) * (x > .05))
    t.paint(IR0, smoothstep(np.hypot(x / 1.1, z - 1.102) + (y + .392) * .5, .026, .018) * (y < -.35))
    ml = t.soft(.004 - np.abs(z - 1.068 - .30 * np.maximum(x - .02, 0))) * (y < -.24)
    t.shade(.85, ml, NIGHT).raise_(-.004, ml)
    coat(t, np.arctan2(t.wx, z - 1.10) * .12, -y, .050, 2.2, smoothstep(y, -.22, -.08) * .7, seed=3)
    t.shade(.6, t.hollow, NIGHT)


m.add(dens(skull.paint('#ffffff').use('hair').tile('fur').brush(face), 1.7), 'head')
m.add(dens(tr([(0, -.21, 1.048), (0, -.30, 1.044), (0, -.345, 1.052)], [(.055, .026), (.036, .020), (.018, .012)], 14).paint(ICE4).use('hair').tile('fur'), .6), 'jaw')
teeth = extrude([(-.021, 0), (.021, 0), (.018, -.050), (.002, -.047), (0, -.030), (-.002, -.047), (-.018, -.050)], .014, .004)      # two front teeth, one piece
m.add(teeth.move(0, -.352, 1.076).paint('#e9b66a').use('bone'), 'head')
for q, n in SIDES:
    p, nn = HS.ray((q * .04, -.225, 1.165), (q, -.42, .10))
    bb('eye' + n, p, p + nn * .05, 'head')
    m.add(eye_(p + nn * .003, nn, (q * .3, 1, .34), .046, .024), 'eye' + n)

    def ear_(t):
        k = np.clip(t.z / .22, 0, 1)
        t.paint(t.ramp(k, [(0, ICE1), (.5, BR2), (1, BR1)])).shade(.6, (t.y < .05) * smoothstep(np.abs(t.x), .045, .01) * (1 - k), NIGHT)
    g = petal((q * .085, -.075, 1.235), (q * .26, .10, 1), (q * .60, .8, 0), .22, .125, 4, bud(9, .7, .72, .35), .018, -.6, 14)
    g.p0[:, 1] = np.where(g.top, 0, .1)
    m.add(g.paint('#ffffff').use('hair').tile('fur').brush(ear_), 'ear' + n)
    o = A(q * .135, -.050, 1.40)
    m.add(locks([dict(p=o + A(q * .022 * k, .01 * k, 0), n=(q * .5, .8, 0), d=(q * (.30 + .30 * k), .22, 1), l=l, w=.060, lift=.06, curl=.06) for k, l in ((-1, .16), (0, .22), (1, .17))], melt=.4).brush(fur(BR1, BR2, BR3)), 'ear' + n)

# ================================================================ iron: a torc with the sign
a = np.linspace(0, 2 * pi, 18, endpoint=False)
ND = unit(A(0, -.30, 1)); e2 = unit(np.cross(A(1, 0, 0), ND))
col = strap(S, [A(0, -.062, 1.020)] * 18, [A(1, 0, 0) * sin(x) + e2 * cos(x) for x in a], .100, .026, .030, True, 3)


def collar(t):
    iron(t, np.full(len(t.p), .5)); belt(t, t.z, t.x, .050, 3, count=(4, col.long), line=.012, deep=.009)


m.add(dens(col.use('metal').brush(collar), 1.4), bones=['neck', 'chest'], power=3)
p, nn = S.ray((0, -.02, .90), (0, -1, .05))
m.add(dens(brooch(.092).brush(sign(.092)).aim(p + nn * .050, unit(nn + A(0, 0, .15)), UP), 1.7), 'chest')
rnd = np.random.default_rng(4)
L = [dict(p=(h := S.ray((0, .0, .95), (sin(b), -cos(b), .1)))[0], n=h[1], d=(sin(b) * .3, -cos(b) * .25, -1), l=.21 * rnd.uniform(.9, 1.1), w=.105, lift=.22, curl=.15) for b in np.linspace(.55, 2 * pi - .55, 12)]
m.add(dens(locks(L).brush(fur(ICE1, ICE3, ICE4)), .8), bones=['chest', 'neck'], power=5)

# ================================================================ the tail
C = spline(TA, 8)
m.add(tube(TA, [.075, .11, .15, .17, .16, .12, .03], 14, 5, sharp=180).paint(BR1).use('hair'), bones=TAIL, power=5)
R_ = lambda k: float(np.interp(k, [0, .2, .5, .8, 1], [.085, .135, .175, .150, .09]))
T0 = None
for i in range(10):
    k = i / 9.6
    j = int(k * (len(C) - 1) * .90)
    T = unit(C[min(j + 3, len(C) - 1)] - C[max(j - 3, 0)])
    s1 = A(1, 0, 0); s2 = np.cross(T, s1)
    row = []
    for b in np.linspace(0, 2 * pi, 6, endpoint=False) + .52 * (i % 2):
        d0 = s1 * sin(b) * 1.15 + s2 * cos(b)
        row.append(dict(p=C[j] + d0 * R_(k) * .85, n=unit(d0), d=unit(T + d0 * (.20 if i < 7 else -.10 * (i - 6))), l=(.46 + .16 * sin(pi * k)) * rnd.uniform(.88, 1.12), w=.20 + .08 * sin(pi * k), th=.05, lift=.14, curl=.22, side=.10 + rnd.uniform(-.06, .06)))
    g = locks(row, .55, 7, .62)
    T0 = g if T0 is None else T0 + g
    if i:
        n_ = len(g.v); T0.p0[-n_:, 1] += 4 * 10 * i                       # every row keeps its own numbers


def brush_(t):
    fur('#3a2013', BR1, BR3, strands=3, sheen=.5, vary=.2)(t)
    i, q, u = strandwise(t)
    t.paint(t.ramp(q, [(0, BR1), (.5, ICE2), (1, ICE4)]), smoothstep(q, .62, .95) * .75)      # frost on every tip
    t.paint(ICE3, smoothstep(t.wy, .72, .60) * smoothstep(t.wz, .7, .9) * .35)


m.add(dens(T0.tile('hair').brush(brush_), .8), bones=TAIL, power=5)


# ================================================================ the cone
def cone(r=.105, h=.30):
    return lathe([(0, 0), (r * .62, .02), (r, h * .30), (r * .86, h * .62), (r * .42, h * .90), (0, h)], 20, 4, 180)


def scales_(t):
    r, rim, k = t.scales(t.around(), -t.z, .062, 1.15)
    t.paint(t.ramp(t.z, [(0, BR0), (.12, BR1), (.30, BR2)])).shade(.75, rim, BR0).raise_(.010, r)
    e = smoothstep(rim, .05, .5) * (1 - smoothstep(rim, .6, .95))
    t.paint(ICE3, e * .8).paint(ICE4, smoothstep(t.n[:, 2] + t.noise(.12, 2), .3, .9) * .55)      # rime on the upper side


CP = A(0, AR[2][1] - .055, .72)
bb('cone', CP, CP + UP * .1, 'ac.R')
m.add(dens(cone().paint('#ffffff').use('bone').brush(scales_).rot(28, 0, 0).move(*(CP + A(0, .06, -.13))), 1.3), 'cone')
X = effects(m, hit=(0, -6.0, .9), ward=(0, -1.15, .95), R=.95, big=.85, ice=6, flakes=7)
fx_bone(m, 'fx_cone', CP)
m.add(dens(cone().paint('#ffffff').use('bone').brush(scales_).rot(90, 0, 0).move(*(CP + A(0, .15, 0))), .7), 'fx_cone')
fx_bone(m, 'fx_trail', CP, FRONT)
m.add(breath(1.1, .13, 3, 2).aim(CP + A(0, 1.15, 0), FRONT, UP), 'fx_trail')

# ================================================================ moves: the hands go to points that ride on the chest
HANDS = {}


def hands(tl, tr_):
    """Sets where the hands go: tracks of offsets from their place at rest, in metres."""
    HANDS['L'], HANDS['R'] = track(tl), track(tr_)


def grasp(a, f):
    for q, n in SIDES:
        o = HANDS[n[1]](f)
        h = a.at('chest', AR[2] * A(q, 1, 1) + o[:3])
        R = a.d('chest').to_quaternion() @ quat((o[3] if len(o) > 3 else 0, 0, 0))
        a.reach('aa' + n, 'ab' + n, 'ac' + n, h, a.d('chest').to_quaternion() @ Vector((q * .9, .35, -.7)), R)


m.also.append(grasp)
Z4 = (0, 0, 0, 0)


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0, ear=0, tail=(0, 0, 0), cone=1):
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'neck': neck, 'head': head, 'jaw': (jaw, 0, 0), 'cone': dict(scale=max(cone, .001))}
    for q, n in SIDES:
        k['ear' + n] = (-ear, 0, 0)
    for i, b in enumerate(TAIL):
        k[b] = tuple(x * (.4 + .15 * i) for x in tail)
    return k


lids = lambda *ks: {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in ks}
m.stance({})
m.base = {'l.L': A(.03, -.07, 0), 'l.R': A(-.03, .06, 0)}
STILL = ps(body=(4, 0, 0), chest=(4, 0, 0), neck=(-4, 0, 0))
hands({0: Z4, 100: Z4}, {0: Z4, 100: Z4})
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 90
    m.move('idle', IDLE, merge({0: STILL, 14: ps(body=(3, 0, 0), chest=(3, 0, 0), neck=(-6, 0, 16), head=(0, 6, 18), ear=-6, tail=(3, 0, 0)), 34: ps(body=(3, 0, 0), chest=(3, 0, 0), neck=(-6, 0, 16), head=(2, 6, 16), jaw=6, tail=(-3, 0, 5)),
                                46: ps(body=(5, 0, 0), chest=(5, 0, 0), neck=(-3, 0, -12), head=(-2, -6, -16), ear=8, tail=(-4, 0, 0)), 70: ps(body=(4, 0, 0), chest=(4, 0, 0), neck=(-5, 0, -10), head=(0, -5, -14), jaw=5, tail=(3, 0, -5)), IDLE: STILL},
                               lids((0, 1), (38, 1), (41, .08), (45, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT = 66, 34
    hands({0: Z4, 9: (.02, -.02, .04, 0), 17: (.16, -.16, .16, 0), 25: (.16, .14, -.06, 0), 40: (.14, .10, -.04, 0), 56: Z4, ATT: Z4},
          {0: Z4, 9: (-.02, .06, .04, 0), 17: (-.20, .34, .34, -40), 21: (-.18, .24, .42, -30), 24: (-.10, -.30, .24, 30), 28: (.02, -.26, -.06, 50), 42: (0, -.10, -.02, 10), 56: Z4, ATT: Z4})
    HOP = {0: Z4, 14: Z4, 16: (0, -.02, .10, 22), 19: (0, -.12, .46, 36), 21: (0, -.26, .46, 16), 24: (0, -.40, .02, -6), 26: (0, -.40, 0, 0), 48: (0, -.40, 0, 0)}
    STP = {l: track({**HOP, 53 + i: (0, -.20, .12, 16), 58 + i: Z4, ATT: Z4}) for l, i in (('l.L', 1), ('l.R', 0))}                     # it throws with a hop, both feet off the ground, and comes down with the throw
    K = merge({0: STILL, 8: ps(body=(16, 0, -10), at=(0, .06, -.17), chest=(10, 0, -12), neck=(-6, 0, 10), head=(-10, 0, 10), ear=12, tail=(16, 0, 0)), 13: ps(body=(-2, 0, -22), at=(0, .06, -.08), chest=(-12, 0, -24), neck=(4, 0, 20), head=(4, 0, 22), ear=16, tail=(-6, 0, 0)),
               18: ps(body=(-16, 0, -26), at=(0, -.06, .40), chest=(-18, 0, -30), neck=(8, 0, 24), head=(8, 0, 26), ear=16, tail=(-22, 0, 0)), 21: ps(body=(2, 0, -8), at=(0, -.18, .46), chest=(0, 0, -6), neck=(0, 0, 6), head=(-2, 0, 6), jaw=8, ear=20, tail=(-16, 0, 4)),
               24: ps(body=(24, 0, 14), at=(0, -.32, -.02), chest=(22, 0, 20), neck=(-10, 0, -12), head=(-14, 0, -16), jaw=14, ear=26, tail=(26, 0, 0), cone=0), 27: ps(body=(30, 0, 18), at=(0, -.36, -.16), chest=(24, 0, 22), neck=(-14, 0, -16), head=(-20, 0, -18), jaw=14, ear=22, tail=(40, 0, -8), cone=0),
               32: ps(body=(22, 0, 12), at=(0, -.34, -.10), chest=(18, 0, 14), neck=(-12, 0, -10), head=(-16, 0, -12), jaw=12, ear=14, tail=(14, 0, 10), cone=0), 37: ps(body=(10, 0, 4), at=(0, -.30, .02), chest=(8, 0, 2), neck=(-8, 0, 0), head=(-8, 0, 0), jaw=16, ear=-6, tail=(-14, 0, 6), cone=0),
               43: ps(body=(14, 0, 4), at=(0, -.28, -.04), chest=(10, 0, 2), neck=(-8, 0, 4), head=(-10, 0, 6), jaw=6, ear=4, tail=(4, 0, -8), cone=0), 50: ps(body=(6, 0, 0), at=(0, -.18, 0), chest=(5, 0, 0), neck=(-4, 0, 0), cone=0), 58: ps(body=(4, 0, 0), chest=(4, 0, 0), neck=(-4, 0, 0), cone=1.12), ATT: STILL}, lids((0, 1), (17, .6), (24, 1.2), (44, 1), (ATT, 1)))
    K[23] = {'cone': dict(scale=1.)}
    p0, p1 = A(-.05, -.75, 1.05) - CP, A(0, -5.85, .95) - CP
    way = lambda k: tuple(p0 + (p1 - p0) * k + A(0, 0, .50 * sin(pi * k)))
    KS = np.linspace(0, 1, HIT - 22)
    show(m, K, 'fx_cone', *[(f, float(np.interp(k, [0, .25, 1], [1.0, 2.3, 2.6])), way(k), (0, 620 * k, 0)) for f, k in zip(range(23, HIT + 1), KS)])
    show(m, K, 'fx_trail', *[(f, (2.0 * min(1, .3 + 2.2 * k), 1.35 * min(1, .1 + 2 * k), 2.0 * min(1, .3 + 2.2 * k)), way(k), (-14 * cos(pi * k), 0, 0)) for f, k in zip(range(23, HIT + 1), KS)], (HIT + 4, (.6, .25, .6), tuple(p1)))
    splinters(m, K, HIT, tuple(p1 + CP), (0, -.5, .8), 1.7, .62)
    m.move('attack', ATT, K, STP, hit=HIT, step=1)

    DEF, GA, GB = 62, 13, 44                                             # it turns its back and hides behind the tail
    hands({0: Z4, DEF: Z4}, {0: Z4, DEF: Z4})
    HIDE = lambda k=0: ps(body=(20, 0, 0), at=(0, .08 + .05 * k, -.13 - .02 * k), chest=(18, 0, 0), neck=(6, 0, 0), head=(-20, 0, 0), ear=30, tail=(-30 - 5 * k, 0, 0))
    K = merge({0: STILL, 6: ps(body=(-3, 0, 0), at=(0, 0, .05), neck=(-4, 0, 0), ear=-8, tail=(12, 0, 0)), 12: HIDE(), 24: HIDE(), 28: HIDE(1), 35: HIDE(), GB: HIDE(), 54: ps(body=(6, 0, 0), at=(0, 0, .02), chest=(4, 0, 0), ear=-6, tail=(6, 0, 0)), DEF: STILL}, lids((0, 1), (12, .7), (28, .15), (38, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 25)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 64                                                             # it comes down the trunk of the tree, that is: head first out of the air, lands, shakes the snow off the tail, chatters
    UPS = {l: track({0: (0, .3, 2.1, 100), 8: (0, .12, 1.0, 60), 14: Z4, SUM: Z4}) for l in m.legs}
    K = merge({0: ps(body=(60, 0, 0), at=(0, .3, 2.0), neck=(-20, 0, 0), head=(-20, 0, 0), ear=20, tail=(30, 0, 0)), 8: ps(body=(30, 0, 0), at=(0, .1, .95), neck=(-10, 0, 0), head=(-10, 0, 0), ear=20, tail=(30, 0, 0)), 14: ps(body=(22, 0, 0), at=(0, 0, -.13), chest=(16, 0, 0), neck=(-6, 0, 0), head=(-16, 0, 0), ear=10, tail=(24, 0, 0)),
               24: ps(body=(0, 0, 0), at=(0, 0, .04), chest=(-4, 0, 0), neck=(-6, 0, 0), ear=-8, tail=(-10, 0, 0)), 29: ps(body=(3, 0, 0), chest=(3, 0, 0), tail=(0, 0, 22)), 33: ps(body=(3, 0, 0), chest=(3, 0, 0), tail=(0, 0, -22)), 37: ps(body=(3, 0, 0), chest=(3, 0, 0), tail=(0, 0, 14)),
               43: ps(body=(8, 0, 0), chest=(8, 0, 0), neck=(-6, 0, 6), head=(-8, 0, 6), jaw=16, ear=10), 47: ps(body=(6, 0, 0), chest=(6, 0, 0), neck=(-6, 0, 6), head=(-4, 0, 6), jaw=2), 51: ps(body=(8, 0, 0), chest=(8, 0, 0), neck=(-6, 0, -6), head=(-8, 0, -6), jaw=16, ear=10), 55: ps(body=(6, 0, 0), chest=(6, 0, 0), head=(-4, 0, -4), jaw=2), SUM: STILL},
              lids((0, 1), (14, .6), (24, 1.1), (SUM, 1)))
    whirl(m, K, 4, 34, 1.0)
    show(m, K, 'fx_ring', (13, .2), (20, 1.1), (26, 1.4), (29, .02))
    m.move('summon', SUM, K, UPS)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=50, pitch=5, zoom=.96), ao_tint=NIGHT)

"""Stylodrax, the Temple That Rose: a dragon built like a temple. Its neck and tail are fluted columns, a capital carries the head, its wings are two gables with cornice and acroteria,
its crown is laurel of gold. White marble, broken long ago and joined with gold."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('stylodrax', 'Stylodrax, the Temple That Rose', role='ace', attribute='LIGHT', type='Dragon', level=8, atk=3000, defense=2600, accent='#ffd76a', range='ranged',
          lore='The earthquake took the temple on the hill in a single night, every column of it. In the morning the shepherds found the hill bare and a trail of white dust that led, in long and even steps, towards the sea.')
S = Stone()
# ---- body: a deep keeled chest, a narrow waist, strong haunches
S.egg((0, -.50, 1.42), (.46, .60, .58), (-14, 0, 0), k=.10)
S.limb([(0, -1.05, 1.36), (0, -.78, .98), (0, -.30, .90)], [.13, .15, .10], k=.12)
S.limb([(0, -.45, 1.56), (0, .0, 1.46), (0, .50, 1.36), (0, .98, 1.26)], [.40, .32, .27, .26], k=.12)
S.egg((.15, .86, 1.24), (.23, .36, .34), k=.09, mirror=True)
S.limb([(.22, -.36, 1.88), (.40, -.52, 1.60), (.44, -.50, 1.20)], [.15, .24, .19], k=.10, mirror=True)
SH, EL, WR, PF = A(.40, -.55, 1.55), A(.49, -.34, 1.02), A(.46, -.56, .42), A(.47, -.66, 0)
S.limb([SH, EL, EL * .5 + WR * .5 + A(0, -.03, 0), WR], [.19, .17, .150, .115], k=.09, mirror=True)
S.limb([WR + A(0, 0, .03), WR * .5 + PF * .5 + A(0, .03, .03), PF + A(0, .03, .12)], [.115, .115, .125], k=.06, mirror=True)
paw(S, PF, .195)
HI, KN, HO, PH = A(.27, .84, 1.22), A(.40, .56, .84), A(.37, 1.12, .52), A(.38, .94, 0)
S.limb([HI, (HI + KN) / 2 + A(.04, .02, 0), KN], [.29, .265, .18], k=.10, mirror=True)
S.limb([KN, KN * .55 + HO * .45 + A(0, .03, 0), HO], [.17, .125, .085], k=.06, mirror=True)
S.limb([HO + A(0, .05, .03), HO, HO * .5 + PH * .5 + A(0, .03, 0), PH + A(0, .03, .10)], [.05, .095, .088, .11], k=.05, mirror=True)
paw(S, PH, .175)
NK = [A(0, -.55, 1.66), A(0, -.95, 1.92), A(0, -1.16, 2.30), A(0, -1.10, 2.72), A(0, -1.12, 3.02)]
TA = [A(0, .98, 1.30), A(0, 1.42, 1.16), A(0, 1.86, .80), A(.10, 2.30, .46), A(.34, 2.72, .40), A(.62, 3.02, .62), A(.70, 3.02, .96)]
S.limb([A(0, -.40, 1.55), NK[0], NK[1] * .9 + NK[0] * .1], [.36, .34, .26], k=.12)
S.limb([A(0, .75, 1.32), TA[0], TA[1]], [.25, .225, .19], k=.10)

# ---- the head: a long wedge, heavy brows, open jaws
k = .80
h, f, u, s = looker((0, -1.30, 3.22), 0, -14, k)
r = lambda *v: [x * k for x in v]
H = Stone()
H.limb([h(-.22, -.16), h(-.05, -.04)], r(.25, .25), k=.06)
H.egg(h(0, 0), r(.27, .34, .25), (14, 0, 0), k=.05)
H.limb([h(.12, .02), h(.45, -.02), h(.86, -.055)], r(.21, .150, .105), k=.06 * k, squash=(u, .85))
H.egg(h(.90, -.02), r(.115, .11, .080), k=.04 * k)
H.limb([h(-.18, .10, .13), h(.10, .19, .17), h(.32, .125, .155), h(.44, .04, .12)], r(.07, .085, .060, .02), k=.035 * k, mirror=True)      # brow
H.limb([h(.36, .09), h(.60, .055), h(.84, .045)], r(.045, .04, .03), k=.04 * k)
H.egg(h(.235, .055, .185), r(.05, .072, .046), k=.025 * k, cut=True, mirror=True)
H.egg(h(.965, .020, .055), r(.026, .034, .020), k=.014, cut=True, mirror=True)
H.egg(h(.04, -.13, .19), r(.12, .19, .15), k=.05 * k, mirror=True)                                                                         # cheek
H.limb([h(-.05, -.20, .06), h(.34, -.34, .035), h(.78, -.455, 0)], r(.13, .085, .070), k=.05 * k, mirror=True, tag='jaw')
H.limb([h(1.02, -.31), h(.62, -.235), h(.16, -.15)], r(.075, .07, .02), k=.025 * k, cut=True)
H.limb([h(.74, -.50), h(.70, -.64), h(.60, -.76)], r(.055, .05, .005), k=.03 * k)                                                       # the beard of the jaw
H.limb([h(-.02, -.02, .22), h(-.16, .04, .40), h(-.36, .10, .52)], r(.10, .11, .01), k=.04 * k, mirror=True, squash=(unit(f * .5 + UP), .45))    # fins of the cheek
SG = [S.snap(A(q * .7, -.50, 1.62))[0] for q in (1, -1)]
MUS = [S.snap(spline(np.array([(x * q, y, z) for x, y, z in L]), 5)) for q in (1, -1) for L in (
    [(.44, -.16, 1.80), (.52, -.20, 1.48), (.46, -.22, 1.10)], [(.34, -.92, 1.62), (.48, -.84, 1.36), (.50, -.66, 1.10)], [(.28, .54, 1.60), (.40, .50, 1.32), (.42, .46, 1.02)], [(.34, .0, 1.20), (.34, .10, 1.36), (.28, .20, 1.50)])]


def body(t):
    marble(t, -.05, 2.1, 5, cut=.19)
    S.relief(t)
    muscle(t, MUS, .050, .40, .014)
    joint(t, (0, -.30, 1.45), (.35, 1, .42), 1.0, .085, 1); joint(t, (.35, .75, 1.1), (.9, -.5, .75), .66, .070, 2); joint(t, (-.45, -.45, 1.1), (.3, .5, 1), .45, .060, 3); joint(t, (-.38, .60, .85), (-.1, .8, 1), .42, .060, 4)
    for c, q in zip(SG, (1, -1)):
        sign(t, c, S.normal(c)[0], .175)
    # plates of the belly and breast: triglyphs, three bars and a gap, as on the frieze of a temple
    fr = sst(-t.n[:, 1] * .8 - t.n[:, 2] * .5, .10, .25) * sst(.19 - np.abs(t.wx), 0, .012) * (t.wy < .1) * (t.wz > .72) * (t.wz < 1.75)
    a = np.where(t.wy < -.85, t.wz, .98 + (t.wy + .85) * -1)
    v = (a / .15) % 1
    t.paint(t.ramp(v, [(0, B0), (.2, B1), (1, B2)]), fr)
    gold(t, t.soft(.010 - np.minimum(v, 1 - v) * .15) * fr, .010)
    gold(t, t.soft(.010 - np.abs(np.abs(t.wx) - .180)) * sst(-t.n[:, 1] * .8 - t.n[:, 2] * .5, .10, .25) * (t.wz > .74) * (t.wz < 1.75) * (t.wy < .1), .010)
    for p, q_, g_ in ((WR, PF + A(0, 0, .1), .74), (HO, PH + A(0, .03, .1), .58)):
        for q in (1, -1):
            turn, vv, rr = about(t, p * [q, 1, 1], q_ * [q, 1, 1], (0, -1, 0))
            frieze(t, 0, vv, .03, .125, 'key', (turn, g_), (rr < .18) * 1.)
    c_ = t.col.copy(); claws(t, PF, .195); claws(t, PH, .175)
    ch = np.abs(t.col - c_).sum(1) > .02
    gold(t, ch * 1., .006)


def head(t):
    marble(t, 2.6, 3.6, 8, cut=.10)
    H.relief(t)
    q0 = (t.w - h(0, 0)) / k; a, b, x = q0 @ f, q0 @ u, q0 @ s
    joint(t, h(.42, .0, .1), f + u * .5 + s * .3, .34, .036, 6)
    chip(t, h(-.34, .12, -.50), .12, 3)
    gap = np.interp(a, [.10, .20, .62, 1.02], [-.14, -.155, -.235, -.31]); wide = np.interp(a, [.12, .22, .62, 1.0], [.0, .038, .085, .095])
    near = (np.abs(x) < .34) * (a > .10) * (a < 1.0)
    mo = t.soft((wide - np.abs(b - gap)) * k, .006) * near
    lip = t.soft((wide + .028 - np.abs(b - gap)) * k, .006) * near * (1 - mo)
    t.paint('#8a4a5c', mo).shade(.6, mo * sst(t.n @ -f, -.4, .6), '#3a1a30'); gold(t, lip, .006)
    for q in (1, -1):
        t.shade(.75, t.soft(.10 * k - np.linalg.norm(t.w - h(.235, .05, q * .20), axis=1), .035), '#6f5f94')
        t.shade(.9, t.soft(.036 * k - np.linalg.norm(t.w - h(.968, .020, q * .062), axis=1), .008), '#3a2a50')
        w = draw3(t, [[h(.80 - .11 * i, .07 + .012 * i, q * .03), h(.74 - .11 * i, .03 + .015 * i, q * .10), h(.68 - .11 * i, -.05 + .01 * i, q * .135)] for i in range(4)], .016, on=H)
        t.shade(.5, w, '#7f6fa4').raise_(-.008, w)


b = m.bone
b('root', (0, 0, 0), (0, 0, .4)); b('hips', (0, .92, 1.30), (0, .34, 1.40), 'root'); b('chest', (0, .34, 1.40), (0, -.60, 1.60), 'hips')
NB = m.chain('neck', NK, 'chest'); b('head', h(-.16, -.05), h(.9, -.05), NB[-1]); b('jaw', h(-.02, -.18), h(.8, -.46), 'head')
TL = m.chain('tail', TA, 'hips')
b('up.L', SH, EL, 'chest'); b('low.L', EL, WR, 'up.L'); b('fpaw.L', WR, PF + A(0, -.12, .08), 'low.L')
b('th.L', HI, KN, 'hips'); b('sn.L', KN, HO, 'th.L'); b('hpaw.L', HO, PH + A(0, -.10, .08), 'sn.L')
W0, W1, W2 = A(.24, -.34, 1.90), A(1.22, -.02, 3.42), A(2.30, .30, 2.46)
b('wing1.L', W0, W1, 'chest'); b('wing2.L', W1, W2, 'wing1.L')
m.mirror_bones()
for q in '.L', '.R':
    m.leg('f' + q, 'up' + q, 'low' + q, 'fpaw' + q, (0, 1, .1)); m.leg('h' + q, 'th' + q, 'sn' + q, 'hpaw' + q, (0, -1, .1))
m.add(S.mesh(.0190, 13000, body), bones=['hips', 'chest', NB[0], TL[0]] + [x + q for x in ('up', 'low', 'fpaw', 'th', 'sn', 'hpaw') for q in ('.L', '.R')], power=5)
m.add(H.mesh(.0135, 7500, head), bones=['head', 'jaw'], power=5)
NF = 12
m.add(tube(NK, [.330, .275, .232, .205, .200], section=flutes(NF), res=6, cap='flat', sharp=180).use('stone').paint(M2).surface('smooth').brush(lambda t: column(t, NF, .30, .24, .056, 1)), bones=['chest', *NB], power=5)
m.add(tube(TA, [.215, .185, .150, .118, .090, .066, .046], section=flutes(NF), res=5, cap='flat', sharp=180).use('stone').paint(M2).surface('smooth').brush(lambda t: column(t, NF, .30, .15, .046, 2)), bones=['hips', *TL], power=5)
# the capital between neck and head
cd = unit(NK[-1] - NK[-2] + A(0, -.10, 0)); cp = NK[-1] - cd * .10
ec = lathe([(0, 0), (.200, 0), (.215, .02), (.30, .09), (.335, .135), (.32, .155), (0, .155)], 32, 2, 180) + block((.74, .74, .10), 1.0, .018, 3).move(0, 0, .20)
ec.p0 = ec.v.copy()


def capital(t):
    marble(t, 2.9, 3.4, 37, .5, cut=0)
    a = (np.arctan2(t.y, t.x) / (2 * pi)) % 1
    frieze(t, 0, np.hypot(t.x, t.y), .275, .105, 'tongue', (a, 2 * pi * .27), (t.z < .15) * 1.)
    e = np.maximum(np.abs(t.x), np.abs(t.y))
    frieze(t, np.where(np.abs(t.x) > np.abs(t.y), t.y, t.x), t.z, .20, .088, 'key', None, sst(e, .335, .35) * (t.z > .14))


m.add(ec.aim(cp, cd, FRONT).use('stone').paint(M2).surface('smooth').brush(capital), NB[-1])
tooth = lambda p, d, L, r_: tube([p, np.asarray(p) + unit(d) * L * .55, np.asarray(p) + unit(d) * L], [r_, r_ * .8, .002], 8, 3, sharp=180)
up_ = lo_t = None
for q in (1, -1):
    eye(m, h(.245, .062, q * .185), unit(f * .75 + s * q * .66), .062 * k, 'head', up=unit(u - s * q * .75), tall=.46)
    for a_, L in ((.88, .15), (.62, .10), (.42, .08)):
        g = tooth(h(a_, -.155 + .06 * (1 - a_), q * (.075 + .05 * (1 - a_))), -u + f * .05, L * k, .030 * k); up_ = g if up_ is None else up_ + g
    for a_, L in ((.76, .13), (.52, .08)):
        g = tooth(h(a_, -.385 + .35 * (.76 - a_), q * .055), u + f * .1, L * k, .028 * k); lo_t = g if lo_t is None else lo_t + g
m.add(up_.paint(M3).use('bone'), 'head'); m.add(lo_t.paint(M3).use('bone'), 'jaw')


def horn(t):
    z = t.z / t.z.max(); a = np.arctan2(t.y, t.x)
    t.paint(t.ramp(z, [(0, M1), (.5, M3)]))
    st = sst(np.cos(a * 6 + z * 14), .3, .9)                                    # twisted like the columns of an altar
    t.shade(.5, st, '#7f6fa4').raise_(-.010, st)
    gold(t, np.maximum(t.soft(z - .80, .004), np.maximum(t.soft(.022 - np.abs(t.z - .05)), t.soft(.014 - np.abs(z - .42) * t.z.max()))), .008)


m.add(tube([h(-.10, .16, .12), h(-.34, .32, .19), h(-.66, .42, .27), h(-.98, .60, .33), h(-1.10, .86, .34)], r(.095, .088, .068, .044, .003), 16, 7, sharp=180).use('stone').paint(M2).surface('smooth').brush(horn), 'head', mirror=True)
# laurel of gold: one wreath in one part
wr = None
for i in range(9):
    for q in (1, -1):
        a = .16 + i * .155
        p = h(.20 - .34 * a, .245, 0) + s * q * (.035 + .20 * sin(min(a, 1.57))) * k + u * (-.02 - .16 * (1 - cos(min(a, 1.57)))) * k
        d = unit(-f * .75 + s * q * (.55 - .3 * a) + u * (.62 if i % 2 else .20))
        g = petal(p, d, unit(u + s * q * .7), .26 * k, .095 * k, 10, bud(7, .8, .4, .45), .016, .15, 8, 0, .010)
        g.col[:, :3] = ramp([(0, O1), (1, O3)], g.t)
        g = Geo(g.v, g.f, g.col, 'metal', 180); wr = g if wr is None else wr + g
m.add(wr.use('metal'), 'head')

# ---------------------------------------------------------------- the gables
LEAD = np.vstack([np.linspace(W0, W1, 14), np.linspace(W1, W2, 13)[1:]])
TIP = spline([A(.26, .98, 1.72), A(.72, 1.08, 1.62), A(1.28, 1.06, 1.74), A(1.84, .92, 1.86), A(2.34, .52, 2.12)], 8)


def gable(t):
    quills(t, .33, 1.35, .905, 4, .56)
    f_, y = t.x, t.z
    bk = (t.y > .5) * 1.                                                           # the back is olive, as its own player and the rival see it from above
    t.paint(t.ramp(y, [(0, B0), (.5, B1), (.9, B1)]), .93 * bk * sst(y, .915, .895))
    t.light(.30, sst(np.abs(f_ % 1 - .5), .30, .0) * bk * sst(y, .54, .60) * sst(y, .915, .895), B3)
    free = sst(np.hypot(np.abs(t.wx) - 1.16, t.wz - 2.62), .30, .36)
    joint(t, A(1.35, .4, 2.5), (1, .2, .55), .80, .070, 7, free); joint(t, A(-1.0, .3, 2.6), (1, -.2, -.5), .70, .065, 8, free)
    # the head of a column stands in the middle of the gable, drawn on both sides
    capital_on(t, np.abs(t.wx) - 1.16, t.wz - 2.62, .27, bk, ground=True); capital_on(t, np.abs(t.wx) - 1.16, t.wz - 2.62, .27, 1 - bk)


m.add(wing_sheet(LEAD, TIP, 7, .10, (0, -1, 0), .05, .11, 71, 10, gable), bones=['wing1.L', 'wing2.L'], power=5, mirror=True)


def cornice(t):
    """The raking cornice: a key pattern on its face, blocks of olive under it."""
    marble(t, 1.8, 3.5, 41, .4, cut=0)
    e = np.maximum(np.abs(t.x), np.abs(t.y) * 1.0)
    on = sst(np.abs(t.y), .068, .076)
    frieze(t, t.z, t.x, 0., .150, 'key', None, on)
    d = np.abs(((t.z / .17 + .5) % 1) - .5) * .17
    t.paint(t.ramp(d, [(0, B1), (.05, B0)]), t.soft(.048 - d) * (1 - on) * .9)


SEC = [(-1, -.78), (1, -.78), (1, .78), (-1, .78)]
SEC = np.concatenate([np.linspace(SEC[i], SEC[(i + 1) % 4], 4)[:-1] for i in range(4)])
for a_, b_, bn in ((W0 - (W1 - W0) * .02, W1 + unit(W1 - W0) * .07, 'wing1.L'), (W1 + unit(W1 - W2) * .06, W2 + unit(W2 - W1) * .06, 'wing2.L')):
    nn = unit(np.cross(b_ - a_, A(0, 1, 0)))
    g = tube([a_, (a_ + b_) / 2, b_], [.105, .105, .105], section=SEC, res=8, cap='flat', up=nn, sharp=60)
    m.add(g.use('stone').paint(M2).surface('smooth').brush(cornice), bn, mirror=True)


def acro(p, d, r_, bn, mir=True):
    o_ = [(0, -.5), (.34, -.42), (.30, -.10), (.62, .05), (.58, .42), (.34, .62), (.20, .92), (0, 1.12)]
    o_ = [(x * r_, z * r_) for x, z in o_] + [(-x * r_, z * r_) for x, z in o_[::-1][1:-1]]
    m.add(plate(o_, .05, .03, 4, 2, 180).aim(p, d, FRONT).use('metal').paint(O2).surface('smooth').brush(lambda t: palmette(t, r_)), bn, mirror=mir)


acro(W1 + A(0, 0, .22), UP + A(.12, 0, 0), .24, 'wing1.L'); acro(W2 + A(.20, .05, .0), A(.8, .1, .45), .20, 'wing2.L')
acro(TA[-1] + A(.02, 0, .12), A(.1, 0, 1), .19, TL[-1], False)

m.soft = [dict(bones=TL[1:], w=.40, gain=.7, amp=4, axis=(0, 0, 1), most=22)]


def ps(at=(0, 0, 0), hips=0, turn=0, chest=0, neck=(0, 0, 0, 0), yaw=0, head=0, jaw=0, wing=0, fold=0, sweep=0, tail=0, open_=1):
    """neck: degrees for its four bones, + = down; wing + = raised, fold + = the outer half closes, sweep + = to the front; open_: 1 = the gables lean back in a V, seen whole from above, 0 = they stand upright."""
    p = {'hips': dict(rot=(hips, 0, turn), loc=at), 'chest': (chest, 0, 0), 'head': (head, 0, yaw * .4), 'jaw': (jaw, 0, 0), TL[0]: (tail, 0, 0)}
    for n_, v in zip(NB, neck):
        p[n_] = (v, 0, yaw * .2)
    p.update(both('wing1', 33 * open_, -wing - 2 * open_, -sweep)); p.update(both('wing2', 0, fold, -sweep * .3))
    return p


m.stance({})
ST = ps()
MO = h(1.0, -.24)
FIRE = []
for i in range(4):
    n = fxb(m, f'fx_sun{i}', MO, FRONT, .4)
    m.add(flame(1.0, .34, i * 1.7).rot(0, i * 60, 0).move(*(MO + A(0, .45, 0))), n); FIRE.append(n)
LB = 4.0                                                                     # the stream: one closed body of golden light, thin at the lips, round at its end
fxb(m, 'fx_breath', MO, UP, .4)
q_ = np.linspace(0, 1, 19)
for wd, c0, c1, al in ((1.0, '#ffb63c', '#f08a1e', .62), (.62, '#ffe08a', '#ffc24a', .92)):
    w_ = wd * np.interp(q_, [0, .10, .45, .85, .95, 1], [.10, .15, .30, .44, .36, .02])
    g = sweep(np.stack([.05 * sin(q_ * 8) * q_, -LB * q_, .04 * sin(q_ * 7 + 1) * q_], 1), UP, w_, w_ * .92, 0, 12)
    g.col = np.concatenate([ramp([(0, c0), (1, c1)], g.t), (al * (1 - .55 * smoothstep(g.t, .78, 1.0)))[:, None]], 1); m.add(g.move(*MO).use('fx'), 'fx_breath')
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
fxb(m, 'fx_shield', (0, -2.1, 1.9), (0, -1, 0))
m.add((wreath(1.75, 32, .19, .8) + disc_ring(1.62, 1.50, 56, GF[1], GF[2], .28, .05)).aim((0, -2.15, 1.9), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 14, .10, 41)
m.move('idle', 100, {0: ST, 25: ps(at=(0, 0, -.015), chest=1, neck=(1, 2, 1, -2), yaw=8, head=2, wing=4, fold=-3, jaw=-5, tail=2), 50: ps(at=(0, 0, .01), chest=-1, neck=(-1, -2, 0, 2), head=-2, wing=-3, fold=3, jaw=-10, tail=-2),
                     75: ps(at=(0, 0, -.01), neck=(1, 1, 1, 0), yaw=-9, head=1, wing=3, fold=-2, jaw=-4), 100: ST}, loop=True, step=3)
FT = {'f.L': {0: (0, 0, 0, 0), 10: (0, 0, 0, 0), 15: (0, -.10, .42, 16), 20: (.04, -.34, 0, 0), 56: (.04, -.34, 0, 0), 62: (0, -.15, .14, 0), 68: (0, 0, 0, 0), 80: (0, 0, 0, 0)}}
FT['f.R'] = {k_ + (2 if 5 < k_ < 70 else 0): (-v[0], *v[1:]) for k_, v in FT['f.L'].items()}
# it draws breath with its wings swept back and its tail up, and then one single stream comes, and the neck leads it across him
BR = dict(at=(0, -.16, -.20), hips=4, wing=16, fold=-6, sweep=-26)
K = {0: ST, 9: ps(at=(0, .20, .02), hips=-6, chest=-6, neck=(-8, -8, -4, 6), yaw=-4, head=2, jaw=-6, wing=12, fold=-8, sweep=-8, tail=8), 17: ps(at=(0, .30, .03), hips=-10, chest=-9, neck=(-12, -12, -8, 10), yaw=-12, head=6, jaw=-8, wing=22, fold=-14, sweep=-20, tail=14), 22: ps(chest=2, neck=(12, 14, 8, -10), yaw=-16, head=-8, jaw=22, tail=16, **BR),
     26: ps(chest=4, neck=(17, 19, 10, -13), yaw=-12, head=-10, jaw=27, tail=17, **BR), 30: ps(chest=4, neck=(16, 18, 10, -12), yaw=-6, head=-10, jaw=25, tail=16, **BR), 37: ps(chest=5, neck=(17, 20, 10, -14), yaw=9, head=-10, jaw=27, tail=13, **BR), 43: ps(chest=4, neck=(16, 18, 10, -12), yaw=15, head=-10, jaw=25, tail=15, **BR), 49: ps(chest=3, neck=(13, 15, 8, -10), yaw=6, head=-8, jaw=16, tail=14, **{**BR, 'at': (0, -.12, -.16)}),
     56: ps(at=(0, 0, -.06), chest=-2, neck=(2, 2, -2, 2), yaw=-2, head=0, jaw=-8, wing=10, fold=-6, sweep=-8, tail=10), 66: ps(at=(0, .03, .0), neck=(-2, -2, 0, 1), jaw=-3, wing=-3, fold=2, tail=3), 80: ST}
cv = lambda pts: (lambda f: float(pchip(sorted(pts), [pts[k_] for k_ in sorted(pts)], float(f))))
long_, thick = cv({21: .05, 23: .35, 26: .72, 30: 1.0, 80: 1.0}), cv({21: .15, 26: .85, 30: 1.0, 34: .94, 38: 1.05, 42: .97, 46: .92, 51: .40, 54: .02, 80: .02})
side_ = cv({21: -7, 30: 0, 37: 6, 43: 9, 54: 3, 80: 0})                      # degrees: the stream turns less than the head, so that it stays on him
_live = {}


def stream(a, f):
    """The breath hangs at the mouth, whatever the neck does. Five lumps of light run along inside it, so that one sees it flow."""
    on = 21 <= f <= 53
    p = a.at('head', MO); y = side_(f); q = Quaternion((0, 0, 1), math.radians(y)) @ Quaternion((1, 0, 0), math.radians(8))
    tk, L_ = thick(f), long_(f)
    a._set('fx_breath', q, Vector(p) - Vector(MO), (tk, L_, tk) if on else HIDDEN)
    for i, n in enumerate(FIRE):
        k = ((f - 21) / 13 + i / len(FIRE)) % 1; d = q @ Vector((0, -LB * k * L_, 0)); vis = on and k * 13 <= f - 21 + 1
        s_ = (.40 + .75 * k) * tk * min(1, k * 7, (1 - k) * 6)
        a._set(n, q @ Quaternion((0, 1, 0), math.radians(40 * f + 70 * i)), Vector(p) + d - Vector(MO), max(s_, .02) if vis and s_ > .03 else HIDDEN)


dust.go(K, 31, A(0, -6.5, .5), 20, 1.0, 1.0)
m.move('attack', 80, K, FT, step=1, more=stream, hit=30)
G = ps(at=(0, .20, -.34), hips=2, chest=6, neck=(-6, -14, -8, 26), head=22, jaw=-10, wing=-30, fold=34, sweep=62, tail=-8, open_=0)
K = {0: ST, 13: G, 26: ps(at=(0, .26, -.36), hips=2, chest=6, neck=(-6, -14, -8, 28), head=24, jaw=-10, wing=-31, fold=36, sweep=65, tail=-10, open_=0), 42: G, 56: ps(wing=8, fold=-6), 70: ST}
show(K, 'fx_shield', (13, .2), (20, 1), (41, 1.03), (48, .05)); show(K, 'fx_w1', (13, .4), (22, 1.9), (41, 1.95), (48, .05))
m.move('defend', 70, K, guard=(16, 43))
# summon: a fallen temple, wings shut like a roof over the body; the columns stand up one after the other
LIE = {'f.L': {0: (.04, -.36, 0, 0), 24: (.04, -.36, 0, 0), 30: (.02, -.2, .12, 8), 36: (0, 0, 0, 0), 72: (0, 0, 0, 0)}, 'h.L': {0: (.05, -.22, 0, 0), 27: (.05, -.22, 0, 0), 33: (0, -.1, .08, 0), 39: (0, 0, 0, 0), 72: (0, 0, 0, 0)}}
LIE['f.R'] = {k_ + (3 if 20 < k_ < 70 else 0): (-v[0], *v[1:]) for k_, v in LIE['f.L'].items()}; LIE['h.R'] = {k_ + (3 if 20 < k_ < 70 else 0): (-v[0], *v[1:]) for k_, v in LIE['h.L'].items()}
Z0 = ps(at=(0, .05, -.74), chest=4, neck=(34, 40, 34, 10), head=-4, jaw=-24, wing=-34, fold=26, sweep=10, tail=-14, open_=0)
CALL = ps(at=(0, .06, .02), hips=-4, chest=-6, neck=(-12, -10, -6, -2), head=-14, jaw=18, wing=18, fold=-18)
K = {0: Z0, 12: Z0, 24: ps(at=(0, .05, -.70), chest=2, neck=(6, 8, 4, 0), head=0, jaw=-14, wing=-32, fold=24, sweep=10, tail=-8, open_=0), 40: ps(at=(0, .02, -.02), neck=(-2, -2, 0, 0), wing=4, fold=0), 49: CALL, 58: CALL, 72: ST}
show(K, 'fx_w0', (3, .5), (15, 1.9), (40, 2.05), (50, 2.6), (57, .05)); show(K, 'fx_g1', (46, .3), (58, 2.8), (63, .05))
dust.go(K, 26, (0, -.2, .2), 22, 1.8, 2.0)
m.move('summon', 72, K, LIE)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=51, yaw=34, pitch=2, zoom=1.25), ao_tint='#7a6a9a')

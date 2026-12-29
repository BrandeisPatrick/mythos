"""Trileon, Three Times a Lion: a lion that was put together again from three broken statues: the front of a marble lion, the drum of a fluted column, the hind part of an older lion
of olive bronze. Broad seams of gold hold them together."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from myth import _kit

m = Beast('trileon', 'Trileon, Three Times a Lion', role='medium', attribute='EARTH', type='Beast', level=5, atk=2200, defense=2000, accent='#ffd76a', range='melee', reach=3.9,
          lore='Three lions fell from three different gates on the same night. The goldsmith who was asked to mend them had gold enough for one, and has never been asked again how he chose the parts, because it walked out of his shop before he could say.')
S = Stone()
S.egg((0, -.44, 1.00), (.32, .42, .37), k=.08)
S.limb([(0, -.50, 1.10), (0, -.24, 1.07), (0, -.16, 1.06)], [.30, .285, .275], k=.10)
R = Stone()                                                                 # the bronze hind part
R.limb([(0, .44, 1.04), (0, .66, 1.02)], [.235, .225], k=.10)
R.egg((.10, .62, .98), (.17, .27, .25), k=.07, mirror=True)
S.limb([(.16, -.36, 1.30), (.27, -.46, 1.10), (.275, -.42, .84)], [.10, .155, .13], k=.08, mirror=True)
SH, EL, WR, PF = A(.26, -.46, 1.08), A(.29, -.34, .72), A(.28, -.47, .28), A(.285, -.53, 0)
S.limb([SH, EL, EL * .55 + WR * .45 + A(0, -.02, 0), WR], [.13, .125, .108, .085], k=.07, mirror=True)
S.limb([WR + A(0, 0, .02), WR * .5 + PF * .5 + A(0, .02, .02), PF + A(0, .02, .09)], [.086, .086, .092], k=.05, mirror=True)
paw(S, PF, .145)
HI, KN, HO, PH = A(.17, .60, .98), A(.25, .42, .63), A(.235, .84, .37), A(.235, .72, 0)
R.limb([HI, (HI + KN) / 2 + A(.03, .02, 0), KN], [.20, .185, .125], k=.08, mirror=True)
R.limb([KN, KN * .55 + HO * .45 + A(0, .02, 0), HO], [.118, .088, .060], k=.05, mirror=True)
R.limb([HO + A(0, .03, .02), HO, HO * .5 + PH * .5 + A(0, .02, 0), PH + A(0, .02, .08)], [.04, .070, .064, .080], k=.05, mirror=True)
paw(R, PH, .130)

TA = [A(0, .82, 1.10), A(0, 1.10, 1.10), A(0, 1.36, 1.30), A(.02, 1.40, 1.62), A(.06, 1.22, 1.86), A(.10, 1.22, 2.06)]
R.limb(TA[:-1], [.075, .055, .048, .044, .040], k=.05, res=6)
# ---- the lion's head and mane
k = .66
O = A(0, -1.02, 1.46)
h, f, u, s = looker(O, 0, -6, k)
r = lambda *v: [x * k for x in v]
S.limb([(0, -.50, 1.16), (0, -.78, 1.36), h(-.1, -.05)], [.29, .25, .20], k=.08, tag='neck')
S.egg(h(0, 0), r(.30, .33, .28), (6, 0, 0), k=.05)
S.limb([h(.10, .13), h(.32, .10), h(.52, .02)], r(.115, .100, .085), k=.05 * k)
S.limb([h(.12, -.05), h(.34, -.085), h(.47, -.10)], r(.21, .205, .180), k=.07 * k, tag='mz')
S.egg(h(.52, -.11, .085), r(.105, .125, .105), k=.04 * k, mirror=True, tag='mz')
S.egg(h(.615, .015), r(.085, .055, .05), k=.03 * k, tag='nose')
S.limb([h(-.02, -.20), h(.22, -.32), h(.45, -.385)], r(.16, .145, .125), k=.05 * k, tag='jaw')
S.limb([h(.70, -.265), h(.45, -.235), h(.15, -.165)], r(.075, .070, .02), k=.028 * k, cut=True)
S.egg(h(.03, -.10, .19), r(.13, .18, .16), k=.06 * k, mirror=True)
S.limb([h(.31, .135, .055), h(.26, .185, .15), h(.08, .13, .26)], r(.050, .068, .02), k=.05 * k, mirror=True)
S.egg(h(.265, .07, .175), r(.055, .05, .042), k=.03 * k, cut=True, mirror=True)
S.limb([h(-.06, .20, .21), h(-.08, .33, .29), h(-.10, .385, .31)], r(.08, .085, .05), k=.03 * k, mirror=True, squash=(f, .6), tag='ear')
LK, i = [], 0
for lay, (n, a0, r0, L_, w) in enumerate(((15, .02, .275, .34, .085), (14, -.24, .345, .50, .115), (11, -.52, .36, .62, .135))):
    for j in range(n):
        an = 2 * pi * (j + .5 * (lay % 2)) / n
        d = lambda q: u * cos(q) + s * sin(q)
        low_ = max(0, -cos(an))
        LL = L_ * (1 + .35 * low_)
        b = h(a0, -.02)
        tw = .16 * (-1) ** lay
        c = [b + d(an) * r0 * k * .72, b + (d(an) * (r0 + LL * .28) - f * .02) * k, b + (d(an + tw) * (r0 + LL * .62) - f * (.13 + .10 * lay)) * k, b + (d(an + tw * 2.2) * (r0 + LL * .92) - f * (.36 + .16 * lay)) * k - UP * .05 * k * lay]
        S.limb(c, r(w * .9, w * 1.05, w * .8, .006), k=.010, tag=f'lock{i}', res=4)
        LK.append(f'lock{i}'); i += 1

SN = lambda *p: S.snap(p)[0]
MUS = [S.snap(spline(np.array([(x * q, y, z) for x, y, z in L]), 5)) for q in (1, -1) for L in ([(.30, -.20, 1.30), (.34, -.20, 1.08), (.30, -.24, .76)], [(.20, -.70, 1.12), (.32, -.62, .96), (.34, -.50, .80)])]
MUR = [R.snap(spline(np.array([(x * q, y, z) for x, y, z in L]), 5)) for q in (1, -1) for L in ([(.20, .50, 1.20), (.27, .40, 1.0), (.28, .36, .78)], [(.32, .66, .74), (.30, .64, .58)])]
SG = [SN(q * .45, -.44, 1.12) for q in (1, -1)]
SR = [R.snap((q * .45, .62, 1.02))[0] for q in (1, -1)]
JAW = lambda a: np.interp(a, [.12, .18, .45, .70], [-.155, -.165, -.235, -.265])


def front_(t):
    marble(t, -.05, 1.75, 9, cut=.15)
    S.relief(t)
    muscle(t, MUS, .038, .40, .011)
    joint(t, (.1, -.62, .98), (.55, .35, .8), .52, .062, 1); joint(t, (-.28, -.48, .62), (.2, .3, 1), .26, .046, 2)
    chip(t, h(-.09, .37, -.30), .085, 4)
    for c in SG:
        sign(t, c, S.normal(c)[0], .125)
    for q in (1, -1):
        turn, v, rr = about(t, WR * [q, 1, 1], (PF + A(0, 0, .08)) * [q, 1, 1], (0, -1, 0))
        frieze(t, 0, v, .0, .095, 'key', (turn, .55), (rr < .13) * 1.)
    c_ = t.col.copy(); claws(t, PF, .145); gold(t, (np.abs(t.col - c_).sum(1) > .02) * 1., .004)
    q0 = (t.w - O) / k
    a, b, x = q0 @ f, q0 @ u, q0 @ s
    face = (np.abs(x) < .42) * (np.abs(b) < .55) * (a > .1) * (a < .95)
    gold(t, t.soft(.004 - S.dist(t.w, 'nose'), .006), .003)
    wide = np.interp(a, [.14, .22, .45, .70], [.0, .035, .075, .085])
    mo = t.soft((wide - np.abs(b - JAW(a))) * k, .006) * face * (a < .80)
    lip = t.soft((wide + .03 - np.abs(b - JAW(a))) * k, .006) * face * (1 - mo) * (a < .80)
    t.paint('#8a4a5c', mo).shade(.6, mo * sst(t.n @ -f, -.4, .6), '#3a1a30'); t.shade(.75, lip, '#6f5f94')
    for q in (1, -1):
        t.shade(.75, t.soft(.090 * k - np.linalg.norm(t.w - h(.27, .06, q * .18), axis=1), .028), '#6f5f94')
        w = draw3(t, [[h(.52 - .09 * j, .10 + .015 * j, q * .02), h(.47 - .08 * j, .07 + .02 * j, q * .12), h(.42 - .07 * j, .0 + .02 * j, q * .19)] for j in range(3)], .017, on=S)
        t.shade(.5, w, '#7f6fa4').raise_(-.007, w)
        for j in range(3):
            for i in range(2):
                t.paint('#7f6fa4', t.soft(.012 - np.linalg.norm(t.w - S.snap(h(.55 - .07 * i, -.07 - .045 * j, q * (.11 + .04 * i)))[0], axis=1), .003))
    hairline(t, S, LK, ('#8f7fb0', '#d9cce0', '#f8f1e8', '#fffdf6'), .034, tips=.14)


def rear_(t):
    bronze(t, -.1, 1.35)
    R.relief(t)
    t.light(.16, sst(t.noise(.35, 12, 3, 'w'), .1, .6), '#cfe0b8')                # the green skin of old bronze
    muscle(t, MUR, .036, .5, .010)
    for c in SR:
        n_ = R.normal(c)[0]; q_ = t.w - c; up_ = unit(UP - n_ * n_[2]); sd = np.cross(up_, n_)
        x, y = q_ @ sd, q_ @ up_                                                 # a great spiral, as archaic lions carry it on the thigh
        rr, a = np.hypot(x, y), np.arctan2(y, x)
        sp = np.abs(((rr / .052 - a / (2 * pi)) % 1) - .5) * .052
        gold(t, t.soft(.010 - sp) * (rr < .150) * (t.n @ n_ > .2) * (np.abs(q_ @ n_) < .2), .007)
    for q in (1, -1):
        turn, v, rr = about(t, HO * [q, 1, 1], (PH + A(0, .02, .08)) * [q, 1, 1], (0, -1, 0))
        frieze(t, 0, v, .08, .090, 'wave', (turn, .45), (rr < .13) * 1.)
    c_ = t.col.copy(); claws(t, PH, .130); gold(t, (np.abs(t.col - c_).sum(1) > .02) * 1., .004)


b = m.bone
b('root', (0, 0, 0), (0, 0, .3)); b('hips', (0, .66, 1.02), (0, .20, 1.05), 'root'); b('chest', (0, .20, 1.05), (0, -.50, 1.12), 'hips')
b('neck', (0, -.50, 1.16), (0, -.80, 1.36), 'chest'); b('head', (0, -.80, 1.38), h(.6, 0), 'neck'); b('jaw', h(.02, -.20), h(.45, -.40), 'head')
TL = m.chain('tail', TA, 'hips')
b('up.L', SH, EL, 'chest'); b('low.L', EL, WR, 'up.L'); b('fpaw.L', WR, PF + A(0, -.09, .06), 'low.L')
b('th.L', HI, KN, 'hips'); b('sn.L', KN, HO, 'th.L'); b('hpaw.L', HO, PH + A(0, -.08, .06), 'sn.L')
m.mirror_bones()
for q in '.L', '.R':
    m.leg('f' + q, 'up' + q, 'low' + q, 'fpaw' + q, (0, 1, .1)); m.leg('h' + q, 'th' + q, 'sn' + q, 'hpaw' + q, (0, -1, .1))
m.add(S.mesh(.0140, 17500, front_), bones=['chest', 'neck', 'head', 'jaw'] + [x + q for x in ('up', 'low', 'fpaw') for q in ('.L', '.R')], power=5)
m.add(R.mesh(.0140, 7500, rear_, 'metal', B2), bones=['hips', *TL] + [x + q for x in ('th', 'sn', 'hpaw') for q in ('.L', '.R')], power=5)
NF = 14
D0, D1 = A(0, -.17, 1.06), A(0, .46, 1.04)
m.add(tube([D0, (D0 + D1) / 2, D1], [.285, .292, .285], section=flutes(NF, .09), res=5, cap='flat', sharp=180).use('stone').paint(M2).surface('smooth').brush(lambda t: column(t, NF, 5., .28, .05, 3)), 'chest')


def ooze(t):
    """The gold that ran out of the seam and set."""
    t.paint(O2); gold(t, 1., 0)
    t.shade(.3, sst(t.noise(.07, 6, 2, 'w'), .1, .7), '#8a4a08')


for c, r_, bn, sd in ((D0, .315, 'chest', 1), (D1, .300, 'hips', 2)):                     # broad seams of gold: rings with an uneven edge
    a = np.linspace(0, 2 * pi, 60, endpoint=False)
    rows = []
    for q, l in ((0, .90), (.12, 1.0), (.5, 1.045), (.88, 1.0), (1, .90)):
        w = (.115 + .035 * sin(a * 5 + sd) + .030 * sin(a * 8 + 2 * sd)) * 1.15
        rows.append(np.stack([c[0] + r_ * l * sin(a), c[1] + (q - .5) * w + .02 * sin(a * 3 + sd), c[2] + r_ * l * cos(a)], 1))
    g = _kit._stitch(rows, True, 180)
    m.add(g.use('metal').paint(O2).surface('smooth').brush(ooze), bn)
TT = TA[-2]
tuft = plate([(0, -.16), (.10, -.06), (.125, .06), (.07, .20), (0, .33), (-.07, .20), (-.125, .06), (-.10, -.06)], .09, .05, 4, 3, 180)
m.add(tuft.aim(TT + A(.02, -.01, .12), A(.2, .1, 1), A(1, -.3, 0)).use('metal').paint(O2).surface('smooth').brush(lambda t: palmette(t, .14)), TL[-1])
for q, _ in SIDES:
    eye(m, h(.275, .072, q * .172), unit(f * .8 + s * q * .6 + u * .05), .060 * k, 'head', up=unit(u - s * q * .75), tall=.46)
up_ = lo_t = None
tooth = lambda p, d, L, r: tube([p, np.asarray(p) + unit(d) * L * .55, np.asarray(p) + unit(d) * L], [r, r * .8, .002], 8, 3, sharp=180)
for q in (1, -1):
    g = tooth(h(.555, -.17, q * .085), -u + f * .05, .13 * k, .030 * k); up_ = g if up_ is None else up_ + g
    g = tooth(h(.49, -.31, q * .070), u + f * .10, .11 * k, .027 * k); lo_t = g if lo_t is None else lo_t + g
m.add(up_.paint(M3).use('bone'), 'head'); m.add(lo_t.paint(M3).use('bone'), 'jaw')
m.soft = [dict(bones=TL[1:], w=.42, gain=.7, amp=6, axis=(0, 0, 1), most=26)]


def ps(at=(0, 0, 0), hips=0, turn=0, chest=0, neck=0, head=0, jaw=0, yaw=0, tail=0, bend=0):
    return {'hips': dict(rot=(hips, 0, turn), loc=at), 'chest': (chest, 0, bend), 'neck': (neck, 0, yaw * .4), 'head': (head, 0, yaw * .6), 'jaw': (jaw, 0, 0), TL[0]: (tail, 0, 0)}


m.stance({})
ST = ps(jaw=-4)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
fxb(m, 'fx_arc', (0, -3.1, .95))
m.add(sweep_arc(1.0, 20, 160, .30, .85).rot(0, 90, 0).rot(0, 0, 0).move(0, -2.6, .85), 'fx_arc')
fxb(m, 'fx_shield', (0, -1.75, 1.25), (0, -1, 0))
m.add((wreath(1.20, 26, .20, .8) + disc_ring(1.10, 1.02, 48, GF[1], GF[2], .30, .05)).aim((0, -1.78, 1.25), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 10, .06, 21)
m.move('idle', 90, {0: ST, 22: ps(at=(0, 0, -.012), neck=2, yaw=8, jaw=-8), 45: ps(at=(0, 0, .010), chest=-1, neck=-2, yaw=-3, jaw=-10, tail=3), 68: ps(at=(0, 0, -.008), neck=1, yaw=-9, jaw=-5), 90: ST}, loop=True, step=3)
Z_ = (0, 0, 0, 0)
FT = {'f.L': {0: Z_, 11: Z_, 17: (0, -.80, .62, 25), 23: (.02, -1.95, .55, 30), 27: (.02, -2.0, 0, 0), 47: (.02, -2.0, 0, 0), 54: (0, -1.0, .25, -10), 61: Z_, 74: Z_},
      'h.L': {0: Z_, 14: Z_, 20: (0, -.45, .40, -35), 27: (0, -1.40, .10, -10), 30: (0, -1.45, 0, 0), 50: (0, -1.45, 0, 0), 57: (0, -.7, .20, 0), 64: Z_, 74: Z_}}
FT['f.R'] = {k_ + (2 if 11 < k_ < 72 else 0): v for k_, v in FT['f.L'].items()}; FT['h.R'] = {k_ + (2 if 14 < k_ < 72 else 0): v for k_, v in FT['h.L'].items()}
K = {0: ST, 12: ps(at=(0, .24, -.20), hips=3, chest=5, neck=-6, head=-4, jaw=-8, tail=14), 19: ps(at=(0, -.75, .46), hips=-18, chest=-10, neck=-6, jaw=22, tail=-10), 26: ps(at=(0, -1.62, .06), hips=12, chest=8, neck=10, head=-4, jaw=20, tail=-20),
     32: ps(at=(0, -1.72, -.20), hips=4, chest=5, neck=14, jaw=-6, yaw=14, tail=-8), 38: ps(at=(0, -1.72, -.18), hips=4, chest=5, neck=10, jaw=-6, yaw=-14), 47: ps(at=(0, -1.6, -.06), neck=0), 60: ps(at=(0, -.3, .04), neck=-3), 74: ST}
AT = A(0, -2.9, 0)
show(K, 'fx_arc', (22, .5), (27, 1.0), (32, 1.1, (0, 0, -.1)), (37, .2, (0, 0, -.2)))
show(K, 'fx_w0', (26, .2, tuple(AT)), (33, 1.15, tuple(AT)), (45, 1.35, tuple(AT)), (51, .05, tuple(AT))); show(K, 'fx_g0', (26, .2, tuple(AT)), (35, 1.7, tuple(AT)), (41, .05, tuple(AT)))
dust.go(K, 27, AT, 18, 1.0, 1.2)
m.move('attack', 74, K, FT, hit=27)
G = ps(at=(0, .12, -.24), hips=2, chest=6, neck=20, head=10, jaw=-14, tail=-8)
K = {0: ST, 12: G, 25: ps(at=(0, .17, -.26), hips=2, chest=6, neck=22, head=12, jaw=-14, tail=-10), 38: G, 50: ps(neck=-3), 62: ST}
show(K, 'fx_shield', (12, .2), (18, 1), (37, 1.03), (44, .05)); show(K, 'fx_w1', (12, .3), (20, 1.35), (37, 1.4), (44, .05))
m.move('defend', 62, K, guard=(15, 39))
# summon: three pieces lie in the dust, the gold draws them together, and the lion shakes itself and roars
LIE = {'f.L': {0: (.10, -.42, 0, 0), 24: (.10, -.42, 0, 0), 30: (.04, -.2, .10, 8), 35: Z_, 62: Z_}, 'h.L': {0: (.08, .20, 0, 0), 26: (.08, .20, 0, 0), 32: (.02, .1, .07, 0), 37: Z_, 62: Z_}}
LIE['f.R'] = {k_ + (3 if 20 < k_ < 60 else 0): (-v[0], *v[1:]) for k_, v in LIE['f.L'].items()}; LIE['h.R'] = {k_ + (3 if 20 < k_ < 60 else 0): (-v[0], *v[1:]) for k_, v in LIE['h.L'].items()}
Z0 = ps(at=(0, .20, -.52), hips=-3, chest=2, neck=34, head=20, jaw=-14, tail=-26); Z0['chest'] = dict(rot=(3, 0, 16), loc=(.10, -.30, -.03))
Z1 = ps(at=(0, .10, -.50), hips=-2, chest=2, neck=20, head=10, jaw=-14, tail=-10); Z1['chest'] = dict(rot=(2, 0, 6), loc=(.03, -.10, -.01))
K = {0: Z0, 9: Z0, 18: Z1, 23: ps(at=(0, .04, -.48), neck=6, jaw=-10), 36: ps(at=(0, .02, -.03), neck=4), 43: ps(at=(0, .05, 0), hips=-3, chest=-4, neck=-16, head=-14, jaw=24), 51: ps(at=(0, .05, 0), hips=-3, chest=-4, neck=-16, head=-14, jaw=22), 62: ST}
show(K, 'fx_w0', (3, .3), (14, 1.25), (34, 1.4), (45, 1.8), (51, .05)); show(K, 'fx_g1', (41, .3), (51, 1.9), (56, .05))
dust.go(K, 18, (0, -.1, .3), 20, 1.2, 1.2)
m.move('summon', 62, K, LIE)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=20, yaw=40, pitch=2, zoom=1.3), ao_tint='#7a6a9a')

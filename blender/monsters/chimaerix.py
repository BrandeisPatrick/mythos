"""Chimaerix, Quarrel of the Mountain: lion in front, a goat's head from its back, a serpent behind, cut from one block. The lion is honey marble, the goat grows into dark bronze."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('chimaerix', 'Chimaerix, Quarrel of the Mountain', role='medium', attribute='FIRE', type='Beast', level=5, atk=2100, defense=1900, accent='#ff9a2e', range='ranged',
          lore='The lion wants to hunt, the goat wants to climb, and the serpent wants to be left alone. In four hundred years they have agreed on one thing only, and it is standing in front of them.')
S = Stone()
S.egg((0, -.44, 1.00), (.32, .42, .37), k=.08)
S.limb([(0, -.45, 1.10), (0, -.05, 1.06), (0, .35, 1.04), (0, .66, 1.02)], [.29, .245, .215, .22], k=.10)
S.egg((.10, .60, .98), (.16, .26, .24), k=.07, mirror=True)
S.limb([(.16, -.36, 1.30), (.27, -.46, 1.10), (.275, -.42, .84)], [.10, .155, .13], k=.08, mirror=True)
SH, EL, WR, PF = A(.26, -.46, 1.08), A(.29, -.34, .72), A(.28, -.47, .28), A(.285, -.53, 0)
S.limb([SH, EL, EL * .55 + WR * .45 + A(0, -.02, 0), WR], [.13, .125, .108, .085], k=.07, mirror=True)
S.limb([WR + A(0, 0, .02), WR * .5 + PF * .5 + A(0, .02, .02), PF + A(0, .02, .09)], [.086, .086, .092], k=.05, mirror=True)
paw(S, PF, .145)
HI, KN, HO, PH = A(.17, .60, .98), A(.25, .42, .63), A(.235, .84, .37), A(.235, .72, 0)
S.limb([HI, (HI + KN) / 2 + A(.03, .02, 0), KN], [.20, .185, .125], k=.08, mirror=True)
S.limb([KN, KN * .55 + HO * .45 + A(0, .02, 0), HO], [.118, .088, .060], k=.05, mirror=True)
S.limb([HO + A(0, .03, .02), HO, HO * .5 + PH * .5 + A(0, .02, 0), PH + A(0, .02, .08)], [.04, .070, .064, .080], k=.05, mirror=True)
paw(S, PH, .130)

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

# ---- the goat
kg = .54
GR, GM = A(0, .14, 1.16), A(0, .10, 1.70)
hg, fg, ug, sg = looker((0, -.04, 2.17), 0, -20, kg)
rg = lambda *v: [x * kg for x in v]
S.limb([GR, GM, hg(-.10, -.10)], [.20, .145, .115], k=.09, tag='gneck')
S.limb([hg(-.04, .03), hg(.22, .0), hg(.50, -.10), hg(.66, -.16)], rg(.215, .185, .125, .115), k=.05 * kg, tag='goat')
S.limb([hg(.0, -.12), hg(.32, -.20), hg(.58, -.265)], rg(.15, .10, .075), k=.05 * kg, tag='goat')
S.limb([hg(.15, .13, .08), hg(.12, .15, .17), hg(-.02, .08, .21)], rg(.05, .065, .03), k=.05 * kg, mirror=True, tag='goat')
S.egg(hg(.14, .045, .175), rg(.055, .055, .042), k=.03 * kg, cut=True, mirror=True)
S.egg(hg(.735, -.12, .055), rg(.03, .035, .022), k=.02 * kg, cut=True, mirror=True)
S.limb([hg(-.04, .06, .20), hg(-.05, .02, .38), hg(.0, -.10, .55)], rg(.05, .085, .015), k=.03 * kg, mirror=True, squash=(fg, .5), tag='goat')
S.limb([hg(.46, -.28), hg(.44, -.46), hg(.36, -.68)], rg(.085, .075, .005), k=.012, tag='lockg')
LK.append('lockg')
# ---- the serpent
TA = [A(0, .80, 1.08), A(0, 1.10, 1.02), A(-.10, 1.40, 1.16), A(-.22, 1.42, 1.50), A(-.26, 1.16, 1.70), A(-.34, .96, 1.90)]
S.limb(TA, [.125, .100, .088, .078, .068, .070], k=.05, tag='tail', res=8)
hs, fs, us, ss = looker(TA[-1] + A(0, -.03, .05), -22, -4, .30)
S.limb([hs(-.15, 0), hs(.30, .02), hs(.92, -.04)], [.078, .098, .046], k=.03, squash=(us, .70), tag='snake')
for q in (1, -1):
    S.egg(hs(.36, .13, q * .22), (.028, .036, .026), k=.018, tag='snake')
S.limb([hs(1.15, -.09), hs(.55, -.10)], [.05, .09], k=.008, cut=True, squash=(us, .10))

SN = lambda *p: S.snap(p)[0]
MUS = [S.snap(spline(np.array([(x * q, y, z) for x, y, z in L]), 5)) for q in (1, -1) for L in (
    [(.30, -.16, 1.30), (.34, -.18, 1.08), (.30, -.22, .76)], [(.20, -.70, 1.12), (.32, -.62, .96), (.34, -.50, .80)],
    [(.18, .38, 1.20), (.26, .36, 1.0), (.27, .34, .78)], [(.24, .02, .90), (.24, .08, 1.02), (.20, .15, 1.12)], [(.25, -.08, .88), (.26, -.03, 1.02), (.22, .04, 1.14)], [(.32, .66, .74), (.30, .64, .58)])]
SG = [SN(q * .45, -.47, 1.10) for q in (1, -1)]
JAW = lambda a: np.interp(a, [.12, .18, .45, .70], [-.155, -.165, -.235, -.265])


def beast(t):
    marble(t, -.05, 1.85, 9, 1.1)
    S.relief(t)
    muscle(t, MUS, .036, .55, .010)
    cracks(t, .50, 33, .020, .5)
    for c in SG:
        sign(t, c, S.normal(c)[0], .125)
    dark = sst(-t.wz, -.30, -.02)
    t.paint(t.ramp(t.n[:, 2], [(-1, B0), (0, B1), (1, B2)]), dark * .75)
    for a, b_, g, at in ((WR, PF + A(0, 0, .08), .52, .0), (HO, PH + A(0, .02, .08), .42, .08)):
        for q in (1, -1):
            turn, v, rr = about(t, a * [q, 1, 1], b_ * [q, 1, 1], (0, -1, 0))
            frieze(t, 0, v, at, .085, 'wave', (turn, g), (rr < .13) * 1.)
    turn, v, rr = about(t, (0, .20, 1.03), (0, .60, 1.03))
    frieze(t, 0, v, .10, .13, 'key', (turn, 1.42), (t.wz > .70) * (np.abs(t.wx) < .32))
    claws(t, PF, .145); claws(t, PH, .130)
    # the lion's face
    q0 = (t.w - O) / k
    a, b, x = q0 @ f, q0 @ u, q0 @ s
    face = (np.abs(x) < .42) * (np.abs(b) < .55) * (a > .1) * (a < .95)
    mk = sst(a - .25 * b, .36, .62) * face
    t.paint(t.ramp(t.n[:, 2] + .2 * b, [(-.8, B0), (.0, B1), (.9, B2)]), mk * .62)
    t.paint(t.ramp(t.n[:, 2], [(-.5, '#1c0c06'), (.9, B1)]), t.soft(.004 - S.dist(t.w, 'nose'), .010))
    wide = np.interp(a, [.14, .22, .45, .70], [.0, .035, .075, .085])
    mo = t.soft((wide - np.abs(b - JAW(a))) * k, .006) * face * (a < .80)
    lip = t.soft((wide + .03 - np.abs(b - JAW(a))) * k, .006) * face * (1 - mo)
    t.paint(B1, lip * .8).paint('#5a180c', mo).shade(.6, mo * sst(t.n @ -f, -.4, .6), '#1c0402')
    for q in (1, -1):
        t.shade(.75, t.soft(.085 * k - np.linalg.norm(t.w - h(.27, .06, q * .18), axis=1), .025), '#7a360a')
        w = draw3(t, [[h(.52 - .09 * j, .10 + .015 * j, q * .02), h(.47 - .08 * j, .07 + .02 * j, q * .12), h(.42 - .07 * j, .0 + .02 * j, q * .19)] for j in range(3)], .017, on=S)
        t.shade(.6, w, '#7a360a').raise_(-.007, w)
        for j in range(3):
            for i in range(3):
                t.paint(B0, t.soft(.011 - np.linalg.norm(t.w - S.snap(h(.56 - .06 * i, -.07 - .045 * j, q * (.11 + .035 * i)))[0], axis=1), .003))
    # the goat grows from marble into bronze
    g_ = np.minimum(S.dist(t.w, 'gneck'), S.dist(t.w, 'goat'))
    on = t.soft(.006 - g_, .008) * sst(t.wz + .06 * t.noise(.14, 4, 2, 'w'), 1.34, 1.46) * (t.wy > -.75) * (t.wy < .4)
    t.paint(t.ramp(t.n[:, 2] * .5 + (t.wz - 1.4) * .7 + .1 * t.noise(.15, 8, 1, 'w'), [(-.5, B0), (.1, B1), (.5, B2), (1.0, B3)]), on)
    t.shade(.7, sst(t.hollow, .15, .7) * on, '#3a1006')
    turn, v, rr = about(t, GM, hg(-.10, -.10), (0, -1, 0))
    frieze(t, 0, v, .10, .10, 'laurel', (turn, .82), on * (rr < .2))
    for q in (1, -1):
        w = draw3(t, [[hg(.74, -.215, 0), hg(.62, -.215, q * .09), hg(.42, -.17, q * .135)]], .012, on=S)
        t.shade(.85, w, '#1c0804')
        gold(t, draw3(t, [[hg(.60, -.02, q * .02), hg(.34, .10, q * .05), hg(.14, .16, q * .10)]], .012, on=S), .004)
    d = np.minimum(S.dist(t.w, 'tail'), S.dist(t.w, 'snake'))
    son = t.soft(.004 - d, .008) * np.maximum(sst(t.wy, .74, .88), (t.wz > 1.45) * (t.wx < -.14) * (t.wy > .5))
    serpent(t, np.vstack([spline(np.array(TA), 6), [hs(.9, 0)]]), .085, son, size=.066, belly=(1, 0, .25))
    hairline(t, S, LK, (B0, '#8a4a16', '#c98426', '#f0c060'), .030)


b = m.bone
b('root', (0, 0, 0), (0, 0, .3)); b('hips', (0, .66, 1.02), (0, .20, 1.05), 'root'); b('chest', (0, .20, 1.05), (0, -.50, 1.12), 'hips')
b('neck', (0, -.50, 1.16), (0, -.80, 1.36), 'chest'); b('head', (0, -.80, 1.38), h(.6, 0), 'neck'); b('jaw', h(.02, -.20), h(.45, -.40), 'head')
b('gneck', GR, GM, 'chest'); b('gnape', GM, hg(-.10, -.10), 'gneck'); b('goat', hg(-.10, -.05), hg(.66, -.14), 'gnape')
TL = m.chain('tail', TA, 'hips'); b('snake', hs(-.1, 0), hs(.9, 0), TL[-1])
b('up.L', SH, EL, 'chest'); b('low.L', EL, WR, 'up.L'); b('fpaw.L', WR, PF + A(0, -.09, .06), 'low.L')
b('th.L', HI, KN, 'hips'); b('sn.L', KN, HO, 'th.L'); b('hpaw.L', HO, PH + A(0, -.08, .06), 'sn.L')
m.mirror_bones()
for q in '.L', '.R':
    m.leg('f' + q, 'up' + q, 'low' + q, 'fpaw' + q, (0, 1, .1)); m.leg('h' + q, 'th' + q, 'sn' + q, 'hpaw' + q, (0, -1, .1))
m.add(S.mesh(.0140, 28000, beast), bones=[x for x in m.bones if x != 'root'], power=5)
tooth = lambda p, d, L, r: tube([p, np.asarray(p) + unit(d) * L * .55, np.asarray(p) + unit(d) * L], [r, r * .8, .002], 8, 3, sharp=180).paint('#fff0cc').use('bone')
for q, _ in SIDES:
    eye(m, h(.275, .072, q * .172), unit(f * .8 + s * q * .6 + u * .05), .056 * k, 'head', up=unit(u - s * q * .75), tall=.46)
    eye(m, hg(.14, .05, q * .170), unit(fg * .5 + sg * q * .85), .062 * kg, 'goat', up=ug, tall=.55)
    eye(m, hs(.42, .11, q * .26), unit(ss * q + fs * .4 + us * .3), .022, 'snake', ring_=False)
    m.add(tooth(h(.555, -.17, q * .085), -u + f * .05, .13 * k, .030 * k), 'head'); m.add(tooth(h(.49, -.31, q * .070), u + f * .10, .11 * k, .027 * k), 'jaw')


def horn(t):
    z = t.z / t.z.max()
    t.paint(t.ramp(z, [(0, B1), (.15, M1), (.6, M2), (.80, M3), (.81, O1), (1, O3)]))
    st = t.stripes(t.z, .050, .24, soft=.010) * sst(z, .78, .70)
    t.shade(.6, st, '#8a430c').raise_(-.007, st)


m.add(tube([hg(.06, .14, .10), hg(-.02, .42, .14), hg(-.30, .66, .20), hg(-.66, .62, .30), hg(-.86, .36, .38)], rg(.105, .098, .080, .052, .004), 16, 7, sharp=180).use('bone').paint(M2).surface('smooth').brush(horn), 'goat', mirror=True)

m.soft = [dict(bones=TL[1:], w=.42, gain=.7, amp=5, axis=(0, 0, 1), most=24)]


def ps(at=(0, 0, 0), hips=0, turn=0, chest=0, neck=0, head=0, jaw=0, yaw=0, goat=0, gyaw=0, ghead=0, tail=0, snake=0):
    return {'hips': dict(rot=(hips, 0, turn), loc=at), 'chest': (chest, 0, 0), 'neck': (neck, 0, yaw * .4), 'head': (head, 0, yaw * .6), 'jaw': (jaw, 0, 0), 'gneck': (goat * .5, 0, gyaw * .3), 'gnape': (goat * .5, 0, gyaw * .3), 'goat': (ghead, 0, gyaw * .5),
            TL[0]: (tail, 0, 0), 'snake': (snake, 0, 0)}


m.stance({})
ST = ps()
MO = A(0, -1.55, 1.36)
FIRE = []
for i in range(5):
    n = fxb(m, f'fx_fire{i}', MO, FRONT, .4)
    m.add(flame(1.05, .30, i * 1.7).rot(0, i * 72, 0).move(*MO), n); FIRE.append(n)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
fxb(m, 'fx_shield', (0, -1.75, 1.25), (0, -1, 0))
m.add((wreath(1.20, 28, .20, .8) + disc_ring(1.10, 1.02, 56, GF[1], GF[2], .30, .05)).aim((0, -1.78, 1.28), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 10, .06, 21)
m.move('idle', 90, {0: ST, 22: ps(at=(0, 0, -.012), neck=2, yaw=6, goat=-3, gyaw=-14, jaw=-6), 45: ps(at=(0, 0, .010), chest=-1, neck=-2, yaw=-3, goat=3, gyaw=-6, ghead=4, jaw=-10, tail=3), 68: ps(at=(0, 0, -.008), neck=1, yaw=-7, gyaw=16, jaw=-5), 90: ST}, loop=True, step=3)
FT = {'f.L': {0: (0, 0, 0, 0), 14: (0, 0, 0, 0), 18: (0, -.12, .12, 8), 22: (.05, -.26, 0, 0), 48: (.05, -.26, 0, 0), 54: (0, -.1, .10, 0), 59: (0, 0, 0, 0), 70: (0, 0, 0, 0)}}
FT['f.R'] = {k_ + (2 if 10 < k_ < 60 else 0): (-v[0], *v[1:]) for k_, v in FT['f.L'].items()}
K = {0: ST, 13: ps(at=(0, .20, -.10), hips=-4, chest=-6, neck=-20, head=-6, jaw=-12, goat=-16, ghead=-10, tail=8), 20: ps(at=(0, -.10, -.12), hips=2, chest=4, neck=6, head=-2, jaw=26, goat=14, ghead=4, tail=-6),
     38: ps(at=(0, -.12, -.13), hips=2, chest=4, neck=7, head=-3, jaw=28, goat=18, ghead=6, tail=-8), 50: ps(at=(0, 0, -.03), neck=2, jaw=0, goat=4), 70: ST}
AT = A(0, -6.2, 0)
for i, n in enumerate(FIRE):
    t0 = 17 + 3 * i
    to = lambda q: tuple(A(.10 * (i - 2) * q, -4.4 * q, -.35 * q - .05 * i * q))
    show(K, n, (t0, .35, to(0)), (t0 + 3, .85, to(.30)), (t0 + 7, 1.35, to(.78)), (t0 + 10, 1.6, to(1.0)), (t0 + 14, (.5, .5, .5), to(1.04)))
show(K, 'fx_w0', (26, .2, tuple(AT)), (33, 1.15, tuple(AT)), (45, 1.35, tuple(AT)), (51, .05, tuple(AT))); show(K, 'fx_g0', (27, .2, tuple(AT)), (36, 1.6, tuple(AT)), (42, .05, tuple(AT)))
dust.go(K, 28, AT, 18, .9, 1.1)
m.move('attack', 70, K, FT, hit=28)
G = ps(at=(0, .10, -.22), hips=2, chest=5, neck=16, head=4, jaw=-14, goat=52, ghead=22, tail=-10)
m_ = {0: ST, 12: G, 25: ps(at=(0, .15, -.24), hips=2, chest=5, neck=16, head=4, jaw=-14, goat=56, ghead=24, tail=-12), 38: G, 50: ps(goat=-6), 62: ST}
show(m_, 'fx_shield', (12, .2), (18, 1), (37, 1.03), (44, .05)); show(m_, 'fx_w1', (12, .3), (20, 1.35), (37, 1.4), (44, .05))
m.move('defend', 62, m_, guard=(15, 39))
LIE = {'f.L': {0: (0, -.28, 0, 0), 26: (0, -.28, 0, 0), 31: (0, -.14, .10, 8), 36: (0, 0, 0, 0), 62: (0, 0, 0, 0)}, 'h.L': {0: (.04, -.14, 0, 0), 28: (.04, -.14, 0, 0), 33: (0, -.07, .07, 0), 38: (0, 0, 0, 0), 62: (0, 0, 0, 0)}}
LIE['f.R'] = {k_ + (3 if 20 < k_ < 60 else 0): v for k_, v in LIE['f.L'].items()}; LIE['h.R'] = {k_ + (3 if 20 < k_ < 60 else 0): (-v[0], *v[1:]) for k_, v in LIE['h.L'].items()}
L0_ = dict(at=(0, .04, -.50), neck=30, head=16, jaw=-14, goat=70, ghead=30, tail=-20, snake=30)
K = {0: ps(**L0_), 8: ps(**L0_), 15: ps(**{**L0_, 'tail': 4, 'snake': 0}), 23: ps(**{**L0_, 'tail': 2, 'snake': 0, 'goat': -6, 'ghead': -8}), 36: ps(at=(0, .02, -.03), neck=4, goat=2), 43: ps(at=(0, .05, 0), hips=-3, chest=-4, neck=-16, head=-14, jaw=24, goat=-14, ghead=-14),
     51: ps(at=(0, .05, 0), hips=-3, chest=-4, neck=-16, head=-14, jaw=22, goat=-14, ghead=-14), 62: ST}
show(K, 'fx_w0', (3, .3), (14, 1.25), (34, 1.4), (45, 1.8), (51, .05)); show(K, 'fx_g1', (41, .3), (51, 1.9), (56, .05))
dust.go(K, 26, (0, -.1, 0), 20, 1.2, 1.4)
m.move('summon', 62, K, LIE)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=23, yaw=38, pitch=4, zoom=1.25), ao_tint='#8a3a10')
